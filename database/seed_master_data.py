
from app.core.database import SessionLocal
from app.models.entities import SchoolClass, Subject


# ==========================================
# SCHOOL MANAGEMENT SYSTEM
# INITIAL MASTER DATA
# ==========================================

CLASSES = [
    (1, "Class One"),
    (2, "Class Two"),
    (3, "Class Three"),
    (4, "Class Four"),
    (5, "Class Five"),
]

SUBJECTS = [
    ("BAN", "Bangla"),
    ("ENG", "English"),
    ("MAT", "Primary Mathematics"),
    ("ENV", "Environmental Studies & Social Science"),
    ("REL", "Religion & Moral Education"),
    ("ART", "Arts"),
    ("PMH", "Physical & Mental Health Education"),
    ("SCI", "Primary Science"),
    ("BGS", "Bangladesh & Global Studies"),
]


def seed_master_data():

    session = SessionLocal()

    try:

        print("=" * 55)
        print("SCHOOL MANAGEMENT SYSTEM")
        print("INITIAL MASTER DATA SETUP")
        print("=" * 55)

        # Create Classes

        for level, name in CLASSES:

            existing = session.query(SchoolClass).filter_by(
                class_level=level
            ).first()

            if not existing:

                session.add(
                    SchoolClass(
                        class_name=name,
                        class_level=level,
                        is_active=True
                    )
                )

                print(f"[OK] Created: {name}")

            else:

                print(f"[EXISTS] {name}")

        # Create Subjects

        for code, name in SUBJECTS:

            existing = session.query(Subject).filter_by(
                subject_code=code
            ).first()

            if not existing:

                session.add(
                    Subject(
                        subject_code=code,
                        subject_name=name,
                        is_active=True
                    )
                )

                print(f"[OK] Created Subject: {name}")

            else:

                print(f"[EXISTS] Subject: {name}")

        session.commit()

        print("\n" + "=" * 55)
        print("MASTER DATA SETUP SUCCESSFUL!")
        print("Classes: 5")
        print("Subjects: 9")
        print("=" * 55)

    except Exception as error:

        session.rollback()

        print("\n[ERROR] Master data setup failed.")
        print("Details:", error)

    finally:

        session.close()


if __name__ == "__main__":

    seed_master_data()
