
import sys

from PySide6.QtWidgets import QApplication, QMainWindow
from app.ui.pages.dashboard import DashboardPage


app = QApplication(sys.argv)

window = QMainWindow()
window.setWindowTitle("SCHOOL MANAGEMENT SYSTEM")
window.resize(1200, 750)

dashboard = DashboardPage()
window.setCentralWidget(dashboard)

window.show()

sys.exit(app.exec())
