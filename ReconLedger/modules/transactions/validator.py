import re
from decimal import Decimal, InvalidOperation
import pandas as pd

def validate_transaction(row):
    errors = []
    try:
        dt = pd.to_datetime(row.get("transaction_date"), errors="raise").date()
    except (ValueError, TypeError, OverflowError):
        dt = None
        errors.append("Invalid transaction date")
    try:
        amount = Decimal(str(row.get("amount")))
        if not amount.is_finite() or abs(amount) >= Decimal("1000000000000"):
            raise InvalidOperation
        amount = amount.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError, TypeError):
        amount = None
        errors.append("Invalid transaction amount")
    currency = str(row.get("currency","")).strip().upper()
    if not re.fullmatch(r"[A-Z]{3}", currency):
        errors.append("Currency must be a three-letter code")
    ref = row.get("source_transaction_id")
    ref = None if pd.isna(ref) else (str(ref).strip() or None)
    desc = row.get("description")
    desc = None if pd.isna(desc) else (str(desc).strip() or None)
    return {"valid": not errors, "transaction_date": dt, "amount": amount,
            "currency": currency, "source_transaction_id": ref,
            "description": desc, "errors": errors}
