
from getpass import getpass

from app.core.database import SessionLocal
from app.models.entities import UserAccount
from app.services.auth_service import hash_password


db = SessionLocal()

try:
    username = input("Admin Username: ").strip()
    email = input("Admin Email: ").strip()
    password = getpass("Admin Password: ")

    if not username or not email or len(password) < 12:
        raise ValueError(
            "Username, email and a 12-character password are required."
        )

    existing = db.query(UserAccount).filter(
        (UserAccount.username == username) |
        (UserAccount.email == email)
    ).first()

    if existing:
        print("Username or email already exists.")

    else:
        admin = UserAccount(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("ADMIN ACCOUNT CREATED SUCCESSFULLY!")

except Exception as error:
    db.rollback()
    print("ERROR:", error)

finally:
    db.close()
