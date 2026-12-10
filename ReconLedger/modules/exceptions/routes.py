from flask import Blueprint,render_template,request,redirect,url_for,session,flash
from database.connection import get_connection
from modules.audit.logger import log_action
exceptions_bp=Blueprint("exceptions",__name__)

@exceptions_bp.route("/exceptions")
def exceptions_list():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT e.exception_id,e.exception_type,e.status,
                COALESCE(a.source_transaction_id,b.source_transaction_id),e.created_at,
                u.full_name,e.resolution_note
                FROM exceptions e LEFT JOIN transactions a ON a.transaction_id=e.internal_transaction_id
                LEFT JOIN transactions b ON b.transaction_id=e.external_transaction_id
                LEFT JOIN app_users u ON u.user_id=e.assigned_to ORDER BY e.created_at DESC LIMIT 500""")
            rows=cur.fetchall()
        return render_template("exceptions.html",rows=rows)
    finally: conn.close()

@exceptions_bp.route("/exceptions/<int:exception_id>/update",methods=["POST"])
def update_exception(exception_id):
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    status=request.form.get("status","")
    note=request.form.get("resolution_note","").strip()
    if status not in {"open","investigating","resolved","ignored"}:
        flash("Invalid exception status.","error"); return redirect(url_for("exceptions.exceptions_list"))
    conn=get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""UPDATE exceptions SET status=%s,resolution_note=%s,
                    assigned_to=%s,resolved_at=CASE WHEN %s='resolved' THEN CURRENT_TIMESTAMP ELSE NULL END
                    WHERE exception_id=%s""",(status,note,session["user_id"],status,exception_id))
                if cur.rowcount:
                    log_action(conn,session["user_id"],"update_exception","exception",exception_id,
                               {"status":status},request.remote_addr)
        flash("Exception updated.","success")
    finally: conn.close()
    return redirect(url_for("exceptions.exceptions_list"))
