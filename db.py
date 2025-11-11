import sqlite3
from contextlib import contextmanager

inventory_file = "inventory_db_copy.db"
@contextmanager
def db_cursor():
    conn = sqlite3.connect(inventory_file)
    conn.row_factory = sqlite3.Row #allows returned rows to be indexed by column name
    cur = conn.cursor()
    try:
        yield cur
        conn.commit()
    finally:
        conn.close()
        
def query(sql, params=(), one=False):
    with db_cursor() as cur:
        cur.execute(sql, params)
        data = cur.fetchall()
        if one:
            return data[0]
        else:
            return data
    

def parts_below_threshold():
    return query('''
    SELECT name, qty_stock FROM Parts WHERE qty_stock < threshold
    ''')