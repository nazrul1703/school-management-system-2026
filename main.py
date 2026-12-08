
import sys

from PySide6.QtWidgets import (
    QApplication, QMainWindow,
    QStackedWidget, QToolBar
)
from PySide6.QtGui import QAction

from app.ui.pages.login import LoginPage
from app.ui.pages.dashboard import DashboardPage
from app.ui.pages.student_page import StudentPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("SCHOOL MANAGEMENT SYSTEM")
        self.resize(1200, 750)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Pages
        self.login_page = LoginPage()
        self.dashboard_page = DashboardPage()
        self.student_page = StudentPage()

        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.student_page)

        # Login connection
        self.login_page.login_success.connect(
            self.open_dashboard
        )

        # Dashboard navigation
        self.dashboard_page.student_management_requested.connect(
            self.open_students
        )

        # Toolbar
        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(self.toolbar)

        self.dashboard_action = QAction("Dashboard", self)
        self.dashboard_action.triggered.connect(
            lambda: self.stack.setCurrentWidget(
                self.dashboard_page
            )
        )

        self.students_action = QAction("Students", self)
        self.students_action.triggered.connect(
            self.open_students
        )

        self.logout_action = QAction("Logout", self)
        self.logout_action.triggered.connect(
            self.logout
        )

        self.toolbar.addAction(self.dashboard_action)
        self.toolbar.addAction(self.students_action)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.logout_action)

        self.toolbar.hide()

        self.stack.setCurrentWidget(self.login_page)

    def open_dashboard(self, user_id):

        self.current_user_id = user_id

        self.stack.setCurrentWidget(
            self.dashboard_page
        )

        self.toolbar.show()

    def open_students(self):

        self.student_page.load_students()

        self.stack.setCurrentWidget(
            self.student_page
        )

    def logout(self):

        self.stack.setCurrentWidget(
            self.login_page
        )

        self.login_page.password.clear()
        self.toolbar.hide()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
