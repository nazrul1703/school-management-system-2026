
from app.core.database import Base, engine
from app.models import entities

from sqlalchemy import inspect


# ==========================================
# SCHOOL MANAGEMENT SYSTEM
# DATABASE TABLE CREATION
# ==========================================


def create_all_tables():

    print("=" * 55)
    print("SCHOOL MANAGEMENT SYSTEM")
    print("DATABASE TABLE INITIALIZATION")
    print("=" * 55)

    try:

        print("\nConnecting to PostgreSQL...")

        # Create tables without deleting existing records
        Base.metadata.create_all(bind=engine)

        print("\n[OK] Database tables created successfully!")

        # Verify database tables
        inspector = inspect(engine)

        tables = inspector.get_table_names()

        print("\nDATABASE TABLES:")
        print("-" * 55)

        for number, table in enumerate(tables, start=1):
            print(f"{number}. {table}")

        print("-" * 55)

        print(f"\nTotal Tables Created/Verified: {len(tables)}")

        print("\nDATABASE INITIALIZATION SUCCESSFUL!")

        return True

    except Exception as error:

        print("\n[ERROR] Database initialization failed.")
        print("Details:", error)

        return False


if __name__ == "__main__":

    success = create_all_tables()

    if success:
        print("\nSCHOOL DATABASE IS READY!")
    else:
        print("\nPLEASE FIX THE DATABASE ERROR.")
