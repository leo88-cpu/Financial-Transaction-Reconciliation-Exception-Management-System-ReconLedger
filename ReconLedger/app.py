from flask import Flask, render_template, redirect, url_for, session, jsonify
from flask_wtf.csrf import CSRFProtect
from config import Config
from database.connection import get_connection
from modules.authentication.routes import auth_bp
from modules.transactions.routes import transactions_bp
from modules.reconciliation.routes import reconciliation_bp
from modules.exceptions.routes import exceptions_bp
from modules.audit.routes import audit_bp
from modules.analytics.routes import analytics_bp
from modules.reports.routes import reports_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CSRFProtect(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(reconciliation_bp)
    app.register_blueprint(exceptions_bp)
    app.register_blueprint(audit_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(reports_bp)

    @app.route("/")
    def home():
        return redirect(url_for("dashboard") if session.get("user_id") else url_for("auth.login"))

    @app.route("/dashboard")
    def dashboard():
        if not session.get("user_id"):
            return redirect(url_for("auth.login"))
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM transactions")
                total = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM reconciliation_matches")
                matched = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM exceptions WHERE status IN ('open','investigating')")
                open_exceptions = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM reconciliation_runs")
                runs = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM data_sources")
                sources = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM import_batches")
                batches = cur.fetchone()[0]
            return render_template("dashboard.html", total=total, matched=matched,
                                   open_exceptions=open_exceptions, runs=runs,
                                   sources=sources, batches=batches)
        finally:
            conn.close()

    @app.route("/health")
    def health():
        try:
            conn = get_connection()
            conn.close()
            return jsonify(status="healthy", database="connected"), 200
        except Exception:
            return jsonify(status="degraded", database="unavailable"), 503

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
