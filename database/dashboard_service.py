
from database.connection import get_connection


def get_dashboard_stats(admin_id):
    if not admin_id:
        return None

    connection = get_connection()

    if not connection:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                (
                    SELECT COUNT(*)
                    FROM books
                    WHERE admin_id = %s
                      AND is_active = 1
                ) AS total_books,

                (
                    SELECT COUNT(*)
                    FROM members
                    WHERE admin_id = %s
                      AND is_active = 1
                ) AS total_members,

                (
                    SELECT COUNT(*)
                    FROM transactions
                    WHERE admin_id = %s
                      AND status = 'Issued'
                ) AS books_issued,

                (
                    SELECT COUNT(*)
                    FROM transactions
                    WHERE admin_id = %s
                      AND status = 'Issued'
                      AND due_date < CURDATE()
                ) AS overdue_books
        """

        cursor.execute(
            query,
            (admin_id, admin_id, admin_id, admin_id)
        )

        return cursor.fetchone()

    except Exception as error:
        print("Dashboard statistics error:", error)
        return None

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_recent_activity(admin_id, limit=10):
    if not admin_id:
        return []

    connection = get_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                t.transaction_id,
                b.title AS book_title,
                m.full_name AS member_name,
                t.issue_date,
                t.due_date,
                t.return_date,
                t.status,
                t.fine_amount
            FROM transactions t
            JOIN books b
                ON t.book_id = b.book_id
            JOIN members m
                ON t.member_id = m.member_id
            WHERE t.admin_id = %s
              AND b.admin_id = %s
              AND m.admin_id = %s
            ORDER BY t.transaction_id DESC
            LIMIT %s
            """,
            (admin_id, admin_id, admin_id, limit)
        )

        return cursor.fetchall()

    except Exception as error:
        print("Recent activity error:", error)
        return []

    finally:
        if cursor:
            cursor.close()

        connection.close()
