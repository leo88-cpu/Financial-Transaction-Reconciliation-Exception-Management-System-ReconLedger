import json

def log_action(connection, user_id, action, entity_type, entity_id=None, details=None, ip_address=None):
    with connection.cursor() as cur:
        cur.execute("""
            INSERT INTO audit_logs (user_id, action, entity_type, entity_id, details, ip_address)
            VALUES (%s, %s, %s, %s, %s::jsonb, %s)
        """, (user_id, action, entity_type, entity_id,
              json.dumps(details or {}), ip_address))
