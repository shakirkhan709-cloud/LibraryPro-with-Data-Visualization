
import os
import hmac
import hashlib
import secrets
from datetime import datetime, timedelta

from database.connection import get_connection


# Local development only. Keep disabled in production.
DEV_OTP_MODE = os.getenv("LIBRARYPRO_DEV_OTP", "false").lower() == "true"

OTP_EXPIRY_MINUTES = 5
MAX_OTP_ATTEMPTS = 5
PASSWORD_ITERATIONS = 600_000


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    ).hex()
    return salt.hex(), password_hash


def verify_password(password, salt_hex, expected_hash):
    _, entered_hash = hash_password(
        password, bytes.fromhex(salt_hex)
    )
    return hmac.compare_digest(entered_hash, expected_hash)


def hash_otp(otp, salt):
    return hashlib.sha256((salt + otp).encode("utf-8")).hexdigest()


def ensure_admin_tables():
    """Create admin tables without changing existing library tables."""
    connection = get_connection()
    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_accounts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                username VARCHAR(50) NOT NULL UNIQUE,
                mobile VARCHAR(16) NOT NULL UNIQUE,
                password_salt VARCHAR(32) NOT NULL,
                password_hash VARCHAR(128) NOT NULL,
                is_verified BOOLEAN NOT NULL DEFAULT FALSE,
                profile_photo VARCHAR(500) DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_otp (
                id INT AUTO_INCREMENT PRIMARY KEY,
                mobile VARCHAR(16) NOT NULL UNIQUE,
                otp_salt VARCHAR(32) NOT NULL,
                otp_hash VARCHAR(64) NOT NULL,
                expires_at DATETIME NOT NULL,
                attempts INT NOT NULL DEFAULT 0,
                last_sent_at DATETIME NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()
    finally:
        cursor.close()
        connection.close()


def admin_exists():
    connection = get_connection()
    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT id FROM admin_accounts LIMIT 1"
        )
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        connection.close()


def request_registration_otp(full_name, username, mobile, password):
    """
    Create a pending OTP request.
    Production SMS delivery must be connected before deployment.
    """
    full_name = full_name.strip()
    username = username.strip()
    mobile = mobile.strip()

    if not full_name:
        raise ValueError("Full name is required.")

    if len(username) < 3 or any(c.isspace() for c in username):
        raise ValueError(
            "Username must be at least 3 characters without spaces."
        )

    if not mobile.isdigit() or len(mobile) != 10:
        raise ValueError(
            "Enter a valid 10-digit Indian mobile number."
        )

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    if admin_exists():
        raise ValueError("An admin account already exists.")

    connection = get_connection()
    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id FROM admin_accounts
            WHERE username = %s OR mobile = %s
            LIMIT 1
        """, (username, "+91" + mobile))

        if cursor.fetchone():
            raise ValueError("Username or mobile number is already registered.")

        cursor.execute("""
            SELECT last_sent_at FROM admin_otp
            WHERE mobile = %s
        """, ("+91" + mobile,))
        previous = cursor.fetchone()

        if previous:
            last_sent = previous["last_sent_at"]
            if datetime.now() - last_sent < timedelta(seconds=60):
                raise ValueError(
                    "Please wait 60 seconds before requesting another OTP."
                )

        otp = f"{secrets.randbelow(1_000_000):06d}"
        otp_salt = secrets.token_hex(16)
        otp_digest = hash_otp(otp, otp_salt)
        expires = datetime.now() + timedelta(
            minutes=OTP_EXPIRY_MINUTES
        )

        # Do not store the password until the OTP is verified.
        # The pending registration details stay in the UI during this step.
        cursor.execute("""
            INSERT INTO admin_otp
                (mobile, otp_salt, otp_hash, expires_at, attempts, last_sent_at)
            VALUES (%s, %s, %s, %s, 0, %s)
            ON DUPLICATE KEY UPDATE
                otp_salt = VALUES(otp_salt),
                otp_hash = VALUES(otp_hash),
                expires_at = VALUES(expires_at),
                attempts = 0,
                last_sent_at = VALUES(last_sent_at)
        """, (
            "+91" + mobile, otp_salt, otp_digest,
            expires, datetime.now()
        ))
        connection.commit()

        # A real SMS provider must send the OTP in production.
        if DEV_OTP_MODE:
            return {
                "status": "development",
                "message": "Development OTP generated. Do not use in production.",
                "dev_otp": otp,
            }

        raise RuntimeError(
            "SMS provider is not configured. No SMS was sent. "
            "Configure an SMS provider before enabling real registration."
        )

    finally:
        cursor.close()
        connection.close()


def verify_registration_otp(
    full_name, username, mobile, password, otp
):
    full_name = full_name.strip()
    username = username.strip()
    mobile = mobile.strip()
    mobile_key = "+91" + mobile

    if not otp.isdigit() or len(otp) != 6:
        raise ValueError("Enter the 6-digit OTP.")

    connection = get_connection()
    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        # Prevent concurrent first-admin registrations.
        cursor.execute("""
            SELECT id FROM admin_accounts
            LIMIT 1 FOR UPDATE
        """)
        if cursor.fetchone():
            raise ValueError("An admin account already exists.")

        cursor.execute("""
            SELECT * FROM admin_otp
            WHERE mobile = %s
            FOR UPDATE
        """, (mobile_key,))
        record = cursor.fetchone()

        if not record:
            raise ValueError("Request an OTP first.")

        if record["expires_at"] < datetime.now():
            raise ValueError("OTP expired. Request a new OTP.")

        if record["attempts"] >= MAX_OTP_ATTEMPTS:
            raise ValueError("Too many attempts. Request a new OTP later.")

        supplied_hash = hash_otp(otp, record["otp_salt"])

        if not hmac.compare_digest(supplied_hash, record["otp_hash"]):
            cursor.execute("""
                UPDATE admin_otp
                SET attempts = attempts + 1
                WHERE mobile = %s
            """, (mobile_key,))
            connection.commit()
            raise ValueError("Incorrect OTP.")

        cursor.execute("""
            SELECT id FROM admin_accounts
            WHERE username = %s OR mobile = %s
            LIMIT 1
        """, (username, mobile_key))

        if cursor.fetchone():
            raise ValueError("Username or mobile number is already registered.")

        salt_hex, password_digest = hash_password(password)

        cursor.execute("""
            INSERT INTO admin_accounts
                (full_name, username, mobile, password_salt,
                 password_hash, is_verified)
            VALUES (%s, %s, %s, %s, %s, TRUE)
        """, (
            full_name, username, mobile_key,
            salt_hex, password_digest
        ))

        cursor.execute(
            "DELETE FROM admin_otp WHERE mobile = %s",
            (mobile_key,)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def authenticate_admin(username, password):
    connection = get_connection()
    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, full_name, username, mobile,
                   password_salt, password_hash, is_verified
            FROM admin_accounts
            WHERE username = %s
            LIMIT 1
        """, (username.strip(),))
        admin = cursor.fetchone()

        if not admin or not admin["is_verified"]:
            return None

        if not verify_password(
            password,
            admin["password_salt"],
            admin["password_hash"],
        ):
            return None

        return {
            "id": admin["id"],
            "full_name": admin["full_name"],
            "username": admin["username"],
            "mobile": admin["mobile"],
        }
    finally:
        cursor.close()
        connection.close()


# =========================================================
# LIBRARYPRO - ADMIN PROFILE SERVICE
# =========================================================

def get_admin_profile(admin_id):
    """Fetch admin profile details from MySQL."""
    connection = get_connection()

    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, full_name, username, mobile, profile_photo,
                   created_at
            FROM admin_accounts
            WHERE id = %s AND is_verified = TRUE
            LIMIT 1
        """, (admin_id,))

        profile = cursor.fetchone()

        if not profile:
            raise ValueError("Admin profile was not found.")

        return profile

    finally:
        cursor.close()
        connection.close()


def update_admin_profile(
    admin_id,
    full_name,
    username,
    profile_photo=None
):
    """Update admin name, username and optionally photo path."""
    full_name = full_name.strip()
    username = username.strip()

    if not full_name:
        raise ValueError("Full name is required.")

    if len(username) < 3 or any(c.isspace() for c in username):
        raise ValueError(
            "Username must be at least 3 characters without spaces."
        )

    if username[0].isdigit():
        raise ValueError("Username cannot start with a number.")

    connection = get_connection()

    if not connection:
        raise RuntimeError("MySQL connection failed.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id
            FROM admin_accounts
            WHERE username = %s AND id != %s
            LIMIT 1
        """, (username, admin_id))

        if cursor.fetchone():
            raise ValueError("This username is already in use.")

        cursor.execute("""
            UPDATE admin_accounts
            SET full_name = %s,
                username = %s,
                profile_photo = COALESCE(%s, profile_photo)
            WHERE id = %s AND is_verified = TRUE
        """, (full_name, username, profile_photo, admin_id))

        if cursor.rowcount == 0:
            cursor.execute("""
                SELECT id FROM admin_accounts
                WHERE id = %s AND is_verified = TRUE
            """, (admin_id,))

            if not cursor.fetchone():
                raise ValueError("Admin profile was not found.")

        connection.commit()
        return get_admin_profile(admin_id)

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
