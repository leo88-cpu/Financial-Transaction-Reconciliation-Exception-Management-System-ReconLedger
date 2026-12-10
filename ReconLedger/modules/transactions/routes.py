from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from database.connection import get_connection
from modules.transactions.importer import import_transactions
from modules.audit.logger import log_action

transactions_bp = Blueprint("transactions", __name__)

def login_required():
    return not bool(session.get("user_id"))

@transactions_bp.route("/transactions")
def transactions():
    if login_required(): return redirect(url_for("auth.login"))
    search = request.args.get("search","").strip()
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT t.transaction_id,t.source_transaction_id,t.transaction_date,
                t.amount,t.currency,t.description,s.source_name
                FROM transactions t JOIN data_sources s ON s.source_id=t.source_id
                WHERE (%s='' OR COALESCE(t.source_transaction_id,'') ILIKE %s
                OR COALESCE(t.description,'') ILIKE %s)
                ORDER BY t.transaction_date DESC,t.transaction_id DESC LIMIT 500""",
                (search,f"%{search}%",f"%{search}%"))
            rows=cur.fetchall()
        return render_template("transactions.html", transactions=rows, search=search)
    finally: conn.close()

@transactions_bp.route("/transactions/import", methods=["GET","POST"])
def import_data():
    if login_required(): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT source_id,source_name FROM data_sources ORDER BY source_name")
            sources=cur.fetchall()
        if request.method=="POST":
            source=request.form.get("source_id","")
            upload=request.files.get("file")
            if not source.isdigit() or not upload or not upload.filename:
                flash("Choose a data source and a file.","error")
            else:
                result=import_transactions(upload,int(source),session["user_id"],conn)
                with conn:
                    log_action(conn,session["user_id"],"import","import_batch",result["batch_id"],
                               {"imported":result["imported"],"rejected":result["rejected"]},request.remote_addr)
                flash(f"Imported {result['imported']} records; rejected {result['rejected']}.","success")
                return redirect(url_for("transactions.import_history"))
        return render_template("import_data.html",sources=sources)
    except ValueError as exc:
        conn.rollback(); flash(str(exc),"error")
        return redirect(url_for("transactions.import_data"))
    finally: conn.close()

@transactions_bp.route("/transactions/history")
def import_history():
    if login_required(): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT b.batch_id,b.file_name,s.source_name,b.total_records,
                b.rejected_records,b.imported_at,u.full_name
                FROM import_batches b JOIN data_sources s ON s.source_id=b.source_id
                LEFT JOIN app_users u ON u.user_id=b.imported_by
                ORDER BY b.imported_at DESC LIMIT 200""")
            batches=cur.fetchall()
        return render_template("import_history.html",batches=batches)
    finally: conn.close()
