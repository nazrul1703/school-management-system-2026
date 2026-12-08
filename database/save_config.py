
from pathlib import Path
from getpass import getpass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

print("=" * 50)
print("SCHOOL MANAGEMENT SYSTEM")
print("DATABASE CONFIGURATION")
print("=" * 50)

password = getpass("Enter PostgreSQL password: ")

if not password:
    print("ERROR: Password cannot be empty.")
    raise SystemExit(1)

config = f"""DB_HOST=localhost
DB_PORT=5432
DB_NAME=school_management_db
DB_USER=postgres
DB_PASSWORD={password}
"""

ENV_FILE.write_text(config, encoding="utf-8")

print("\n[OK] Database configuration saved.")
print("[OK] Password stored in local .env file.")
print("[OK] Configuration completed.")
