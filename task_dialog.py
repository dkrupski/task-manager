from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from constants import PRIORITIES
from task import Task


class TaskDialog(QDialog):

    def __init__(self, parent=None, task=None):

        super().__init__(parent)
        self.task = task
        self.setWindowTitle("Dodaj zadanie")
        self.resize(450, 400)
        self.setMinimumSize(400, 350)

        self.title_label = QLabel("Nowe zadanie")
        self.title_label.setObjectName("dialogTitle")

        self.name_label = QLabel("Nazwa zadania")

        self.description_label = QLabel("Opis")

        self.priority_label = QLabel("Priorytet")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Wpisz nazwe zadania...")

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Wpisz opis zadania...")

        self.priority_input = QComboBox()
        self.priority_input.addItems(PRIORITIES)

        self.deadline_checkbox = QCheckBox("Ustaw termin wykonania")

        self.deadline_input = QDateEdit()
        self.deadline_input.setDate(QDate.currentDate())
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setDisplayFormat("dd.MM.yyyy")
        self.deadline_input.setEnabled(False)

        self.deadline_checkbox.toggled.connect(self.deadline_input.setEnabled)

        self.save_button = QPushButton("Zapisz zadanie")
        self.save_button.setObjectName("primaryButton")
        self.save_button.setFixedHeight(40)
        self.save_button.clicked.connect(self.validate_form)

        self.cancel_button = QPushButton("Anuluj")
        self.cancel_button.setObjectName("secondaryButton")
        self.cancel_button.setFixedHeight(40)
        self.cancel_button.clicked.connect(self.reject)

        self.button_layout = QHBoxLayout()
        self.button_layout.addStretch()
        self.button_layout.addWidget(self.cancel_button)
        self.button_layout.addWidget(self.save_button)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.addWidget(self.title_label)
        self.main_layout.addWidget(self.name_label)
        self.main_layout.addWidget(self.name_input)
        self.main_layout.addWidget(self.description_label)
        self.main_layout.addWidget(self.description_input)
        self.main_layout.addWidget(self.priority_label)
        self.main_layout.addWidget(self.priority_input)
        self.main_layout.addWidget(self.deadline_checkbox)
        self.main_layout.addWidget(self.deadline_input)

        self.main_layout.addStretch()

        self.main_layout.addLayout(self.button_layout)

        if self.task is not None:
            self.load_task()

    def validate_form(self):

        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Blad", "Podaj nazwe zadania!")
        else:
            self.accept()

    def get_task(self):

        title = self.name_input.text().strip()
        description = self.description_input.toPlainText().strip()
        priority = self.priority_input.currentText()
        deadline = None
        if self.deadline_checkbox.isChecked():
            deadline = self.deadline_input.date().toString("yyyy-MM-dd")

        return Task(
            title=title,
            description=description,
            priority=priority,
            deadline=deadline
        )

    def load_task(self):

        self.setWindowTitle("Edytuj zadanie")
        self.title_label.setText("Edytuj zadanie")
        self.save_button.setText("Zapisz zmiany")
        self.name_input.setText(self.task.title)
        self.description_input.setPlainText(self.task.description)
        self.priority_input.setCurrentText(self.task.get_priority())
        if self.task.deadline is not None:
            self.deadline_checkbox.setChecked(True) 
            date = QDate.fromString(self.task.deadline, "yyyy-MM-dd")
            self.deadline_input.setDate(date)