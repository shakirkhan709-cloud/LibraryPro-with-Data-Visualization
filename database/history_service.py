
from database.connection import get_connection
import json


def ensure_history_tables(cursor):
    """Create history tables if they do not exist."""

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS book_history (
            history_id BIGINT AUTO_INCREMENT PRIMARY KEY,
            book_id BIGINT NULL,
            admin_id INT NULL,
            action VARCHAR(20) NOT NULL,
            record_name VARCHAR(255) NOT NULL,
            details LONGTEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS member_history (
            history_id BIGINT AUTO_INCREMENT PRIMARY KEY,
            member_id BIGINT NULL,
            admin_id INT NULL,
            action VARCHAR(20) NOT NULL,
            record_name VARCHAR(255) NOT NULL,
            details LONGTEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


def log_history(
    cursor,
    entity_type,
    record_id,
    action,
    record_name,
    details,
    admin_id=None
):
    """Write a history entry for the specified admin."""

    if entity_type == "book":
        table = "book_history"
        id_column = "book_id"
    elif entity_type == "member":
        table = "member_history"
        id_column = "member_id"
    else:
        raise ValueError("Invalid history entity type.")

    if not admin_id:
        raise ValueError("Admin ID is required to log history.")

    cursor.execute(
        f"""
        INSERT INTO {table}
            ({id_column}, admin_id, action, record_name, details)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            record_id,
            admin_id,
            action,
            str(record_name),
            json.dumps(details, ensure_ascii=False, default=str)
        )
    )


def get_book_history(admin_id):
    return _get_history("book_history", admin_id)


def get_member_history(admin_id):
    return _get_history("member_history", admin_id)


def _get_history(table, admin_id):
    if not admin_id:
        return []

    if table not in ("book_history", "member_history"):
        return []

    connection = get_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        ensure_history_tables(cursor)

        cursor.execute(
            f"""
            SELECT *
            FROM {table}
            WHERE admin_id = %s
            ORDER BY history_id DESC
            """,
            (admin_id,)
        )

        return cursor.fetchall()

    except Exception as error:
        print("History fetch error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()
