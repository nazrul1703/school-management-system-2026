
import hashlib
import secrets
import hmac


def hash_password(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    )

    return f"pbkdf2_sha256${salt}${hashed.hex()}"


def verify_password(password, stored_hash):

    try:
        algorithm, salt, saved_hash = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            310000
        )

        return hmac.compare_digest(
            new_hash.hex(),
            saved_hash
        )

    except (ValueError, AttributeError):
        return False
