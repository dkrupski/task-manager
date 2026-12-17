from datetime import date, timedelta
import pytest
import sqlite3

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import QDialog, QInputDialog, QMessageBox, QStackedWidget

from main import MainWindow
from task import Task
from task_dialog import TaskDialog


@pytest.fixture
def main_window(qtbot):

    window = MainWindow(":memory:")
    qtbot.addWidget(window)

    return window

def test_main_window_creation(main_window):

    main_window.show()

    assert main_window.isVisible()
    assert main_window.windowTitle() == "Task Manager"
    assert len(main_window.service.get_tasks()) == 0

def test_main_window_empty_table(main_window):

    assert main_window.tasks_table.rowCount() == 0
    assert main_window.tasks_table.columnCount() == 4

def test_main_window_default_filters(main_window):

    assert main_window.priority_filter.currentText() == "Wszystkie"
    assert main_window.status_filter.currentText() == "Wszystkie"

def test_main_window_empty_search(main_window):

    assert main_window.search_input.text() == ""

def test_main_window_display_task(main_window):

    task = Task(
        title="Nauka Pythona",
        priority="Wysoki",
        status="W trakcie",
        deadline="2099-05-15"
    )

    main_window.service.add_task(task)
    main_window.refresh_table()

    table = main_window.tasks_table

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Nauka Pythona"
    assert table.item(0, 1).text() == "Wysoki"
    assert table.item(0, 2).text() == "W trakcie"
    assert table.item(0, 3).text() == "15.05.2099"

def test_main_window_display_multiple_tasks(main_window):

    main_window.service.add_task(Task("Python"))
    main_window.service.add_task(Task("Linux"))
    main_window.service.add_task(Task("SQL"))

    main_window.refresh_table()

    table = main_window.tasks_table

    titles = [
        table.item(row, 0).text()
        for row in range(table.rowCount())
    ]

    assert table.rowCount() == 3
    assert set(titles) == {"Python", "Linux", "SQL"}

def test_main_window_task_id(main_window):

    task = Task("Nauka Pythona")

    main_window.service.add_task(task)
    main_window.refresh_table()

    item = main_window.tasks_table.item(0, 0)

    task_id = item.data(Qt.ItemDataRole.UserRole)

    assert task_id == task.task_id
    assert task_id is not None

def test_main_window_empty_dashboard(main_window):

    main_window.refresh_dashboard()

    assert main_window.total_card.value_label.text() == "0"
    assert main_window.active_card.value_label.text() == "0"
    assert main_window.completed_card.value_label.text() == "0"
    assert main_window.overdue_card.value_label.text() == "0"

    assert main_window.progress_bar.value() == 0

def test_main_window_dashboard_statistics(main_window):

    yesterday = (date.today() - timedelta(days=1)).isoformat()

    main_window.service.add_task(
        Task("Python", status="Nowe")
    )

    main_window.service.add_task(
        Task("Linux", status="W trakcie", deadline=yesterday)
    )

    main_window.service.add_task(
        Task("SQL", status="Gotowe")
    )

    main_window.service.add_task(
        Task("Bash", status="Gotowe")
    )

    main_window.refresh_dashboard()

    assert main_window.total_card.value_label.text() == "4"
    assert main_window.active_card.value_label.text() == "2"
    assert main_window.completed_card.value_label.text() == "2"
    assert main_window.overdue_card.value_label.text() == "1"

    assert main_window.progress_bar.value() == 50
    assert main_window.progress_percentage.text() == "50%"

def test_main_window_upcoming_tasks(main_window):

    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    main_window.service.add_task(
        Task("Python", deadline=tomorrow)
    )

    main_window.service.add_task(
        Task("Linux")
    )

    main_window.service.add_task(
        Task("SQL", deadline=tomorrow, status="Gotowe")
    )

    main_window.refresh_dashboard()

    table = main_window.upcoming_table

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Python"

def test_main_window_add_task(main_window, monkeypatch):

    def fake_exec(dialog):
        dialog.name_input.setText("Nauka Pythona")
        dialog.description_input.setPlainText("Testowanie GUI")
        dialog.priority_input.setCurrentText("Wysoki")

        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(TaskDialog, "exec", fake_exec)

    main_window.add_task()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    assert len(tasks) == 1
    assert len(tasks_db) == 1
    assert table.rowCount() == 1

    assert tasks[0].title == "Nauka Pythona"
    assert tasks[0].description == "Testowanie GUI"
    assert tasks[0].get_priority() == "Wysoki"

    assert tasks_db[0].title == "Nauka Pythona"
    assert table.item(0, 0).text() == "Nauka Pythona"

def test_main_window_cancel_add_task(main_window, monkeypatch):

    def fake_exec(dialog):
        dialog.name_input.setText("Nauka Pythona")

        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(TaskDialog, "exec", fake_exec)

    main_window.add_task()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    assert len(tasks) == 0
    assert len(tasks_db) == 0
    assert table.rowCount() == 0

def test_main_window_edit_task(main_window, monkeypatch):

    task = Task(
        title="Nauka Pythona",
        description="Stary opis",
        priority="Niski",
        status="W trakcie"
    )

    main_window.service.add_task(task)
    main_window.refresh_table()

    task_id = task.task_id

    main_window.tasks_table.selectRow(0)

    def fake_exec(dialog):
        dialog.name_input.setText("Nauka Linuxa")
        dialog.description_input.setPlainText("Nowy opis")
        dialog.priority_input.setCurrentText("Wysoki")

        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(TaskDialog, "exec", fake_exec)

    main_window.edit_task()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    for task_list in (tasks, tasks_db):

        assert len(task_list) == 1
        assert task_list[0].title == "Nauka Linuxa"
        assert task_list[0].description == "Nowy opis"
        assert task_list[0].get_priority() == "Wysoki"
        assert task_list[0].get_status() == "W trakcie"
        assert task_list[0].task_id == task_id

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Nauka Linuxa"
    assert table.item(0, 1).text() == "Wysoki"
    assert table.item(0, 2).text() == "W trakcie"

def test_main_window_delete_task(main_window, monkeypatch):

    main_window.service.add_task(Task("Python"))
    main_window.service.add_task(Task("Linux"))

    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_question(*args, **kwargs):
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr(QMessageBox, "question", fake_question)

    main_window.delete_task()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    for task_list in (tasks, tasks_db):

        assert len(task_list) == 1
        assert task_list[0].title == "Linux"

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Linux"

def test_main_window_cancel_delete_task(main_window, monkeypatch):

    main_window.service.add_task(Task("Python"))

    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_question(*args, **kwargs):
        return QMessageBox.StandardButton.No

    monkeypatch.setattr(QMessageBox, "question", fake_question)

    main_window.delete_task()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    for task_list in (tasks, tasks_db):

        assert len(task_list) == 1
        assert task_list[0].title == "Python"

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Python"

def test_main_window_change_status(main_window, monkeypatch):

    task = Task("Python", status="Nowe")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_get_item(*args, **kwargs):
        return "Gotowe", True

    monkeypatch.setattr(QInputDialog, "getItem", fake_get_item)

    main_window.change_task_status()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    assert tasks[0].get_status() == "Gotowe"
    assert tasks_db[0].get_status() == "Gotowe"
    assert table.item(0, 2).text() == "Gotowe"

def test_main_window_cancel_change_status(main_window, monkeypatch):

    task = Task("Python", status="Nowe")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_get_item(*args, **kwargs):
        return "Gotowe", False

    monkeypatch.setattr(QInputDialog, "getItem", fake_get_item)

    main_window.change_task_status()

    assert task.get_status() == "Nowe"
    assert main_window.service.db.get_tasks()[0].get_status() == "Nowe"
    assert main_window.tasks_table.item(0, 2).text() == "Nowe"

def test_main_window_cancel_change_priority(main_window, monkeypatch):

    task = Task("Python", priority="Niski")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_get_item(*args, **kwargs):
        return "Wysoki", False

    monkeypatch.setattr(QInputDialog, "getItem", fake_get_item)

    main_window.change_task_priority()

    assert task.get_priority() == "Niski"
    assert main_window.service.db.get_tasks()[0].get_priority() == "Niski"
    assert main_window.tasks_table.item(0, 1).text() == "Niski"

def test_main_window_search(main_window, qtbot):

    main_window.service.add_task(Task("Nauka Pythona"))
    main_window.service.add_task(Task("Nauka Linuxa"))
    main_window.service.add_task(Task("Zakupy"))

    main_window.refresh_table()
    main_window.show_tasks()
    main_window.show()

    qtbot.keyClicks(main_window.search_input, "NAUKA")

    table = main_window.tasks_table

    assert table.rowCount() == 2

    titles = [
        table.item(row, 0).text()
        for row in range(table.rowCount())
    ]

    assert set(titles) == {"Nauka Pythona", "Nauka Linuxa"}

def test_main_window_search_no_results(main_window):

    main_window.service.add_task(Task("Python"))
    main_window.service.add_task(Task("Linux"))

    main_window.refresh_table()

    main_window.search_input.setText("Java")

    assert main_window.tasks_table.rowCount() == 0
    assert len(main_window.service.get_tasks()) == 2

def test_main_window_clear_search(main_window):

    main_window.service.add_task(Task("Python"))
    main_window.service.add_task(Task("Linux"))

    main_window.refresh_table()

    main_window.search_input.setText("Python")

    assert main_window.tasks_table.rowCount() == 1

    main_window.search_input.clear()

    assert main_window.tasks_table.rowCount() == 2

def test_main_window_priority_filter(main_window):

    main_window.service.add_task(Task("Python", priority="Wysoki"))
    main_window.service.add_task(Task("Linux", priority="Niski"))
    main_window.service.add_task(Task("SQL", priority="Wysoki"))

    main_window.refresh_table()

    main_window.priority_filter.setCurrentText("Wysoki")

    table = main_window.tasks_table

    assert table.rowCount() == 2

    for row in range(table.rowCount()):
        assert table.item(row, 1).text() == "Wysoki"

    assert len(main_window.service.get_tasks()) == 3

def test_main_window_status_filter(main_window):

    main_window.service.add_task(Task("Python", status="Nowe"))
    main_window.service.add_task(Task("Linux", status="W trakcie"))
    main_window.service.add_task(Task("SQL", status="Gotowe"))

    main_window.refresh_table()

    main_window.status_filter.setCurrentText("Gotowe")

    table = main_window.tasks_table

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "SQL"
    assert table.item(0, 2).text() == "Gotowe"

def test_main_window_clear_priority_filter(main_window):

    main_window.service.add_task(Task("Python", priority="Wysoki"))
    main_window.service.add_task(Task("Linux", priority="Niski"))

    main_window.refresh_table()

    main_window.priority_filter.setCurrentText("Wysoki")

    assert main_window.tasks_table.rowCount() == 1

    main_window.priority_filter.setCurrentText("Wszystkie")

    assert main_window.tasks_table.rowCount() == 2

def test_main_window_combined_filters(main_window):

    main_window.service.add_task(
        Task("Nauka Pythona", priority="Wysoki", status="Nowe")
    )

    main_window.service.add_task(
        Task("Nauka Linuxa", priority="Niski", status="Nowe")
    )

    main_window.service.add_task(
        Task("Nauka SQL", priority="Wysoki", status="Gotowe")
    )

    main_window.service.add_task(
        Task("Zakupy", priority="Wysoki", status="Nowe")
    )

    main_window.refresh_table()

    main_window.search_input.setText("Nauka")
    main_window.priority_filter.setCurrentText("Wysoki")
    main_window.status_filter.setCurrentText("Nowe")

    table = main_window.tasks_table

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Nauka Pythona"
    assert len(main_window.service.get_tasks()) == 4

def test_main_window_reset_filters(main_window):

    main_window.service.add_task(
        Task("Python", priority="Wysoki", status="Nowe")
    )

    main_window.service.add_task(
        Task("Linux", priority="Niski", status="Gotowe")
    )

    main_window.refresh_table()

    main_window.search_input.setText("Python")
    main_window.priority_filter.setCurrentText("Wysoki")
    main_window.status_filter.setCurrentText("Nowe")

    assert main_window.tasks_table.rowCount() == 1

    main_window.reset_filters()

    assert main_window.search_input.text() == ""
    assert main_window.priority_filter.currentText() == "Wszystkie"
    assert main_window.status_filter.currentText() == "Wszystkie"

    assert main_window.tasks_table.rowCount() == 2

@pytest.mark.parametrize("sort_by, expected", [
    ("Nazwa A-Z", ["Bash", "Linux", "Python"]),
    ("Nazwa Z-A", ["Python", "Linux", "Bash"])
])
def test_main_window_sort_by_title(main_window, sort_by, expected):

    main_window.service.add_task(Task("Python"))
    main_window.service.add_task(Task("Bash"))
    main_window.service.add_task(Task("Linux"))

    main_window.refresh_table()
    main_window.sort_input.setCurrentText(sort_by)

    table = main_window.tasks_table

    titles = [
        table.item(row, 0).text()
        for row in range(table.rowCount())
    ]

    assert titles == expected

@pytest.mark.parametrize("sort_by, expected", [
    ("Priorytet rosnaco", ["Niski", "Sredni", "Wysoki"]),
    ("Priorytet malejaco", ["Wysoki", "Sredni", "Niski"])
])
def test_main_window_sort_by_priority(main_window, sort_by, expected):

    main_window.service.add_task(Task("Python", priority="Wysoki"))
    main_window.service.add_task(Task("Bash", priority="Niski"))
    main_window.service.add_task(Task("Linux", priority="Sredni"))

    main_window.refresh_table()
    main_window.sort_input.setCurrentText(sort_by)

    table = main_window.tasks_table

    priorities = [
        table.item(row, 1).text()
        for row in range(table.rowCount())
    ]

    assert priorities == expected

@pytest.mark.parametrize("sort_by, expected", [
    ("Termin rosnaco", ["Linux", "Python", "Bash"]),
    ("Termin malejaco", ["Python", "Linux", "Bash"])
])
def test_main_window_sort_by_deadline(main_window, sort_by, expected):

    main_window.service.add_task(
        Task("Python", deadline="2099-06-20")
    )

    main_window.service.add_task(
        Task("Bash")
    )

    main_window.service.add_task(
        Task("Linux", deadline="2099-06-10")
    )

    main_window.refresh_table()
    main_window.sort_input.setCurrentText(sort_by)

    table = main_window.tasks_table

    titles = [
        table.item(row, 0).text()
        for row in range(table.rowCount())
    ]

    assert titles == expected

def test_main_window_change_priority(main_window, monkeypatch):

    task = Task("Python", priority="Niski")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_get_item(*args, **kwargs):
        return "Wysoki", True

    monkeypatch.setattr(QInputDialog, "getItem", fake_get_item)

    main_window.change_task_priority()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    assert tasks[0].get_priority() == "Wysoki"
    assert tasks_db[0].get_priority() == "Wysoki"
    assert table.item(0, 1).text() == "Wysoki"

@pytest.mark.parametrize("method_name, expected_index", [
    ("show_tasks", 0),
    ("show_calendar", 1),
    ("show_dashboard", 2),
    ("show_completed", 3),
    ("show_settings", 4)
])
def test_main_window_navigation(main_window, method_name, expected_index):

    method = getattr(main_window, method_name)

    method()

    stacked_widget = main_window.findChild(QStackedWidget)

    assert stacked_widget.currentIndex() == expected_index

def test_main_window_calendar_tasks(main_window):

    main_window.service.add_task(
        Task("Python", deadline="2027-05-15")
    )

    main_window.service.add_task(
        Task("Linux", deadline="2027-05-16")
    )

    main_window.service.add_task(Task("SQL"))

    main_window.show_calendar()

    main_window.calendar.setSelectedDate(QDate(2027, 5, 15))

    table = main_window.calendar_tasks_table

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Python"

def test_main_window_calendar_empty_date(main_window):

    main_window.service.add_task(
        Task("Python", deadline="2027-05-15")
    )

    main_window.show_calendar()

    main_window.calendar.setSelectedDate(QDate(2027, 5, 20))

    assert main_window.calendar_tasks_table.rowCount() == 0

def test_main_window_completed_tasks(main_window):

    main_window.service.add_task(Task("Python", status="Gotowe"))
    main_window.service.add_task(Task("Linux", status="W trakcie"))
    main_window.service.add_task(Task("SQL", status="Nowe"))
    main_window.service.add_task(Task("Bash", status="Gotowe"))

    main_window.show_completed()

    table = main_window.completed_table

    assert table.rowCount() == 2

    titles = [
        table.item(row, 0).text()
        for row in range(table.rowCount())
    ]

    assert set(titles) == {"Python", "Bash"}

def test_main_window_empty_completed_tasks(main_window):

    main_window.service.add_task(Task("Python", status="Nowe"))
    main_window.service.add_task(Task("Linux", status="W trakcie"))

    main_window.show_completed()

    assert main_window.completed_table.rowCount() == 0
    assert len(main_window.service.get_tasks()) == 2

@pytest.mark.parametrize("method_name", [
    "edit_task",
    "delete_task",
    "change_task_status",
    "change_task_priority"
])
def test_main_window_operation_without_tasks(
    main_window, method_name, monkeypatch
):
    warnings = []

    def fake_warning(*args, **kwargs):
        warnings.append(args)
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    method = getattr(main_window, method_name)

    method()

    assert len(warnings) == 1
    assert len(main_window.service.get_tasks()) == 0
    assert len(main_window.service.db.get_tasks()) == 0
    assert main_window.tasks_table.rowCount() == 0

@pytest.mark.parametrize("method_name", [
    "edit_task",
    "delete_task",
    "change_task_status",
    "change_task_priority"
])
def test_main_window_operation_without_selection(
    main_window, method_name, monkeypatch
):
    warnings = []

    def fake_warning(*args, **kwargs):
        warnings.append(args)
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    task = Task("Python", priority="Niski", status="Nowe")

    main_window.service.add_task(task)
    main_window.refresh_table()

    main_window.tasks_table.clearSelection()
    main_window.tasks_table.setCurrentCell(-1, -1)

    assert main_window.get_selected_task() is None

    method = getattr(main_window, method_name)

    method()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()

    assert len(warnings) == 1

    for task_list in (tasks, tasks_db):

        assert len(task_list) == 1
        assert task_list[0].title == "Python"
        assert task_list[0].get_priority() == "Niski"
        assert task_list[0].get_status() == "Nowe"

    assert main_window.tasks_table.rowCount() == 1

def test_main_window_task_without_deadline(main_window):

    main_window.service.add_task(Task("Python"))

    main_window.refresh_table()

    assert main_window.tasks_table.item(0, 3).text() == "-"

def test_main_window_overdue_deadline(main_window):

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        "Python",
        deadline=yesterday.isoformat()
    )

    main_window.service.add_task(task)
    main_window.refresh_table()

    item = main_window.tasks_table.item(0, 3)

    assert item.text() == f"{yesterday.strftime('%d.%m.%Y')} (Po terminie)"
    assert item.foreground().color().name() == "#dc2626"

def test_main_window_deadline_today(main_window):

    today = date.today()

    task = Task(
        "Python",
        deadline=today.isoformat()
    )

    main_window.service.add_task(task)
    main_window.refresh_table()

    item = main_window.tasks_table.item(0, 3)

    assert item.text() == today.strftime("%d.%m.%Y")

def test_main_window_completed_overdue_task(main_window):

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        "Python",
        status="Gotowe",
        deadline=yesterday.isoformat()
    )

    main_window.service.add_task(task)
    main_window.refresh_table()

    item = main_window.tasks_table.item(0, 3)

    assert item.text() == yesterday.strftime("%d.%m.%Y")

def test_main_window_add_task_database_error(main_window, monkeypatch):

    errors = []

    def fake_exec(dialog):
        dialog.name_input.setText("Python")
        return QDialog.DialogCode.Accepted

    def fake_add_task(task):
        raise sqlite3.OperationalError("Database is locked")

    def fake_show_error(message):
        errors.append(message)

    monkeypatch.setattr(TaskDialog, "exec", fake_exec)
    monkeypatch.setattr(main_window.service.db, "add_task", fake_add_task)
    monkeypatch.setattr(main_window, "show_error", fake_show_error)

    main_window.add_task()

    assert len(errors) == 1
    assert len(main_window.service.get_tasks()) == 0
    assert len(main_window.service.db.get_tasks()) == 0
    assert main_window.tasks_table.rowCount() == 0

def test_main_window_delete_task_database_error(main_window, monkeypatch):

    errors = []

    task = Task("Python")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_question(*args, **kwargs):
        return QMessageBox.StandardButton.Yes

    def fake_delete_task(task_id):
        raise sqlite3.OperationalError("Database is locked")

    def fake_show_error(message):
        errors.append(message)

    monkeypatch.setattr(QMessageBox, "question", fake_question)
    monkeypatch.setattr(main_window.service.db, "delete_task", fake_delete_task)
    monkeypatch.setattr(main_window, "show_error", fake_show_error)

    main_window.delete_task()

    assert len(errors) == 1
    assert len(main_window.service.get_tasks()) == 1
    assert len(main_window.service.db.get_tasks()) == 1
    assert main_window.tasks_table.rowCount() == 1
    assert main_window.tasks_table.item(0, 0).text() == "Python"

def test_main_window_edit_task_database_error(main_window, monkeypatch):

    errors = []

    task = Task(
        "Python",
        description="Stary opis",
        priority="Niski",
        status="Nowe"
    )

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_exec(dialog):
        dialog.name_input.setText("Linux")
        dialog.description_input.setPlainText("Nowy opis")
        dialog.priority_input.setCurrentText("Wysoki")

        return QDialog.DialogCode.Accepted

    def fake_update_task(task):
        raise sqlite3.OperationalError("Database is locked")

    monkeypatch.setattr(TaskDialog, "exec", fake_exec)
    monkeypatch.setattr(main_window.service.db, "update_task", fake_update_task)
    monkeypatch.setattr(main_window, "show_error", errors.append)

    main_window.edit_task()

    tasks = main_window.service.get_tasks()
    tasks_db = main_window.service.db.get_tasks()
    table = main_window.tasks_table

    assert len(errors) == 1

    for task_list in (tasks, tasks_db):

        assert len(task_list) == 1
        assert task_list[0].title == "Python"
        assert task_list[0].description == "Stary opis"
        assert task_list[0].get_priority() == "Niski"
        assert task_list[0].get_status() == "Nowe"

    assert table.rowCount() == 1
    assert table.item(0, 0).text() == "Python"
    assert table.item(0, 1).text() == "Niski"

def test_main_window_change_status_database_error(main_window, monkeypatch):

    errors = []

    task = Task("Python", status="Nowe")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_get_item(*args, **kwargs):
        return "Gotowe", True

    def fake_update_task(task):
        raise sqlite3.OperationalError("Database is locked")

    monkeypatch.setattr(QInputDialog, "getItem", fake_get_item)
    monkeypatch.setattr(main_window.service.db, "update_task", fake_update_task)
    monkeypatch.setattr(main_window, "show_error", errors.append)

    main_window.change_task_status()

    assert len(errors) == 1
    assert task.get_status() == "Nowe"
    assert main_window.service.db.get_tasks()[0].get_status() == "Nowe"
    assert main_window.tasks_table.item(0, 2).text() == "Nowe"

def test_main_window_change_priority_database_error(main_window, monkeypatch):

    errors = []

    task = Task("Python", priority="Niski")

    main_window.service.add_task(task)
    main_window.refresh_table()
    main_window.tasks_table.selectRow(0)

    def fake_get_item(*args, **kwargs):
        return "Wysoki", True

    def fake_update_task(task):
        raise sqlite3.OperationalError("Database is locked")

    monkeypatch.setattr(QInputDialog, "getItem", fake_get_item)
    monkeypatch.setattr(main_window.service.db, "update_task", fake_update_task)
    monkeypatch.setattr(main_window, "show_error", errors.append)

    main_window.change_task_priority()

    assert len(errors) == 1
    assert task.get_priority() == "Niski"
    assert main_window.service.db.get_tasks()[0].get_priority() == "Niski"
    assert main_window.tasks_table.item(0, 1).text() == "Niski"