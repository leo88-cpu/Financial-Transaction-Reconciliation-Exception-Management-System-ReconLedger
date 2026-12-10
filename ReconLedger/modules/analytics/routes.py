from flask import Blueprint,render_template,session,redirect,url_for
from database.connection import get_connection
analytics_bp=Blueprint("analytics",__name__)
@analytics_bp.route("/analytics")
def analytics():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT currency,COUNT(*),COALESCE(SUM(amount),0) FROM transactions GROUP BY currency ORDER BY currency""")
            by_currency=cur.fetchall()
            cur.execute("""SELECT DATE_TRUNC('month',transaction_date)::date,COUNT(*),COALESCE(SUM(amount),0)
                FROM transactions GROUP BY 1 ORDER BY 1 DESC LIMIT 12""")
            monthly=cur.fetchall()
        return render_template("analytics.html",by_currency=by_currency,monthly=monthly)
    finally: conn.close()
