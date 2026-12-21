from sqlite3 import connect


def list_users(conn):
    return conn.execute("SELECT id, email FROM users").fetchall()


def count_users(conn):
    return conn.execute("SELECT count(*) FROM users").fetchone()[0]
