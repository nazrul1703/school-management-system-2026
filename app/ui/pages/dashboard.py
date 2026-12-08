
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QFrame,
    QVBoxLayout, QHBoxLayout, QGridLayout
)
from PySide6.QtCore import Signal


class DashboardPage(QWidget):

    student_management_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                font-family: Arial;
                color: #1E293B;
            }

            QLabel#title {
                font-size: 25px;
                font-weight: bold;
                color: #172554;
            }

            QLabel#subtitle {
                font-size: 13px;
                color: #64748B;
            }

            QFrame#card {
                background: white;
                border-radius: 12px;
                border: 1px solid #E2E8F0;
            }

            QLabel#card_title {
                color: #64748B;
                font-size: 14px;
            }

            QLabel#card_value {
                color: #172554;
                font-size: 27px;
                font-weight: bold;
            }

            QPushButton {
                background: #1D4ED8;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 7px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #1E40AF;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(20)

        title = QLabel("School Dashboard")
        title.setObjectName("title")

        subtitle = QLabel(
            "Welcome to School Management System"
        )
        subtitle.setObjectName("subtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        grid = QGridLayout()
        grid.setSpacing(18)

        cards = [
            ("Total Students", "0"),
            ("Total Teachers", "0"),
            ("Total Classes", "5"),
            ("Total Subjects", "9")
        ]

        for index, (name, value) in enumerate(cards):

            card = QFrame()
            card.setObjectName("card")

            layout = QVBoxLayout(card)
            layout.setContentsMargins(20, 20, 20, 20)

            name_label = QLabel(name)
            name_label.setObjectName("card_title")

            value_label = QLabel(value)
            value_label.setObjectName("card_value")

            layout.addWidget(name_label)
            layout.addWidget(value_label)

            grid.addWidget(card, index // 2, index % 2)

        main_layout.addLayout(grid)

        action_title = QLabel("Quick Actions")
        action_title.setObjectName("title")

        main_layout.addWidget(action_title)

        actions = QHBoxLayout()

        student_button = QPushButton("Manage Students")
        student_button.clicked.connect(
            self.student_management_requested.emit
        )

        actions.addWidget(student_button)

        main_layout.addLayout(actions)
        main_layout.addStretch()
