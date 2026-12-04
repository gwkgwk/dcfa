import sqlite3

def run_query(db_path: str, sql: str):
    normalized = sql.strip().upper()
    if not normalized.startswith('SELECT'):
        raise PermissionError('Only read-only SELECT queries are permitted')
    conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()
