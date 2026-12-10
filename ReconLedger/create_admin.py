import getpass, re
from database.connection import get_connection
from modules.authentication.security import hash_password

def main():
    print("ReconLedger administrator setup")
    name=input("Full name: ").strip()
    email=input("Email: ").strip().lower()
    if not name or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email):
        raise SystemExit("Enter a valid name and email.")
    password=getpass.getpass("Password (12+ characters): ")
    confirm=getpass.getpass("Confirm password: ")
    if len(password)<12 or password!=confirm:
        raise SystemExit("Password must be 12+ characters and match confirmation.")
    conn=get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO app_users(full_name,email,password_hash,role) VALUES(%s,%s,%s,'admin') RETURNING user_id",
                            (name,email,hash_password(password)))
                print("Administrator created. User ID:",cur.fetchone()[0])
    finally: conn.close()
if __name__=="__main__": main()
