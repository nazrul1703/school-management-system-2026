
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QMessageBox, QHeaderView,
    QAbstractItemView
)
from PySide6.QtCore import Qt

from app.core.database import SessionLocal
from app.models.entities import Student, SchoolClass, AcademicYear
from app.repositories.student_repository import StudentRepository


class StudentPage(QWidget):

    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_students()

    def setup_ui(self):

        self.setStyleSheet("""
            QWidget {
                background: #F4F7FB;
                color: #1E293B;
                font-family: Arial;
            }
            QLabel#title {
                font-size: 25px;
                font-weight: bold;
                color: #172554;
            }
            QLineEdit, QComboBox {
                background: white;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px;
            }
            QPushButton {
                background: #1D4ED8;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #1E40AF;
            }
            QTableWidget {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                gridline-color: #E2E8F0;
            }
        """)

        main = QVBoxLayout(self)
        main.setContentsMargins(25, 25, 25, 25)
        main.setSpacing(15)

        title = QLabel("Student Management")
        title.setObjectName("title")

        subtitle = QLabel("Manage all school students")

        main.addWidget(title)
        main.addWidget(subtitle)

        top = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Search by student name or roll..."
        )
        self.search.textChanged.connect(self.search_students)

        add_button = QPushButton("+ Add Student")
        add_button.clicked.connect(self.add_student)

        edit_button = QPushButton("Edit Student")
        edit_button.clicked.connect(self.edit_student)

        delete_button = QPushButton("Delete Student")
        delete_button.clicked.connect(self.delete_student)

        top.addWidget(self.search, 2)
        top.addWidget(add_button)
        top.addWidget(edit_button)
        top.addWidget(delete_button)

        main.addLayout(top)

        self.table = QTableWidget()

        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "ID", "Student Name", "Roll",
            "Class", "Academic Year",
            "Admission Number", "Gender"
        ])

        self.table.setColumnHidden(0, True)

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        main.addWidget(self.table)

        self.total_label = QLabel("Total Students: 0")
        main.addWidget(self.total_label)

    def get_master_data(self):

        db = SessionLocal()

        try:
            classes = db.query(SchoolClass).filter(
                SchoolClass.is_active.is_(True)
            ).order_by(SchoolClass.class_level).all()

            years = db.query(AcademicYear).order_by(
                AcademicYear.year_name.desc()
            ).all()

            return (
                [(c.class_name, c.id) for c in classes],
                [(y.year_name, y.id) for y in years]
            )


        finally:
            db.close()

    def load_students(self, students=None):

        if students is None:
            students = StudentRepository.get_all_students()

        classes, years = self.get_master_data()

        class_map = {item_id: name for name, item_id in classes}
        year_map = {item_id: name for name, item_id in years}

        self.table.setRowCount(0)

        for student in students:

            row = self.table.rowCount()
            self.table.insertRow(row)

            values = [
                student.id,
                student.student_name,
                student.roll_number,
                class_map.get(student.class_id, ""),
                year_map.get(student.academic_year_id, ""),
                student.admission_number or "",
                student.gender or ""
            ]

            for col, value in enumerate(values):
                self.table.setItem(
                    row, col, QTableWidgetItem(str(value))
                )

        self.total_label.setText(
            f"Total Students: {len(students)}"
        )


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


    def open_student_dialog(self, student=None):

        dialog = QDialog(self)
        dialog.setWindowTitle(
            "Edit Student" if student else "Add Student"
        )
        dialog.setMinimumWidth(400)

        form = QFormLayout(dialog)

        name = QLineEdit()
        roll = QLineEdit()
        admission = QLineEdit()

        gender = QComboBox()
        gender.addItems(["Not specified", "Male", "Female", "Other"])

        class_box = QComboBox()
        year_box = QComboBox()

        classes, years = self.get_master_data()

        for label, item_id in classes:
            class_box.addItem(label, item_id)

        for label, item_id in years:
            year_box.addItem(label, item_id)

        if student:

            name.setText(student.student_name)
            roll.setText(student.roll_number)
            admission.setText(student.admission_number or "")

            gender.setCurrentText(
                student.gender or "Not specified"
            )

            class_index = class_box.findData(student.class_id)
            year_index = year_box.findData(student.academic_year_id)

            if class_index >= 0:
                class_box.setCurrentIndex(class_index)

            if year_index >= 0:
                year_box.setCurrentIndex(year_index)

        form.addRow("Student Name *", name)
        form.addRow("Roll Number *", roll)
        form.addRow("Class *", class_box)
        form.addRow("Academic Year *", year_box)
        form.addRow("Admission Number", admission)
        form.addRow("Gender", gender)

        save_button = QPushButton("Save Student")
        cancel_button = QPushButton("Cancel")

        buttons = QHBoxLayout()
        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)

        form.addRow(buttons)

        def save():

            if not name.text().strip() or not roll.text().strip():
                QMessageBox.warning(
                    dialog, "Required",
                    "Student name and roll are required."
                )
                return

            if class_box.currentData() is None or year_box.currentData() is None:
                QMessageBox.warning(
                    dialog, "Required",
                    "Please select class and academic year."
                )
                return

            data = {
                "student_name": name.text().strip(),
                "roll_number": roll.text().strip(),
                "class_id": class_box.currentData(),
                "academic_year_id": year_box.currentData(),
                "admission_number": admission.text().strip() or None,
                "gender": (
                    None if gender.currentText() == "Not specified"
                    else gender.currentText()
                )
            }

            try:
                if student:
                    StudentRepository.update_student(
                        student.id, data
                    )
                else:
                    StudentRepository.add_student(data)

                dialog.accept()

            except Exception as error:
                QMessageBox.critical(
                    dialog, "Database Error", str(error)
                )

        save_button.clicked.connect(save)
        cancel_button.clicked.connect(dialog.reject)

        if dialog.exec():
            self.load_students()

    def get_selected_student_id(self):

        row = self.table.currentRow()

        if row < 0:
            return None

        return int(self.table.item(row, 0).text())

    def add_student(self):
        self.open_student_dialog()

    def edit_student(self):

        student_id = self.get_selected_student_id()

        if student_id is None:
            QMessageBox.warning(
                self, "Select Student",
                "Please select a student first."
            )
            return

        student = StudentRepository.get_student_by_id(
            student_id
        )

        if student:
            self.open_student_dialog(student)

    def delete_student(self):

        student_id = self.get_selected_student_id()

        if student_id is None:
            QMessageBox.warning(
                self, "Select Student",
                "Please select a student first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to permanently delete this student?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:

            try:
                StudentRepository.delete_student(student_id)
                self.load_students()

            except Exception as error:
                QMessageBox.critical(
                    self, "Delete Error",
                    "Student could not be deleted.\n" + str(error)
                )
