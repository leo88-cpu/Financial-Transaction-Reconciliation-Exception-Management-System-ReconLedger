import io
import pandas as pd
from werkzeug.utils import secure_filename
from modules.transactions.validator import validate_transaction

REQUIRED = {"transaction_date","amount","currency"}

def import_transactions(file, source_id, imported_by, connection):
    filename = secure_filename(file.filename or "")
    if not filename or filename.rsplit(".",1)[-1].lower() not in {"csv","xlsx"}:
        raise ValueError("Upload a CSV or XLSX file.")
    raw = file.read()
    if not raw:
        raise ValueError("The uploaded file is empty.")
    try:
        df = (pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig")
              if filename.lower().endswith(".csv")
              else pd.read_excel(io.BytesIO(raw), engine="openpyxl"))
    except Exception as exc:
        raise ValueError("Could not read the uploaded file.") from exc
    df.columns = [str(c).strip().lower().replace(" ","_") for c in df.columns]
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    valid, errors = [], []
    for number, (_, row) in enumerate(df.iterrows(), start=2):
        data = row.to_dict()
        if not data.get("source_transaction_id") and "transaction_id" in data:
            data["source_transaction_id"] = data["transaction_id"]
        result = validate_transaction(data)
        if result["valid"]:
            valid.append((source_id, result["transaction_date"], result["amount"],
                          result["currency"], result["source_transaction_id"], result["description"]))
        else:
            errors.append(f"Row {number}: {', '.join(result['errors'])}")
    if not valid:
        raise ValueError("No valid rows found. " + (errors[0] if errors else ""))
    try:
        with connection.cursor() as cur:
            cur.execute("""INSERT INTO import_batches
                (source_id,file_name,imported_by,total_records,rejected_records)
                VALUES (%s,%s,%s,%s,%s) RETURNING batch_id""",
                (source_id, filename, imported_by, len(valid), len(errors)))
            batch_id = cur.fetchone()[0]
            cur.executemany("""INSERT INTO transactions
                (source_id,batch_id,transaction_date,amount,currency,source_transaction_id,description)
                VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                [(r[0],batch_id,r[1],r[2],r[3],r[4],r[5]) for r in valid])
        connection.commit()
        return {"batch_id":batch_id,"imported":len(valid),"rejected":len(errors),"errors":errors[:20]}
    except Exception:
        connection.rollback()
        raise
