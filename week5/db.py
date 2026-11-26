import os

import pymysql
from pymysql.cursors import DictCursor


def connect():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=DictCursor,
        connect_timeout=5,
        read_timeout=10,
        write_timeout=10,
        autocommit=False,
    )


def create_conversation():
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute("INSERT INTO conversations () VALUES ()")
            conversation_id = cursor.lastrowid
        connection.commit()
        return conversation_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def add_message(conversation_id, role, content):
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO messages (conversation_id, role, content)
                VALUES (%s, %s, %s)
                """,
                (conversation_id, role, content),
            )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_messages(conversation_id):
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT role, content, created_at
                FROM messages
                WHERE conversation_id = %s
                ORDER BY id
                """,
                (conversation_id,),
            )
            return cursor.fetchall()
    finally:
        connection.close()
