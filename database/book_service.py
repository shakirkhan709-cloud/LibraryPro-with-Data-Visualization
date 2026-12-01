
from database.connection import get_connection
from database.history_service import ensure_history_tables, log_history


def _ensure_book_active_column(cursor):
    cursor.execute("SHOW COLUMNS FROM books LIKE 'is_active'")

    if not cursor.fetchone():
        cursor.execute("""
            ALTER TABLE books
            ADD COLUMN is_active TINYINT(1) NOT NULL DEFAULT 1
        """)


def add_book(
    isbn, title, author, category, publisher, year, copies, admin_id
):
    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor()
        ensure_history_tables(cursor)
        _ensure_book_active_column(cursor)

        if not admin_id:
            return False, "Admin authentication required."

        title = title.strip()
        author = author.strip()
        isbn = isbn.strip() or None
        category = category.strip() or None
        publisher = publisher.strip() or None
        year = year or None

        cursor.execute("""
            INSERT INTO books (
                isbn, title, author, category, publisher,
                published_year, total_copies, available_copies,
                is_active, admin_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 1, %s)
        """, (
            isbn, title, author, category, publisher,
            year, copies, copies, admin_id
        ))

        book_id = cursor.lastrowid

        log_history(
            cursor, "book", book_id, "ADDED", title,
            {
                "isbn": isbn,
                "title": title,
                "author": author,
                "category": category,
                "publisher": publisher,
                "published_year": year,
                "total_copies": copies,
                "available_copies": copies
            },
            admin_id=admin_id
        )

        connection.commit()
        return True, "Book added successfully!"

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_all_books(admin_id):
    if not admin_id:
        return []

    connection = get_connection()

    if not connection:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        _ensure_book_active_column(cursor)

        cursor.execute("""
            SELECT book_id, isbn, title, author, category,
                   publisher, published_year,
                   total_copies, available_copies
            FROM books
            WHERE is_active = 1
              AND admin_id = %s
            ORDER BY book_id DESC
        """, (admin_id,))

        return cursor.fetchall()

    except Exception as error:
        print("Error fetching books:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_book(
    book_id, isbn, title, author, category,
    publisher, year, copies, admin_id
):
    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        ensure_history_tables(cursor)
        _ensure_book_active_column(cursor)

        if not admin_id:
            return False, "Admin authentication required."

        cursor.execute("""
            SELECT book_id, isbn, title, author, category,
                   publisher, published_year,
                   total_copies, available_copies
            FROM books
            WHERE book_id = %s
              AND admin_id = %s
              AND is_active = 1
            FOR UPDATE
        """, (book_id, admin_id))

        old_book = cursor.fetchone()

        if not old_book:
            connection.rollback()
            return False, "Active book not found for this admin."

        issued_copies = (
            old_book["total_copies"] - old_book["available_copies"]
        )

        if copies < issued_copies:
            connection.rollback()
            return False, (
                f"Cannot set copies below {issued_copies}; "
                "some copies are currently issued."
            )

        title = title.strip()
        author = author.strip()
        isbn = isbn.strip() or None
        category = category.strip() or None
        publisher = publisher.strip() or None
        year = year or None

        cursor.execute("""
            UPDATE books
            SET isbn = %s,
                title = %s,
                author = %s,
                category = %s,
                publisher = %s,
                published_year = %s,
                total_copies = %s,
                available_copies = %s
            WHERE book_id = %s
              AND admin_id = %s
              AND is_active = 1
        """, (
            isbn, title, author, category, publisher,
            year, copies, copies - issued_copies,
            book_id, admin_id
        ))

        log_history(
            cursor, "book", book_id, "UPDATED", title,
            {
                "before": old_book,
                "after": {
                    "isbn": isbn,
                    "title": title,
                    "author": author,
                    "category": category,
                    "publisher": publisher,
                    "published_year": year,
                    "total_copies": copies,
                    "available_copies": copies - issued_copies
                }
            },
            admin_id=admin_id
        )

        connection.commit()
        return True, "Book updated successfully!"

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_book(book_id, admin_id):
    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        ensure_history_tables(cursor)
        _ensure_book_active_column(cursor)

        if not admin_id:
            return False, "Admin authentication required."

        cursor.execute("""
            SELECT book_id, isbn, title, author, category,
                   publisher, published_year,
                   total_copies, available_copies
            FROM books
            WHERE book_id = %s
              AND admin_id = %s
              AND is_active = 1
            FOR UPDATE
        """, (book_id, admin_id))

        book = cursor.fetchone()

        if not book:
            connection.rollback()
            return False, "Active book not found for this admin."

        cursor.execute("""
            UPDATE books
            SET is_active = 0
            WHERE book_id = %s
              AND admin_id = %s
              AND is_active = 1
        """, (book_id, admin_id))

        log_history(
            cursor, "book", book_id, "DELETED",
            book["title"], book,
            admin_id=admin_id
        )

        connection.commit()
        return True, "Book removed from the active list. History preserved!"

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        if cursor:
            cursor.close()
        connection.close()
