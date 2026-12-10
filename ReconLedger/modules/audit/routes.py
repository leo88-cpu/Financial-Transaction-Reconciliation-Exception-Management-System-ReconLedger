from flask import Blueprint,render_template,session,redirect,url_for
from database.connection import get_connection
audit_bp=Blueprint("audit",__name__)
@audit_bp.route("/audit")
def audit_logs():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    if session.get("role")!="admin": return "Administrator access required",403
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT a.audit_id,u.full_name,a.action,a.entity_type,a.entity_id,a.details,a.ip_address,a.created_at
                FROM audit_logs a LEFT JOIN app_users u ON u.user_id=a.user_id
                ORDER BY a.created_at DESC LIMIT 500""")
            rows=cur.fetchall()
        return render_template("audit_logs.html",rows=rows)
    finally: conn.close()
