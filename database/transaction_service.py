
from datetime import date, timedelta

from database.connection import get_connection


# Library rules
LOAN_DAYS = 14
FINE_PER_DAY = 5


def issue_book(book_id, member_id, admin_id):
    if not admin_id:
        return False, "Admin authentication required."

    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Verify that this book belongs to the logged-in admin.
        cursor.execute("""
            SELECT available_copies
            FROM books
            WHERE book_id = %s
              AND admin_id = %s
              AND is_active = 1
            FOR UPDATE
        """, (book_id, admin_id))

        book = cursor.fetchone()

        if not book:
            connection.rollback()
            return False, "Book not found in your library."

        if book["available_copies"] < 1:
            connection.rollback()
            return False, "No copies available."

        # Verify that the member belongs to the same admin.
        cursor.execute("""
            SELECT is_active
            FROM members
            WHERE member_id = %s
              AND admin_id = %s
        """, (member_id, admin_id))

        member = cursor.fetchone()

        if not member:
            connection.rollback()
            return False, "Member not found in your library."

        if not member["is_active"]:
            connection.rollback()
            return False, "This member is inactive."

        issue_date = date.today()
        due_date = issue_date + timedelta(days=LOAN_DAYS)

        cursor.execute("""
            INSERT INTO transactions (
                book_id, member_id, admin_id,
                issue_date, due_date, status, fine_amount
            )
            VALUES (%s, %s, %s, %s, %s, 'Issued', 0.00)
        """, (
            book_id, member_id, admin_id,
            issue_date, due_date
        ))

        cursor.execute("""
            UPDATE books
            SET available_copies = available_copies - 1
            WHERE book_id = %s
              AND admin_id = %s
              AND available_copies > 0
        """, (book_id, admin_id))

        if cursor.rowcount != 1:
            connection.rollback()
            return False, "Could not update available book copies."

        connection.commit()
        return True, f"Book issued successfully. Due date: {due_date}"

    except Exception as error:
        connection.rollback()
        return False, f"Could not issue book: {error}"

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_all_transactions(admin_id):
    if not admin_id:
        return []

    connection = get_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                t.transaction_id,
                t.book_id,
                b.title AS book_title,
                t.member_id,
                m.full_name AS member_name,
                t.issue_date,
                t.due_date,
                t.return_date,
                t.status,
                t.fine_amount
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            WHERE t.admin_id = %s
              AND b.admin_id = %s
              AND m.admin_id = %s
            ORDER BY t.transaction_id DESC
        """, (admin_id, admin_id, admin_id))

        return cursor.fetchall()

    except Exception as error:
        print("Error fetching transactions:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def return_book(transaction_id, admin_id):
    if not admin_id:
        return False, "Admin authentication required."

    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Only this admin's transaction can be returned.
        cursor.execute("""
            SELECT book_id, due_date, status
            FROM transactions
            WHERE transaction_id = %s
              AND admin_id = %s
            FOR UPDATE
        """, (transaction_id, admin_id))

        transaction = cursor.fetchone()

        if not transaction:
            connection.rollback()
            return False, "Transaction not found in your library."

        if transaction["status"] != "Issued":
            connection.rollback()
            return False, "This book has already been returned."

        # Verify ownership of the linked book.
        cursor.execute("""
            SELECT book_id
            FROM books
            WHERE book_id = %s
              AND admin_id = %s
            FOR UPDATE
        """, (transaction["book_id"], admin_id))

        if not cursor.fetchone():
            connection.rollback()
            return False, "Book ownership verification failed."

        today = date.today()
        overdue_days = max(
            0, (today - transaction["due_date"]).days
        )
        fine = overdue_days * FINE_PER_DAY

        cursor.execute("""
            UPDATE transactions
            SET status = 'Returned',
                return_date = %s,
                fine_amount = %s
            WHERE transaction_id = %s
              AND admin_id = %s
              AND status = 'Issued'
        """, (today, fine, transaction_id, admin_id))

        if cursor.rowcount != 1:
            connection.rollback()
            return False, "Transaction could not be updated."

        cursor.execute("""
            UPDATE books
            SET available_copies = available_copies + 1
            WHERE book_id = %s
              AND admin_id = %s
        """, (transaction["book_id"], admin_id))

        if cursor.rowcount != 1:
            connection.rollback()
            return False, "Could not update available book copies."

        connection.commit()

        return True, (
            f"Book returned successfully. "
            f"Overdue days: {overdue_days}. Fine: Rs. {fine:.2f}"
        )

    except Exception as error:
        connection.rollback()
        return False, f"Could not return book: {error}"

    finally:
        if cursor:
            cursor.close()
        connection.close()
