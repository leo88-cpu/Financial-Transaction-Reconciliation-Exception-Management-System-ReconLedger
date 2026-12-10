from flask import Blueprint,session,redirect,url_for,Response
from database.connection import get_connection
import csv,io
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfgen import canvas
reports_bp=Blueprint("reports",__name__)
@reports_bp.route("/reports")
def reports_home():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    return redirect(url_for("reports.csv_report"))
@reports_bp.route("/reports/csv")
def csv_report():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT t.transaction_id,t.source_transaction_id,t.transaction_date,t.amount,t.currency,
                s.source_name,t.description FROM transactions t JOIN data_sources s ON s.source_id=t.source_id
                ORDER BY t.transaction_date DESC""")
            rows=cur.fetchall()
        out=io.StringIO(); w=csv.writer(out)
        w.writerow(["Transaction ID","Reference","Date","Amount","Currency","Source","Description"]); w.writerows(rows)
        return Response("\\ufeff"+out.getvalue(),mimetype="text/csv",
                        headers={"Content-Disposition":"attachment; filename=reconledger_transactions.csv"})
    finally: conn.close()
@reports_bp.route("/reports/pdf")
def pdf_report():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT transaction_id,source_transaction_id,transaction_date,amount,currency
                FROM transactions ORDER BY transaction_date DESC LIMIT 500""")
            rows=cur.fetchall()
        buf=io.BytesIO(); c=canvas.Canvas(buf,pagesize=landscape(A4)); width,height=landscape(A4)
        c.setFont("Helvetica-Bold",16); c.drawString(40,height-40,"ReconLedger | Transaction Report")
        y=height-75; c.setFont("Helvetica-Bold",9)
        c.drawString(40,y,"ID        Reference                    Date                    Amount          Currency")
        c.setFont("Helvetica",8)
        for r in rows:
            y-=16
            if y<40: c.showPage(); y=height-45; c.setFont("Helvetica",8)
            c.drawString(40,y,f"{r[0]}    {str(r[1] or '-')[:24]:24}    {r[2]}    {r[3]}    {r[4]}")
        c.save(); buf.seek(0)
        return Response(buf.getvalue(),mimetype="application/pdf",
                        headers={"Content-Disposition":"attachment; filename=reconledger_report.pdf"})
    finally: conn.close()
