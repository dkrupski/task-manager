import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QPushButton, QLineEdit, QMessageBox,
                                QVBoxLayout, QHBoxLayout, QDialog, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
                                QInputDialog)
from PySide6.QtGui import QColor
from task_dialog import TaskDialog
from database import Database


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)

        self.db = Database()

        self.tasks = self.db.get_tasks()
        self.setup_ui()
        self.refresh_table()

    def add_task(self):

        dialog = TaskDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            task = dialog.get_task()
            task.task_id = self.db.add_task(task)
            self.tasks.append(task)
            self.refresh_table()

    def refresh_table(self):

        priority_colors = {
                        "Niski": "#16a34a",
                        "Sredni": "#d97706",
                        "Wysoki": "#dc2626"
                    }

        self.tasks_table.setRowCount(0)
        for row, task in enumerate(self.tasks):
            self.tasks_table.insertRow(row)
            self.tasks_table.setItem(row, 0, QTableWidgetItem(task.title))

            priority_item = QTableWidgetItem(task.get_priority())
            priority_item.setForeground(QColor(priority_colors[task.get_priority()]))
            self.tasks_table.setItem(row, 1, priority_item)

            self.tasks_table.setItem(row, 2, QTableWidgetItem(task.get_status()))

            if task.deadline is None:
                self.tasks_table.setItem(row, 3, QTableWidgetItem("-"))
            else:
                self.tasks_table.setItem(row, 3, QTableWidgetItem(task.deadline))

    def edit_task(self):

        row = self.tasks_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do edycji!")
        else:
            task = self.tasks[row]
            dialog = TaskDialog(self, task)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                updated_task = dialog.get_task()
                task.title = updated_task.title
                task.description = updated_task.description
                task.change_priority(updated_task.get_priority())
                task.deadline = updated_task.deadline
                self.db.update_task(task)

                self.refresh_table()

    def delete_task(self):

        row = self.tasks_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do usuniecia!")
        else:
            task = self.tasks[row]
            answer = QMessageBox.question(self, 
                                          "Potwierdzenie",
                                          f"Czy na pewno chcesz usunac {task.title}?",
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                          QMessageBox.StandardButton.No)
            if answer == QMessageBox.StandardButton.Yes:
                self.db.delete_task(task.task_id)
                self.tasks.pop(row)
                self.refresh_table()
                

    def change_task_status(self):

        statuses = ["Nowe", "W trakcie", "Gotowe"]

        row = self.tasks_table.currentRow()

        if row == -1:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do zmiany statusu!")
        else:
            task = self.tasks[row]
            current_status = task.get_status()
            index = statuses.index(current_status)
            new_status, ok = QInputDialog.getItem(
                self,
                "Wybor statusu",
                "Wybierz status",
                statuses,
                index,
                False
            )
            if ok:
                task.change_status(new_status)
                self.db.update_task(task)
                self.refresh_table()

    def change_task_priority(self):

        priorities = ["Niski", "Sredni", "Wysoki"]

        row = self.tasks_table.currentRow()

        if row == -1:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do zmiany priorytetu!")
        else:
            task = self.tasks[row]
            current_priority = task.get_priority()
            index = priorities.index(current_priority)
            new_priority, ok = QInputDialog.getItem(
                self,
                "Wybor priorytetu",
                "Wybierz priorytet",
                priorities,
                index,
                False
            )
            if ok:
                task.change_priority(new_priority)
                self.db.update_task(task)
                self.refresh_table()

    def closeEvent(self, event):

        self.db.close()
        
        super().closeEvent(event)

    def setup_ui(self):

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.sidebar_widget = QWidget()
        self.sidebar_widget.setFixedWidth(200)

        self.content_widget = QWidget()

        self.title_label = QLabel("Moje zadania")
        self.title_label.setStyleSheet("font-size: 28px; font-weight: bold")

        self.subtitle_label = QLabel("Zarzadzaj swoimi zadaniami")
        self.subtitle_label.setStyleSheet("font-size: 16px")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Szukaj zadania...")
        self.search_input.setFixedHeight(40)

        self.add_button = QPushButton("+ Dodaj zadanie")
        self.add_button.setFixedHeight(40)
        self.add_button.setFixedWidth(160)
        self.add_button.clicked.connect(self.add_task)

        self.desktop_button = QPushButton("Pulpit")

        self.tasks_button = QPushButton("Zadania")

        self.deadlines_button = QPushButton("Terminy")

        self.completed_button = QPushButton("Ukonczone")

        self.settings_button = QPushButton("Ustawienia")

        self.edit_button = QPushButton("Edytuj zadanie")
        self.edit_button.setFixedHeight(40)
        self.edit_button.setFixedWidth(160)
        self.edit_button.clicked.connect(self.edit_task)

        self.delete_button = QPushButton("Usun zadanie")
        self.delete_button.setFixedHeight(40)
        self.delete_button.setFixedWidth(160)
        self.delete_button.clicked.connect(self.delete_task)

        self.status_button = QPushButton("Zmien status")
        self.status_button.setFixedHeight(40)
        self.status_button.setFixedWidth(160)
        self.status_button.clicked.connect(self.change_task_status)

        self.priority_button = QPushButton("Zmien priorytet")
        self.priority_button.setFixedHeight(40)
        self.priority_button.setFixedWidth(160)
        self.priority_button.clicked.connect(self.change_task_priority)

        self.toolbar_layout = QHBoxLayout()
        self.toolbar_layout.addWidget(self.search_input)
        self.toolbar_layout.addWidget(self.priority_button)
        self.toolbar_layout.addWidget(self.status_button)
        self.toolbar_layout.addWidget(self.delete_button)
        self.toolbar_layout.addWidget(self.edit_button)
        self.toolbar_layout.addWidget(self.add_button)

        self.sidebar_layout = QVBoxLayout(self.sidebar_widget)
        self.sidebar_layout.addWidget(self.desktop_button)
        self.sidebar_layout.addWidget(self.tasks_button)
        self.sidebar_layout.addWidget(self.deadlines_button)
        self.sidebar_layout.addWidget(self.completed_button)
        self.sidebar_layout.addWidget(self.settings_button)
        self.sidebar_layout.addStretch()

        self.tasks_table = QTableWidget()
        self.tasks_table.setColumnCount(4)
        self.tasks_table.setRowCount(0)
        self.tasks_table.setHorizontalHeaderLabels(["Nazwa zadania", "Priorytet", "Status", "Termin"])
        self.tasks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tasks_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tasks_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tasks_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tasks_table.verticalHeader().setVisible(False)

        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.addWidget(self.title_label)
        self.content_layout.addWidget(self.subtitle_label)
        self.content_layout.addLayout(self.toolbar_layout)
        self.content_layout.addWidget(self.tasks_table)

        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(30, 20, 30 ,20)
        self.main_layout.setSpacing(15)
        self.main_layout.addWidget(self.sidebar_widget)
        self.main_layout.addWidget(self.content_widget)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

