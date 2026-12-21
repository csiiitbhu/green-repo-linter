from sqlite3 import connect


def list_users(conn):
    return conn.execute("SELECT * FROM users").fetchall()
