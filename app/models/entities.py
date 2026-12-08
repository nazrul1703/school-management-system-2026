
from sqlalchemy import (
    Column, Integer, String, Boolean, Date, DateTime,
    ForeignKey, UniqueConstraint, CheckConstraint,
    Text, Numeric, func
)

from app.core.database import Base


# ==========================================
# SCHOOL MANAGEMENT SYSTEM
# DATABASE MODELS
# ==========================================


# 1. SCHOOL PROFILE
class SchoolProfile(Base):

    __tablename__ = "school_profiles"

    id = Column(Integer, primary_key=True)

    school_name = Column(String(200), nullable=False)
    school_address = Column(Text)
    school_code = Column(String(50))
    emis_code = Column(String(50))

    head_teacher = Column(String(150))
    assistant_teacher = Column(String(150))

    contact_number = Column(String(30))
    email = Column(String(150))

    logo_path = Column(String(500))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# 2. ACADEMIC YEARS
class AcademicYear(Base):

    __tablename__ = "academic_years"

    id = Column(Integer, primary_key=True)

    year_name = Column(String(20), nullable=False, unique=True)

    start_date = Column(Date)
    end_date = Column(Date)

    is_active = Column(Boolean, default=False, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


# 3. CLASSES
class SchoolClass(Base):

    __tablename__ = "classes"

    id = Column(Integer, primary_key=True)

    class_name = Column(String(50), nullable=False)
    class_level = Column(Integer, nullable=False, unique=True)

    is_active = Column(Boolean, default=True, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "class_level >= 1",
            name="check_class_level"
        ),
    )


# 4. STUDENTS
class Student(Base):

    __tablename__ = "students"

    id = Column(Integer, primary_key=True)

    admission_number = Column(String(50), unique=True)

    student_name = Column(String(200), nullable=False)
    roll_number = Column(String(30), nullable=False)

    class_id = Column(
        Integer,
        ForeignKey("classes.id", ondelete="RESTRICT"),
        nullable=True
    )

    academic_year_id = Column(
        Integer,
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=True
    )

    gender = Column(String(20))
    date_of_birth = Column(Date)
    admission_date = Column(Date)

    photograph_path = Column(String(500))

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint(
            "roll_number",
            "class_id",
            "academic_year_id",
            name="unique_student_roll_per_class_year"
        ),
    )


# 5. SUBJECTS
class Subject(Base):

    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True)

    subject_code = Column(String(50), unique=True, nullable=False)
    subject_name = Column(String(150), nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)


# 6. CLASS SUBJECT CONFIGURATION
class ClassSubject(Base):

    __tablename__ = "class_subjects"

    id = Column(Integer, primary_key=True)

    academic_year_id = Column(
        Integer,
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=False
    )

    class_id = Column(
        Integer,
        ForeignKey("classes.id", ondelete="RESTRICT"),
        nullable=False
    )

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id", ondelete="RESTRICT"),
        nullable=False
    )

    continuous_enabled = Column(Boolean, default=True, nullable=False)
    summative_enabled = Column(Boolean, default=False, nullable=False)

    continuous_max = Column(Numeric(6, 2), default=0, nullable=False)
    summative_max = Column(Numeric(6, 2), default=0, nullable=False)
    full_marks = Column(Numeric(6, 2), nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "academic_year_id",
            "class_id",
            "subject_id",
            name="unique_class_subject_year"
        ),
        CheckConstraint(
            "continuous_max >= 0 AND summative_max >= 0 AND full_marks > 0",
            name="check_subject_marks"
        ),
    )


# 7. EXAMINATIONS
class Examination(Base):

    __tablename__ = "examinations"

    id = Column(Integer, primary_key=True)

    academic_year_id = Column(
        Integer,
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=False
    )

    class_id = Column(
        Integer,
        ForeignKey("classes.id", ondelete="RESTRICT"),
        nullable=False
    )

    term_number = Column(Integer, nullable=False)

    examination_name = Column(String(100), nullable=False)
    examination_date = Column(Date)

    result_status = Column(
        String(20),
        default="draft",
        nullable=False
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "academic_year_id",
            "class_id",
            "term_number",
            name="unique_term_per_class_year"
        ),
        CheckConstraint(
            "term_number BETWEEN 1 AND 3",
            name="check_term_number"
        ),
        CheckConstraint(
            "result_status IN ('draft', 'published')",
            name="check_result_status"
        ),
    )


# 8. MARK ENTRIES
class MarkEntry(Base):

    __tablename__ = "mark_entries"

    id = Column(Integer, primary_key=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False
    )

    examination_id = Column(
        Integer,
        ForeignKey("examinations.id", ondelete="RESTRICT"),
        nullable=False
    )

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id", ondelete="RESTRICT"),
        nullable=False
    )

    entry_method = Column(String(30), nullable=False)

    continuous_marks = Column(Numeric(6, 2))
    summative_marks = Column(Numeric(6, 2))
    direct_total = Column(Numeric(6, 2))

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "examination_id",
            "subject_id",
            name="unique_student_exam_subject"
        ),
        CheckConstraint(
            "entry_method IN ('subject_wise', 'direct_total')",
            name="check_mark_entry_method"
        ),
        CheckConstraint(
            "(continuous_marks IS NULL OR continuous_marks >= 0) "
            "AND (summative_marks IS NULL OR summative_marks >= 0) "
            "AND (direct_total IS NULL OR direct_total >= 0)",
            name="check_nonnegative_marks"
        ),
    )


# 9. TERM RESULTS
class TermResult(Base):

    __tablename__ = "term_results"

    id = Column(Integer, primary_key=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False
    )

    examination_id = Column(
        Integer,
        ForeignKey("examinations.id", ondelete="RESTRICT"),
        nullable=False
    )

    total_marks = Column(Numeric(8, 2), default=0, nullable=False)
    full_marks = Column(Numeric(8, 2), nullable=False)

    percentage = Column(Numeric(6, 2))
    classification = Column(String(100))

    merit_position = Column(Integer)

    completion_status = Column(
        String(30),
        default="incomplete",
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "examination_id",
            name="unique_student_term_result"
        ),
    )


# 10. ANNUAL RESULTS
class AnnualResult(Base):

    __tablename__ = "annual_results"

    id = Column(Integer, primary_key=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id", ondelete="RESTRICT"),
        nullable=False
    )

    academic_year_id = Column(
        Integer,
        ForeignKey("academic_years.id", ondelete="RESTRICT"),
        nullable=False
    )

    total_marks = Column(Numeric(9, 2), default=0, nullable=False)
    full_marks = Column(Numeric(9, 2), nullable=False)

    average_marks = Column(Numeric(8, 2))
    percentage = Column(Numeric(6, 2))

    classification = Column(String(100))
    merit_position = Column(Integer)

    completion_status = Column(
        String(30),
        default="incomplete",
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "academic_year_id",
            name="unique_student_annual_result"
        ),
    )


# 11. USER ACCOUNTS
class UserAccount(Base):

    __tablename__ = "user_accounts"

    id = Column(Integer, primary_key=True)

    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(150), unique=True)

    password_hash = Column(String(255), nullable=False)

    role = Column(String(30), default="admin", nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'teacher', 'staff')",
            name="check_user_role"
        ),
    )


# 12. ACTIVITY LOGS
class ActivityLog(Base):

    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("user_accounts.id", ondelete="RESTRICT")
    )

    action = Column(String(150), nullable=False)
    entity_type = Column(String(100))
    entity_id = Column(Integer)

    details = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )