from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from database.connection import get_connection
from modules.reconciliation.duplicate_detector import detect_duplicates
from modules.audit.logger import log_action

reconciliation_bp=Blueprint("reconciliation",__name__)

@reconciliation_bp.route("/reconciliation/duplicates")
def duplicate_records():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT source_id,source_name FROM data_sources ORDER BY source_name")
            sources=cur.fetchall()
        results=[]
        for sid,name in sources:
            for item in detect_duplicates(conn,sid):
                item["source_name"]=name; results.append(item)
        return render_template("duplicate_records.html",duplicates=results)
    finally: conn.close()

@reconciliation_bp.route("/reconciliation",methods=["GET","POST"])
def reconciliation_home():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    if request.method=="POST":
        internal=request.form.get("internal_source","")
        external=request.form.get("external_source","")
        if not internal.isdigit() or not external.isdigit() or internal==external:
            flash("Choose two different data sources.","error")
            return redirect(url_for("reconciliation.reconciliation_home"))
        conn=get_connection()
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO reconciliation_runs(started_by) VALUES(%s) RETURNING run_id",(session["user_id"],))
                    run_id=cur.fetchone()[0]
                    cur.execute("""SELECT t.transaction_id,t.source_transaction_id,t.transaction_date,t.amount,t.currency
                        FROM transactions t WHERE t.source_id=%s ORDER BY t.transaction_id""",(int(internal),))
                    left=cur.fetchall()
                    cur.execute("""SELECT t.transaction_id,t.source_transaction_id,t.transaction_date,t.amount,t.currency
                        FROM transactions t WHERE t.source_id=%s ORDER BY t.transaction_id""",(int(external),))
                    right=cur.fetchall()
                    unmatched=set(range(len(right)))
                    matched=0
                    for a in left:
                        candidates=[j for j in unmatched if right[j][1] and a[1] and right[j][1]==a[1] and right[j][4]==a[4]]
                        if not candidates:
                            candidates=[j for j in unmatched if right[j][2]==a[2] and right[j][3]==a[3] and right[j][4]==a[4]]
                        if candidates:
                            j=candidates[0]; b=right[j]; unmatched.remove(j); matched+=1
                            cur.execute("""INSERT INTO reconciliation_matches
                                (run_id,internal_transaction_id,external_transaction_id,match_type,confidence)
                                VALUES(%s,%s,%s,%s,%s)""",
                                (run_id,a[0],b[0],"exact",100))
                        else:
                            cur.execute("""INSERT INTO exceptions(run_id,internal_transaction_id,exception_type)
                                VALUES(%s,%s,'missing_external')""",(run_id,a[0]))
                    for j in unmatched:
                        cur.execute("""INSERT INTO exceptions(run_id,external_transaction_id,exception_type)
                            VALUES(%s,%s,'missing_internal')""",(run_id,right[j][0]))
                    cur.execute("""UPDATE reconciliation_runs SET status='completed',completed_at=CURRENT_TIMESTAMP,
                        summary=%s::jsonb WHERE run_id=%s""",
                        ('{"internal_records":%d,"external_records":%d,"matched":%d,"unmatched":%d}'%(len(left),len(right),matched,len(left)+len(right)-2*matched),run_id))
                    log_action(conn,session["user_id"],"reconciliation_run","reconciliation_run",run_id,
                               {"matched":matched,"unmatched":len(left)+len(right)-2*matched},request.remote_addr)
            flash(f"Run #{run_id} completed. {matched} matches created.","success")
            return redirect(url_for("reconciliation.matched_records"))
        finally: conn.close()
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT source_id,source_name,source_type FROM data_sources ORDER BY source_name")
            sources=cur.fetchall()
        return render_template("reconciliation.html",sources=sources)
    finally: conn.close()

@reconciliation_bp.route("/reconciliation/matched")
def matched_records():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT m.match_id,m.run_id,a.source_transaction_id,b.source_transaction_id,
                a.amount,a.currency,m.confidence,m.matched_at
                FROM reconciliation_matches m JOIN transactions a ON a.transaction_id=m.internal_transaction_id
                JOIN transactions b ON b.transaction_id=m.external_transaction_id
                ORDER BY m.matched_at DESC LIMIT 500""")
            rows=cur.fetchall()
        return render_template("matched_records.html",rows=rows)
    finally: conn.close()

@reconciliation_bp.route("/reconciliation/unmatched")
def unmatched_records():
    if not session.get("user_id"): return redirect(url_for("auth.login"))
    conn=get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT e.exception_id,e.exception_type,e.status,
                COALESCE(a.source_transaction_id,b.source_transaction_id),e.created_at
                FROM exceptions e LEFT JOIN transactions a ON a.transaction_id=e.internal_transaction_id
                LEFT JOIN transactions b ON b.transaction_id=e.external_transaction_id
                ORDER BY e.created_at DESC LIMIT 500""")
            rows=cur.fetchall()
        return render_template("unmatched_records.html",rows=rows)
    finally: conn.close()
