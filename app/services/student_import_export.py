
import csv
from pathlib import Path

from openpyxl import Workbook, load_workbook

from app.core.database import SessionLocal
from app.models.entities import Student, SchoolClass, AcademicYear


class StudentImportExport:

    HEADERS = [
        "Student Name",
        "Roll Number",
        "Class",
        "Academic Year",
        "Admission Number",
        "Gender"
    ]

    @staticmethod
    def normalize(value):
        return str(value or "").strip().lower().replace("_", " ")

    @staticmethod
    def read_file(file_path):

        path = Path(file_path)
        extension = path.suffix.lower()

        if extension == ".csv":
            with open(
                path, "r", encoding="utf-8-sig", newline=""
            ) as file:
                rows = list(csv.reader(file))

        elif extension == ".xlsx":
            workbook = load_workbook(
                path, read_only=True, data_only=True
            )
            sheet = workbook.active
            rows = list(sheet.iter_rows(values_only=True))
            workbook.close()

        else:
            raise ValueError("Only CSV and XLSX files are supported.")

        if not rows:
            raise ValueError("The selected file is empty.")

        headers = [
            StudentImportExport.normalize(value)
            for value in rows[0]
        ]

        return headers, rows[1:]

    @staticmethod
    def import_students(
        file_path,
        selected_class_id=None,
        selected_academic_year_id=None
    ):

        db = SessionLocal()

        imported = 0
        skipped = 0
        errors = []

        try:
            headers, rows = StudentImportExport.read_file(file_path)

            required = ["student name", "roll number"]

            for field in required:
                if field not in headers:
                    raise ValueError(
                        f"Missing required column: {field}"
                    )

            def get_value(row, column):
                if column not in headers:
                    return None

                index = headers.index(column)

                if index >= len(row):
                    return None

                return str(row[index] or "").strip()

            for row_number, row in enumerate(rows, start=2):

                try:
                    name = get_value(row, "student name")
                    roll = get_value(row, "roll number")

                    if not name or not roll:
                        raise ValueError(
                            "Student name and roll number are required."
                        )

                    # Resolve class
                    class_id = selected_class_id

                    if class_id is None:
                        class_name = get_value(row, "class")

                        if not class_name:
                            raise ValueError("Class is missing.")

                        school_class = db.query(SchoolClass).filter(
                            SchoolClass.class_name.ilike(class_name)
                        ).first()

                        if not school_class:
                            raise ValueError(
                                f"Class not found: {class_name}"
                            )

                        class_id = school_class.id

                    else:
                        school_class = db.query(SchoolClass).filter(
                            SchoolClass.id == class_id
                        ).first()

                        if not school_class:
                            raise ValueError("Selected class not found.")

                    # Resolve academic year
                    year_id = selected_academic_year_id

                    if year_id is None:
                        year_name = get_value(row, "academic year")

                        if not year_name:
                            raise ValueError(
                                "Academic year is missing."
                            )

                        academic_year = db.query(AcademicYear).filter(
                            AcademicYear.year_name == year_name
                        ).first()

                        if not academic_year:
                            raise ValueError(
                                f"Academic year not found: {year_name}"
                            )

                        year_id = academic_year.id

                    else:
                        academic_year = db.query(AcademicYear).filter(
                            AcademicYear.id == year_id
                        ).first()

                        if not academic_year:
                            raise ValueError(
                                "Selected academic year not found."
                            )

                    # Check duplicate roll
                    duplicate = db.query(Student).filter(
                        Student.roll_number == roll,
                        Student.class_id == class_id,
                        Student.academic_year_id == year_id
                    ).first()

                    if duplicate:
                        raise ValueError(
                            f"Duplicate roll number: {roll}"
                        )

                    admission = get_value(
                        row, "admission number"
                    ) or None

                    if admission:
                        existing_admission = db.query(Student).filter(
                            Student.admission_number == admission
                        ).first()

                        if existing_admission:
                            raise ValueError(
                                f"Admission number already exists: {admission}"
                            )

                    gender = get_value(row, "gender") or None

                    student = Student(
                        student_name=name,
                        roll_number=roll,
                        class_id=class_id,
                        academic_year_id=year_id,
                        admission_number=admission,
                        gender=gender
                    )

                    db.add(student)
                    db.commit()

                    imported += 1

                except Exception as error:
                    db.rollback()
                    skipped += 1

                    errors.append(
                        f"Row {row_number}: {error}"
                    )

            return {
                "imported": imported,
                "skipped": skipped,
                "errors": errors
            }

        finally:
            db.close()

    @staticmethod
    def export_students(
        file_path,
        class_id=None,
        academic_year_id=None
    ):

        db = SessionLocal()

        try:
            query = db.query(Student)

            if class_id is not None:
                query = query.filter(
                    Student.class_id == class_id
                )

            if academic_year_id is not None:
                query = query.filter(
                    Student.academic_year_id == academic_year_id
                )

            students = query.order_by(
                Student.roll_number
            ).all()

            path = Path(file_path)
            extension = path.suffix.lower()

            data = []

            for student in students:

                school_class = db.query(SchoolClass).filter(
                    SchoolClass.id == student.class_id
                ).first()

                academic_year = db.query(AcademicYear).filter(
                    AcademicYear.id == student.academic_year_id
                ).first()

                data.append([
                    student.student_name,
                    student.roll_number,
                    school_class.class_name if school_class else "",
                    academic_year.year_name if academic_year else "",
                    student.admission_number or "",
                    student.gender or ""
                ])

            if extension == ".csv":

                with open(
                    path, "w", encoding="utf-8-sig", newline=""
                ) as file:

                    writer = csv.writer(file)
                    writer.writerow(StudentImportExport.HEADERS)
                    writer.writerows(data)

            elif extension == ".xlsx":

                workbook = Workbook()
                sheet = workbook.active
                sheet.title = "Students"

                sheet.append(StudentImportExport.HEADERS)

                for student_data in data:
                    sheet.append(student_data)

                workbook.save(path)

            else:
                raise ValueError(
                    "Export format must be CSV or XLSX."
                )

            return len(data)

        finally:
            db.close()

    @staticmethod
    def create_import_template(file_path):

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Student Import"

        sheet.append(StudentImportExport.HEADERS)

        workbook.save(file_path)

        return True
