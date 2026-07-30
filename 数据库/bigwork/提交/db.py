import pymysql

from config import DB_CONFIG


def get_connection():
    return pymysql.connect(
        **DB_CONFIG,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def fetch_all(sql, params=None):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()
    finally:
        connection.close()


def execute(sql, params=None):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            affected_rows = cursor.execute(sql, params or ())
        connection.commit()
        return affected_rows
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def call_procedure(proc_name, args):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.callproc(proc_name, args)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def check_connection():
    fetch_all("SELECT 1 AS ok")
    return True
