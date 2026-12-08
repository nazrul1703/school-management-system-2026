from sqlalchemy import or_
from app.core.database import SessionLocal
from app.models.entities import Student


class StudentRepository:

    @staticmethod
    def get_all_students():
        db = SessionLocal()
        try:
            return db.query(Student).order_by(
                Student.id.desc()
            ).all()
        finally:
            db.close()

    @staticmethod
    def get_student_by_id(student_id):
        db = SessionLocal()
        try:
            return db.query(Student).filter(
                Student.id == student_id
            ).first()
        finally:
            db.close()

    @staticmethod
    def add_student(student_data):
        db = SessionLocal()
        try:
            student = Student(**student_data)

            db.add(student)
            db.commit()
            db.refresh(student)

            return student.id

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    @staticmethod
    def update_student(student_id, student_data):
        db = SessionLocal()
        try:
            student = db.query(Student).filter(
                Student.id == student_id
            ).first()

            if not student:
                return False

            for key, value in student_data.items():
                if hasattr(student, key) and key != "id":
                    setattr(student, key, value)

            db.commit()
            return True

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    @staticmethod
    def delete_student(student_id):
        db = SessionLocal()
        try:
            student = db.query(Student).filter(
                Student.id == student_id
            ).first()

            if not student:
                return False

            db.delete(student)
            db.commit()

            return True

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    @staticmethod
    def search_students(keyword):
        db = SessionLocal()
        try:
            return db.query(Student).filter(
                or_(
                    Student.student_name.ilike(f"%{keyword}%"),
                    Student.roll_number.ilike(f"%{keyword}%")
                )
            ).all()
        finally:
            db.close()