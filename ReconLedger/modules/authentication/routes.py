from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.connection import get_connection
from modules.authentication.security import verify_password
from modules.audit.logger import log_action

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        if not email or not password:
            flash("Enter your email and password.", "error")
            return render_template("login.html")
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""SELECT user_id, full_name, password_hash, role
                               FROM app_users WHERE LOWER(email)=%s AND is_active=TRUE""", (email,))
                user = cur.fetchone()
            if user and verify_password(password, user[2]):
                session.clear()
                session.update(user_id=user[0], full_name=user[1], role=user[3])
                with conn:
                    log_action(conn, user[0], "login", "user", user[0], {}, request.remote_addr)
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "error")
        finally:
            conn.close()
    return render_template("login.html")

@auth_bp.route("/logout", methods=["POST"])
def logout():
    user_id = session.get("user_id")
    if user_id:
        conn = get_connection()
        try:
            with conn:
                log_action(conn, user_id, "logout", "user", user_id, {}, request.remote_addr)
        finally:
            conn.close()
    session.clear()
    return redirect(url_for("auth.login"))
