
from database.connection import get_connection
from database.history_service import ensure_history_tables, log_history


def add_member(full_name, email, phone, department, admin_id):
    if not admin_id:
        return False, "Admin authentication required."

    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor()
        ensure_history_tables(cursor)

        full_name = full_name.strip()
        email = email.strip() or None
        phone = phone.strip() or None
        department = department.strip() or None

        cursor.execute("""
            INSERT INTO members
                (full_name, email, phone, department, admin_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (full_name, email, phone, department, admin_id))

        member_id = cursor.lastrowid

        log_history(
            cursor, "member", member_id, "ADDED", full_name,
            {
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "department": department
            },
            admin_id=admin_id
        )

        connection.commit()
        return True, "Member registered successfully!"

    except Exception as error:
        connection.rollback()
        error_text = str(error)

        if "1062" in error_text or "Duplicate entry" in error_text:
            return False, (
                "This email or another unique value is already registered."
            )

        return False, error_text

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_all_members(admin_id):
    if not admin_id:
        return []

    connection = get_connection()

    if not connection:
        print("Database connection failed while fetching members.")
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT member_id, full_name, email, phone,
                   department, joined_at, is_active
            FROM members
            WHERE is_active = 1
              AND admin_id = %s
            ORDER BY member_id DESC
        """, (admin_id,))

        return cursor.fetchall()

    except Exception as error:
        print("Error fetching members:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_member(
    member_id, full_name, email, phone, department, admin_id
):
    if not admin_id:
        return False, "Admin authentication required."

    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        ensure_history_tables(cursor)

        cursor.execute("""
            SELECT member_id, full_name, email, phone, department
            FROM members
            WHERE member_id = %s
              AND admin_id = %s
              AND is_active = 1
            FOR UPDATE
        """, (member_id, admin_id))

        old_member = cursor.fetchone()

        if not old_member:
            connection.rollback()
            return False, "Active member not found for this admin."

        full_name = full_name.strip()
        email = email.strip() or None
        phone = phone.strip() or None
        department = department.strip() or None

        cursor.execute("""
            UPDATE members
            SET full_name = %s,
                email = %s,
                phone = %s,
                department = %s
            WHERE member_id = %s
              AND admin_id = %s
              AND is_active = 1
        """, (
            full_name, email, phone, department,
            member_id, admin_id
        ))

        log_history(
            cursor, "member", member_id, "UPDATED", full_name,
            {
                "before": old_member,
                "after": {
                    "full_name": full_name,
                    "email": email,
                    "phone": phone,
                    "department": department
                }
            },
            admin_id=admin_id
        )

        connection.commit()
        return True, "Member updated successfully!"

    except Exception as error:
        connection.rollback()
        error_text = str(error)

        if "1062" in error_text or "Duplicate entry" in error_text:
            return False, (
                "This email or another unique value is already in use."
            )

        return False, error_text

    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_member(member_id, admin_id):
    if not admin_id:
        return False, "Admin authentication required."

    connection = get_connection()

    if not connection:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)
        ensure_history_tables(cursor)

        cursor.execute("""
            SELECT member_id, full_name, email, phone, department
            FROM members
            WHERE member_id = %s
              AND admin_id = %s
              AND is_active = 1
            FOR UPDATE
        """, (member_id, admin_id))

        member = cursor.fetchone()

        if not member:
            connection.rollback()
            return False, "Active member not found for this admin."

        cursor.execute("""
            UPDATE members
            SET is_active = 0
            WHERE member_id = %s
              AND admin_id = %s
              AND is_active = 1
        """, (member_id, admin_id))

        log_history(
            cursor, "member", member_id, "DELETED",
            member["full_name"], member,
            admin_id=admin_id
        )

        connection.commit()
        return True, (
            "Member removed from the active list. History preserved!"
        )

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        if cursor:
            cursor.close()
        connection.close()
