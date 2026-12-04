import sqlite3

def run_query(db_path: str, sql: str):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(sql)
        conn.commit()
        return cur.fetchall()
    finally:
        conn.close()
