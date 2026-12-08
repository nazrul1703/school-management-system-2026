
from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, Signal

from app.core.database import SessionLocal
from app.models.entities import UserAccount
from app.services.auth_service import verify_password


class LoginPage(QWidget):

    login_success = Signal(int)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        self.setStyleSheet("""
            QWidget {
                background: #F1F5F9;
                font-family: Arial;
                color: #1E293B;
            }

            QFrame#login_card {
                background: white;
                border-radius: 18px;
                border: 1px solid #E2E8F0;
            }

            QLabel#heading {
                font-size: 28px;
                font-weight: bold;
                color: #172554;
            }

            QLabel#subheading {
                color: #64748B;
                font-size: 13px;
            }

            QLineEdit {
                background: #F8FAFC;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                padding: 13px;
                font-size: 14px;
                color: #1E293B;
            }

            QLineEdit:focus {
                border: 2px solid #2563EB;
            }

            QPushButton#login_button {
                background: #1D4ED8;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 14px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton#login_button:hover {
                background: #1E40AF;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("login_card")
        card.setMaximumWidth(430)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(35, 35, 35, 35)
        layout.setSpacing(17)

        title = QLabel("SCHOOL MANAGEMENT")
        title.setObjectName("heading")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Welcome Back! Please Login")
        subtitle.setObjectName("subheading")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Enter Username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.show_password = QPushButton("Show")
        self.show_password.setFixedWidth(65)
        self.show_password.clicked.connect(self.toggle_password)

        password_layout = QHBoxLayout()
        password_layout.addWidget(self.password)
        password_layout.addWidget(self.show_password)

        login_button = QPushButton("LOGIN")
        login_button.setObjectName("login_button")
        login_button.clicked.connect(self.login)

        self.username.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(self.login)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(15)
        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.username)
        layout.addWidget(QLabel("Password"))
        layout.addLayout(password_layout)
        layout.addSpacing(10)
        layout.addWidget(login_button)

        footer = QLabel("Secure School Administration Portal")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #94A3B8; font-size: 11px;")

        layout.addSpacing(10)
        layout.addWidget(footer)

        main_layout.addWidget(card)

    def toggle_password(self):

        if self.password.echoMode() == QLineEdit.EchoMode.Password:
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_password.setText("Hide")
        else:
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_password.setText("Show")

    def login(self):

        username = self.username.text().strip()
        password = self.password.text()

        if not username or not password:
            QMessageBox.warning(
                self, "Login Error",
                "Please enter username and password."
            )
            return

        db = SessionLocal()

        try:
            user = db.query(UserAccount).filter(
                UserAccount.username == username,
                UserAccount.is_active.is_(True)
            ).first()

            if user and verify_password(
                password, user.password_hash
            ):
                self.login_success.emit(user.id)
            else:
                QMessageBox.warning(
                    self, "Login Failed",
                    "Invalid username or password."
                )

        except Exception as error:
            QMessageBox.critical(
                self, "Database Error", str(error)
            )

        finally:
            db.close()
