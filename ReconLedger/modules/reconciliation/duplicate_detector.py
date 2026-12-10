def detect_duplicates(connection, source_id):
    with connection.cursor() as cur:
        cur.execute("""SELECT source_transaction_id,COUNT(*),
            ARRAY_AGG(transaction_id ORDER BY transaction_id)
            FROM transactions WHERE source_id=%s
            AND source_transaction_id IS NOT NULL AND BTRIM(source_transaction_id)<>''
            GROUP BY source_transaction_id HAVING COUNT(*)>1
            ORDER BY source_transaction_id""",(source_id,))
        return [{"source_transaction_id":r[0],"duplicate_count":r[1],"transaction_ids":r[2]} for r in cur.fetchall()]
