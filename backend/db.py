"""
Small MySQL connection helper for GlobalHire.

Uses a lightweight connection pool so Flask request handlers can grab a
connection cheaply without re-authenticating on every query.
"""

import mysql.connector
from mysql.connector import pooling

from config import Config

_pool = None


def get_pool():
    global _pool
    if _pool is None:
        _pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="GlobalHire_pool",
            pool_size=8,
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB,
            autocommit=True,
        )
    return _pool


def get_conn():
    """Return a pooled connection. Caller is responsible for closing it
    (closing returns it to the pool rather than actually disconnecting)."""
    return get_pool().get_connection()


def query(sql, params=None, fetchone=False, fetchall=False):
    """Run a SELECT and optionally fetch results as dict rows."""
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        if fetchone:
            result = cur.fetchone()
        elif fetchall:
            result = cur.fetchall()
        else:
            result = None
        cur.close()
        return result
    finally:
        conn.close()


def execute(sql, params=None):
    """Run an INSERT/UPDATE/DELETE and return (lastrowid, rowcount)."""
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        last_id, row_count = cur.lastrowid, cur.rowcount
        cur.close()
        return last_id, row_count
    finally:
        conn.close()
