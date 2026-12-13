import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QPushButton, QLineEdit, QMessageBox,
                                QVBoxLayout, QHBoxLayout, QDialog, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
                                QInputDialog, QStackedWidget, QCalendarWidget, QComboBox, QButtonGroup, QGridLayout, QProgressBar)
from PySide6.QtGui import QColor, QTextCharFormat
from PySide6.QtCore import QDate, Qt, QSize
import qtawesome as qta
from task_dialog import TaskDialog
from database import Database
from datetime import date
from statistics_card import StatisticsCard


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

        priority_order = {
                        "Niski": 1,
                        "Sredni": 2,
                        "Wysoki": 3
                    }

        status_order = {
                        "Nowe": 1,
                        "W trakcie": 2,
                        "Gotowe": 3
                    }

        selected_priority = self.priority_filter.currentText()
        selected_status = self.status_filter.currentText()
        selected_sort = self.sort_input.currentText()
        search_text = self.search_input.text().strip().lower()

        filtered_tasks = []

        for task in self.tasks:

            matches_search = search_text in task.title.lower()
            matches_priority = selected_priority == "Wszystkie" or task.get_priority() == selected_priority
            matches_status = selected_status == "Wszystkie" or task.get_status() == selected_status

            if matches_search and matches_priority and matches_status:
                filtered_tasks.append(task)

        if selected_sort == "Nazwa A-Z":
            filtered_tasks = sorted(filtered_tasks, key=lambda task: task.title.lower())
        elif selected_sort == "Nazwa Z-A":
            filtered_tasks = sorted(filtered_tasks, key=lambda task: task.title.lower(), reverse=True)
        elif selected_sort == "Priorytet rosnaco":
            filtered_tasks = sorted(filtered_tasks, key=lambda task: priority_order[task.get_priority()])
        elif selected_sort == "Priorytet malejaco":
            filtered_tasks = sorted(filtered_tasks, key=lambda task: priority_order[task.get_priority()], reverse=True)
        elif selected_sort == "Status":
            filtered_tasks = sorted(filtered_tasks, key=lambda task: status_order[task.get_status()])
        elif selected_sort in ["Termin rosnaco", "Termin malejaco"]:
            
            with_deadlines = []
            without_deadlines = []

            for task in filtered_tasks:
                if task.deadline is None:
                    without_deadlines.append(task)
                else:
                    with_deadlines.append(task)

            if selected_sort == "Termin rosnaco":
                with_deadlines = sorted(with_deadlines, key=lambda task: task.deadline)
            else:
                with_deadlines = sorted(with_deadlines, key=lambda task: task.deadline, reverse=True)

            filtered_tasks = with_deadlines + without_deadlines

        self.tasks_table.setRowCount(0)

        overdue_count = 0

        for row, task in enumerate(filtered_tasks):
            self.tasks_table.insertRow(row)

            title_item = QTableWidgetItem(task.title)
            title_item.setData(Qt.ItemDataRole.UserRole, task.task_id)
            self.tasks_table.setItem(row, 0, title_item)

            priority_item = QTableWidgetItem(task.get_priority())
            priority_item.setForeground(QColor(priority_colors[task.get_priority()]))
            self.tasks_table.setItem(row, 1, priority_item)

            self.tasks_table.setItem(row, 2, QTableWidgetItem(task.get_status()))

            if task.deadline is None:
                self.tasks_table.setItem(row, 3, QTableWidgetItem("-"))
            else:
                data = date.fromisoformat(task.deadline)
                formatted_date = data.strftime("%d.%m.%Y")
                deadline_item = QTableWidgetItem(formatted_date)
                if task.is_overdue():
                    overdue_count += 1
                    deadline_item.setForeground(QColor("#dc2626"))
                    deadline_item.setText(f"{formatted_date} (Po terminie)")
                self.tasks_table.setItem(row, 3, deadline_item)

        self.tasks_count_label.setText(f"Wyswietlono {len(filtered_tasks)} z {len(self.tasks)} zadan | Po terminie: {overdue_count}")

    def edit_task(self):

        task = self.get_selected_task()

        if task is None:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do edycji!")
        else:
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

        task = self.get_selected_task()

        if task is None:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do usuniecia!")
        else:
            answer = QMessageBox.question(self, 
                                          "Potwierdzenie",
                                          f"Czy na pewno chcesz usunac {task.title}?",
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                          QMessageBox.StandardButton.No)
            if answer == QMessageBox.StandardButton.Yes:
                self.db.delete_task(task.task_id)
                self.tasks.remove(task)
                self.refresh_table()
                
    def change_task_status(self):

        statuses = ["Nowe", "W trakcie", "Gotowe"]

        task = self.get_selected_task()

        if task is None:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do zmiany statusu!")
        else:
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

        task = self.get_selected_task()

        if task is None:
            QMessageBox.warning(self, "Blad", "Wybierz zadanie do zmiany priorytetu!")
        else:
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

    def show_tasks(self):

        self.stacked_widget.setCurrentIndex(0)

    def show_calendar(self):

        self.stacked_widget.setCurrentIndex(1)
        self.refresh_calendar_tasks()
        self.highlight_calendar_dates()

    def show_dashboard(self):

        self.stacked_widget.setCurrentIndex(2)
        self.refresh_dashboard()

    def show_completed(self):

        self.stacked_widget.setCurrentIndex(3)
        self.refresh_completed_tasks()

    def show_settings(self):

        self.stacked_widget.setCurrentIndex(4)

    def refresh_calendar_tasks(self):

        selected_date = self.calendar.selectedDate().toString("yyyy-MM-dd")
        formatted_date = self.calendar.selectedDate().toString("dd.MM.yyyy")

        self.calendar_tasks_label.setText(f"Zadania na dzien {formatted_date}")

        filtered_tasks = []

        for task in self.tasks:
            if task.deadline == selected_date:
                filtered_tasks.append(task)

        self.calendar_tasks_table.setRowCount(0)

        for row, task in enumerate(filtered_tasks):
            self.calendar_tasks_table.insertRow(row)
            self.calendar_tasks_table.setItem(row, 0, QTableWidgetItem(task.title))
            self.calendar_tasks_table.setItem(row, 1, QTableWidgetItem(task.get_priority()))
            self.calendar_tasks_table.setItem(row, 2, QTableWidgetItem(task.get_status()))

    def highlight_calendar_dates(self):

        self.calendar.setDateTextFormat(QDate(), QTextCharFormat())

        date_format = QTextCharFormat()
        date_format.setBackground(QColor("#dbeafe"))
        date_format.setForeground(QColor("#1d4ed8"))

        for task in self.tasks:
            if task.deadline is not None:
                formatted_date = QDate.fromString(task.deadline, "yyyy-MM-dd")

                if formatted_date.isValid():
                    self.calendar.setDateTextFormat(formatted_date, date_format)

    def search_tasks(self):

        self.refresh_table()

    def get_selected_task(self):

        row = self.tasks_table.currentRow()

        if row == -1:
            return None

        item = self.tasks_table.item(row, 0)
        task_id = item.data(Qt.ItemDataRole.UserRole)

        for task in self.tasks:
            if task.task_id == task_id:
                return task
            
        return None

    def reset_filters(self):

        self.search_input.clear()
        self.priority_filter.setCurrentText("Wszystkie")
        self.status_filter.setCurrentText("Wszystkie")

    def refresh_completed_tasks(self):

        completed_tasks = []

        priority_colors = {
                            "Niski": "#16a34a",
                            "Sredni": "#d97706",
                            "Wysoki": "#dc2626"
                            }

        for task in self.tasks:
            if task.get_status() == "Gotowe":
                completed_tasks.append(task)

        self.completed_table.setRowCount(0)

        for row, task in enumerate(completed_tasks):

            self.completed_table.insertRow(row)

            self.completed_table.setItem(row, 0, QTableWidgetItem(task.title))

            priority_item = QTableWidgetItem(task.get_priority())
            priority_item.setForeground(QColor(priority_colors[task.get_priority()]))
            self.completed_table.setItem(row, 1, priority_item)
            
            self.completed_table.setItem(row, 2, QTableWidgetItem(task.get_status()))

            if task.deadline is None:
                self.completed_table.setItem(row, 3, QTableWidgetItem("-"))
            else:
                data = date.fromisoformat(task.deadline)
                formatted_date = data.strftime("%d.%m.%Y")
                deadline_item = QTableWidgetItem(formatted_date)
                self.completed_table.setItem(row, 3, deadline_item)

        self.completed_count_label.setText(f"Liczba ukonczonych zadan: {len(completed_tasks)}")

    def get_task_statistics(self):

        total = len(self.tasks)

        active = 0

        completed = 0

        overdue = 0

        for task in self.tasks:
            if task.get_status() in ["Nowe", "W trakcie"]:
                active += 1
            else:
                completed += 1

            if task.is_overdue():
                overdue += 1

        return {
            "total": total,
            "active": active,
            "completed": completed,
            "overdue": overdue
        }

    def get_completion_percentage(self):

        statistics = self.get_task_statistics()
        total = statistics["total"]
        completed = statistics["completed"]

        if total == 0:
            return 0
        else:
            progress = round((completed / total) * 100)
            return progress

    def get_upcoming_tasks(self):

        tasks = []

        today = date.today()


        for task in self.tasks:
            if task.deadline is not None and task.get_status() != "Gotowe":
                data = date.fromisoformat(task.deadline)
                if data >= today:
                    tasks.append(task)

        tasks = sorted(tasks, key=lambda task: task.deadline)

        return tasks[:3]

    def refresh_upcoming_tasks(self):

        priority_colors = {
                "Niski": "#16a34a",
                "Sredni": "#d97706",
                "Wysoki": "#dc2626"
            }

        tasks = self.get_upcoming_tasks()

        self.upcoming_table.setRowCount(0)

        for row, task in enumerate(tasks):
            self.upcoming_table.insertRow(row)

            self.upcoming_table.setItem(row, 0, QTableWidgetItem(task.title))

            priority_item = QTableWidgetItem(task.get_priority())
            priority_item.setForeground(QColor(priority_colors[task.get_priority()]))
            self.upcoming_table.setItem(row, 1, priority_item)

            data = date.fromisoformat(task.deadline)
            formatted_date = data.strftime("%d.%m.%Y")
            self.upcoming_table.setItem(row, 2, QTableWidgetItem(formatted_date))

    def refresh_dashboard(self):

        progress = self.get_completion_percentage()

        statistics = self.get_task_statistics()

        self.total_card.set_value(statistics["total"])
        self.active_card.set_value(statistics["active"])
        self.completed_card.set_value(statistics["completed"])
        self.overdue_card.set_value(statistics["overdue"])

        self.progress_bar.setValue(progress)

        self.progress_percentage.setText(f"{progress}%")

        self.progress_description.setText(f"Ukonczono {statistics['completed']} z {statistics['total']} zadan")

        self.refresh_upcoming_tasks()

    def setup_ui(self):

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.sidebar_widget = QWidget()
        self.sidebar_widget.setObjectName("sidebar")
        self.sidebar_widget.setFixedWidth(200)

        self.content_widget = QWidget()

        self.calendar_widget = QWidget()

        self.dashboard_widget = QWidget()

        self.completed_widget = QWidget()

        self.settings_widget = QWidget()

        self.progress_widget = QWidget()
        self.progress_widget.setObjectName("progressCard")

        self.upcoming_widget = QWidget()
        self.upcoming_widget.setObjectName("upcomingCard")

        self.tasks_table = QTableWidget()
        self.tasks_table.setColumnCount(4)
        self.tasks_table.setRowCount(0)
        self.tasks_table.setHorizontalHeaderLabels(["Nazwa zadania", "Priorytet", "Status", "Termin"])
        self.tasks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tasks_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tasks_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tasks_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tasks_table.verticalHeader().setVisible(False)
        self.tasks_table.setAlternatingRowColors(True)
        self.tasks_table.verticalHeader().setDefaultSectionSize(44)
        
        self.calendar_tasks_table = QTableWidget()
        self.calendar_tasks_table.setColumnCount(3)
        self.calendar_tasks_table.setRowCount(0)
        self.calendar_tasks_table.setHorizontalHeaderLabels(["Nazwa zadania", "Priorytet", "Status"])
        self.calendar_tasks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.calendar_tasks_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.calendar_tasks_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.calendar_tasks_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.calendar_tasks_table.verticalHeader().setVisible(False)
        self.calendar_tasks_table.setAlternatingRowColors(True)
        self.calendar_tasks_table.verticalHeader().setDefaultSectionSize(44)

        self.completed_table = QTableWidget()
        self.completed_table.setColumnCount(4)
        self.completed_table.setHorizontalHeaderLabels(["Nazwa zadania", "Priorytet", "Status", "Termin"])
        self.completed_table.setRowCount(0)
        self.completed_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.completed_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.completed_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.completed_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.completed_table.verticalHeader().setVisible(False)
        self.completed_table.setAlternatingRowColors(True)
        self.completed_table.verticalHeader().setDefaultSectionSize(44)

        self.upcoming_table = QTableWidget()
        self.upcoming_table.setColumnCount(3)
        self.upcoming_table.setHorizontalHeaderLabels(["Nazwa zadania", "Priorytet", "Termin"])
        self.upcoming_table.setRowCount(0)
        self.upcoming_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.upcoming_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.upcoming_table.verticalHeader().setVisible(False)
        self.upcoming_table.setAlternatingRowColors(True)
        self.upcoming_table.verticalHeader().setDefaultSectionSize(44)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.content_widget)
        self.stacked_widget.addWidget(self.calendar_widget)
        self.stacked_widget.addWidget(self.dashboard_widget)
        self.stacked_widget.addWidget(self.completed_widget)
        self.stacked_widget.addWidget(self.settings_widget)
        self.stacked_widget.setCurrentIndex(0)

        self.calendar = QCalendarWidget()
        self.calendar.selectionChanged.connect(self.refresh_calendar_tasks)

        self.title_label = QLabel("Moje zadania")
        self.title_label.setObjectName("pageTitle")

        self.subtitle_label = QLabel("Zarzadzaj swoimi zadaniami")
        self.subtitle_label.setObjectName("pageSubtitle")

        self.calendar_title = QLabel("Terminy zadan")
        self.calendar_title.setObjectName("pageTitle")

        self.calendar_tasks_label = QLabel("Zadania na wybrany dzien")
        self.calendar_tasks_label.setObjectName("sectionTitle")

        self.tasks_count_label = QLabel()
        self.tasks_count_label.setObjectName("tasksCount")

        self.app_title = QLabel("Task Manager")
        self.app_title.setObjectName("appTitle")

        self.app_subtitle = QLabel("Zarzadzanie zadaniami")
        self.app_subtitle.setObjectName("appSubtitle")

        self.version_label = QLabel("Wersja 1.0")
        self.version_label.setObjectName("appVersion")

        self.dashboard_title = QLabel("Pulpit")
        self.dashboard_title.setObjectName("pageTitle")

        self.completed_title = QLabel("Ukonczone zadania")
        self.completed_title.setObjectName("pageTitle")

        self.settings_title = QLabel("Ustawienia")
        self.settings_title.setObjectName("pageTitle")

        self.completed_count_label = QLabel()
        self.completed_count_label.setObjectName("taskCount")

        self.progress_title = QLabel("Postep realizacji zadan")
        self.progress_title.setObjectName("progressTitle")

        self.progress_description = QLabel("Ukonczono 0 z 0 zadan")
        self.progress_description.setObjectName("progressDescription")

        self.progress_percentage = QLabel("0%")
        self.progress_percentage.setObjectName("progressPercentage")

        self.upcoming_title = QLabel("Najblizsze terminy")
        self.upcoming_title.setObjectName("upcomingTitle")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Szukaj zadania...")
        self.search_input.setFixedHeight(40)
        self.search_input.textChanged.connect(self.search_tasks)

        self.add_button = QPushButton("+ Dodaj zadanie")
        self.add_button.setObjectName("primaryButton")
        self.add_button.setFixedHeight(40)
        self.add_button.clicked.connect(self.add_task)

        self.desktop_button = QPushButton("Pulpit")
        self.desktop_button.clicked.connect(self.show_dashboard)
        self.desktop_button.setCheckable(True)
        self.desktop_button.setIcon(qta.icon("fa5s.home", color="#cbd5e1", color_on="#ffffff"))
        self.desktop_button.setIconSize(QSize(18, 18))

        self.tasks_button = QPushButton("Zadania")
        self.tasks_button.clicked.connect(self.show_tasks)
        self.tasks_button.setCheckable(True)
        self.tasks_button.setChecked(True)
        self.tasks_button.setIcon(qta.icon("fa5s.tasks", color="#cbd5e1", color_on="#ffffff"))
        self.tasks_button.setIconSize(QSize(18, 18))

        self.deadlines_button = QPushButton("Terminy")
        self.deadlines_button.clicked.connect(self.show_calendar)
        self.deadlines_button.setCheckable(True)
        self.deadlines_button.setIcon(qta.icon("fa5s.calendar-alt", color="#cbd5e1", color_on="#ffffff"))
        self.deadlines_button.setIconSize(QSize(18, 18))

        self.completed_button = QPushButton("Ukonczone")
        self.completed_button.clicked.connect(self.show_completed)
        self.completed_button.setCheckable(True)
        self.completed_button.setIcon(qta.icon("fa5s.check-circle", color="#cbd5e1", color_on="#ffffff"))
        self.completed_button.setIconSize(QSize(18, 18))

        self.settings_button = QPushButton("Ustawienia")
        self.settings_button.clicked.connect(self.show_settings)
        self.settings_button.setCheckable(True)
        self.settings_button.setIcon(qta.icon("fa5s.cog", color="#cbd5e1", color_on="#ffffff"))
        self.settings_button.setIconSize(QSize(18, 18))

        self.edit_button = QPushButton("Edytuj zadanie")
        self.edit_button.setObjectName("secondaryButton")
        self.edit_button.setFixedHeight(40)
        self.edit_button.clicked.connect(self.edit_task)

        self.delete_button = QPushButton("Usun zadanie")
        self.delete_button.setObjectName("dangerButton")
        self.delete_button.setFixedHeight(40)
        self.delete_button.clicked.connect(self.delete_task)

        self.status_button = QPushButton("Zmien status")
        self.status_button.setObjectName("secondaryButton")
        self.status_button.setFixedHeight(40)
        self.status_button.clicked.connect(self.change_task_status)

        self.priority_button = QPushButton("Zmien priorytet")
        self.priority_button.setObjectName("secondaryButton")
        self.priority_button.setFixedHeight(40)
        self.priority_button.clicked.connect(self.change_task_priority)

        self.navigation_group = QButtonGroup(self)
        self.navigation_group.setExclusive(True)
        self.navigation_group.addButton(self.desktop_button)
        self.navigation_group.addButton(self.tasks_button)
        self.navigation_group.addButton(self.deadlines_button)
        self.navigation_group.addButton(self.completed_button)
        self.navigation_group.addButton(self.settings_button)

        self.reset_filters_button = QPushButton("Resetuj filtry")
        self.reset_filters_button.setObjectName("secondaryButton")
        self.reset_filters_button.setFixedHeight(40)
        self.reset_filters_button.setMinimumWidth(120)
        self.reset_filters_button.clicked.connect(self.reset_filters)

        self.priority_filter = QComboBox()
        self.priority_filter.addItems(["Wszystkie", "Niski", "Sredni", "Wysoki"])
        self.priority_filter.setFixedHeight(40)
        self.priority_filter.setMinimumWidth(120)
        self.priority_filter.currentTextChanged.connect(self.refresh_table)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["Wszystkie", "Nowe", "W trakcie", "Gotowe"])
        self.status_filter.setFixedHeight(40)
        self.status_filter.setMinimumWidth(120)
        self.status_filter.currentTextChanged.connect(self.refresh_table)

        self.sort_input = QComboBox()
        self.sort_input.addItems([
                                "Domyslnie",
                                "Nazwa A-Z",
                                "Nazwa Z-A",
                                "Priorytet rosnaco",
                                "Priorytet malejaco",
                                "Status",
                                "Termin rosnaco",
                                "Termin malejaco"
                                ])
        self.sort_input.setFixedHeight(40)
        self.sort_input.setMinimumWidth(160)
        self.sort_input.currentTextChanged.connect(self.refresh_table)

        self.total_card = StatisticsCard("Wszystkie zadania", color="#2563eb", icon_name="fa5s.tasks")

        self.active_card = StatisticsCard("Aktywne", color="#d97706", icon_name="fa5s.clock")

        self.completed_card = StatisticsCard("Ukonczone", color="#16a34a", icon_name="fa5s.check-circle")

        self.overdue_card = StatisticsCard("Po terminie", color="#dc2626", icon_name="fa5s.exclamation-circle")

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(16)
        self.progress_bar.setTextVisible(False)

        self.filters_layout = QHBoxLayout()
        self.filters_layout.addWidget(self.search_input)
        self.filters_layout.addWidget(self.priority_filter)
        self.filters_layout.addWidget(self.status_filter)
        self.filters_layout.addWidget(self.sort_input)
        self.filters_layout.addWidget(self.reset_filters_button)
        self.filters_layout.setSpacing(10)

        self.actions_layout = QHBoxLayout()
        self.actions_layout.addWidget(self.priority_button)
        self.actions_layout.addWidget(self.status_button)
        self.actions_layout.addWidget(self.delete_button)
        self.actions_layout.addWidget(self.edit_button)
        self.actions_layout.addWidget(self.add_button)
        self.actions_layout.setSpacing(10)

        self.sidebar_layout = QVBoxLayout(self.sidebar_widget)
        self.sidebar_layout.setContentsMargins(18, 24, 18, 24)
        self.sidebar_layout.setSpacing(10)
        self.sidebar_layout.addWidget(self.app_title)
        self.sidebar_layout.addWidget(self.app_subtitle)
        self.sidebar_layout.addWidget(self.desktop_button)
        self.sidebar_layout.addWidget(self.tasks_button)
        self.sidebar_layout.addWidget(self.deadlines_button)
        self.sidebar_layout.addWidget(self.completed_button)
        self.sidebar_layout.addWidget(self.settings_button)
        self.sidebar_layout.addStretch()
        self.sidebar_layout.addWidget(self.version_label)

        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.addWidget(self.title_label)
        self.content_layout.addWidget(self.subtitle_label)
        self.content_layout.addLayout(self.filters_layout)
        self.content_layout.addLayout(self.actions_layout)
        self.content_layout.addWidget(self.tasks_count_label)
        self.content_layout.addWidget(self.tasks_table)

        self.calendar_layout = QVBoxLayout(self.calendar_widget)
        self.calendar_layout.addWidget(self.calendar_title)
        self.calendar_layout.addWidget(self.calendar)
        self.calendar_layout.addWidget(self.calendar_tasks_label)
        self.calendar_layout.addWidget(self.calendar_tasks_table)

        self.statistics_layout = QGridLayout()
        self.statistics_layout.setSpacing(15)
        self.statistics_layout.addWidget(self.total_card, 0, 0)
        self.statistics_layout.addWidget(self.active_card, 0, 1)
        self.statistics_layout.addWidget(self.completed_card, 1, 0)
        self.statistics_layout.addWidget(self.overdue_card, 1, 1)

        self.dashboard_layout = QVBoxLayout(self.dashboard_widget)
        self.dashboard_layout.addWidget(self.dashboard_title)
        self.dashboard_layout.addLayout(self.statistics_layout)
        self.dashboard_layout.addWidget(self.progress_widget)
        self.dashboard_layout.addWidget(self.upcoming_widget)
        self.dashboard_layout.addStretch()

        self.completed_layout = QVBoxLayout(self.completed_widget)
        self.completed_layout.addWidget(self.completed_title)
        self.completed_layout.addWidget(self.completed_count_label)
        self.completed_layout.addWidget(self.completed_table)

        self.settings_layout = QVBoxLayout(self.settings_widget)
        self.settings_layout.addWidget(self.settings_title)
        self.settings_layout.addStretch()

        self.progress_info_layout = QHBoxLayout()
        self.progress_info_layout.addWidget(self.progress_description)
        self.progress_info_layout.addStretch()
        self.progress_info_layout.addWidget(self.progress_percentage)

        self.progress_layout = QVBoxLayout(self.progress_widget)
        self.progress_layout.setContentsMargins(20, 16, 20 ,16)
        self.progress_layout.setSpacing(12)
        self.progress_layout.addWidget(self.progress_title)
        self.progress_layout.addLayout(self.progress_info_layout)
        self.progress_layout.addWidget(self.progress_bar)

        self.upcoming_layout = QVBoxLayout(self.upcoming_widget)
        self.upcoming_layout.setContentsMargins(20, 16, 20, 16)
        self.upcoming_layout.setSpacing(12)
        self.upcoming_layout.addWidget(self.upcoming_title)
        self.upcoming_layout.addWidget(self.upcoming_table)

        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(30, 20, 30 ,20)
        self.main_layout.setSpacing(15)
        self.main_layout.addWidget(self.sidebar_widget)
        self.main_layout.addWidget(self.stacked_widget)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    with open("styles.qss", "r") as plik:
        stylesheet = plik.read()

    app.setStyleSheet(stylesheet)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

