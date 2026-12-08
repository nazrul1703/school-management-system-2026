
from app.core.database import test_database_connection


if __name__ == "__main__":

    print("\nStarting database connection test...\n")

    success = test_database_connection()

    if success:
        print("\nSUCCESS: DATABASE IS READY!")
    else:
        print("\nFAILED: PLEASE CHECK DATABASE SETTINGS.")
