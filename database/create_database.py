
import getpass
import psycopg
from psycopg import sql

# ==========================================
# SCHOOL MANAGEMENT SYSTEM
# PostgreSQL Database Setup
# ==========================================

DB_HOST = "localhost"
DB_PORT = 5432
DB_USER = "postgres"
DB_NAME = "school_management_db"


def create_database():

    print("=" * 55)
    print("SCHOOL MANAGEMENT SYSTEM")
    print("POSTGRESQL DATABASE SETUP")
    print("=" * 55)

    password = getpass.getpass(
        "Enter your PostgreSQL password: "
    )

    try:
        print("\nConnecting to PostgreSQL...")

        connection = psycopg.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname="postgres",
            user=DB_USER,
            password=password,
            connect_timeout=10,
            autocommit=True
        )

        print("[OK] PostgreSQL connection successful!")

        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (DB_NAME,)
            )

            exists = cursor.fetchone()

            if exists:
                print(
                    f"[INFO] Database '{DB_NAME}' already exists."
                )
                print("[INFO] Existing database was not modified.")

            else:
                cursor.execute(
                    sql.SQL("CREATE DATABASE {}").format(
                        sql.Identifier(DB_NAME)
                    )
                )

                print("[OK] New database created successfully!")

        connection.close()

        print("\nDatabase Name:", DB_NAME)
        print("Database Host:", DB_HOST)
        print("Database Port:", DB_PORT)
        print("Database User:", DB_USER)

        print("\nDATABASE SETUP COMPLETED!")

    except psycopg.OperationalError as error:
        print("\n[ERROR] PostgreSQL connection failed.")
        print("Please check your PostgreSQL service and password.")
        print("Details:", error)

    except psycopg.Error as error:
        print("\n[ERROR] Database operation failed.")
        print("Details:", error)


if __name__ == "__main__":
    create_database()
