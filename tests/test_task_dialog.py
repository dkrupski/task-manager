from PySide6.QtCore import QDate, QPoint, Qt
from PySide6.QtWidgets import QDialog, QMessageBox

from task import Task
from task_dialog import TaskDialog


def test_dialog_creation(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.show()

    assert dialog.isVisible()
    assert dialog.windowTitle() == "Dodaj zadanie"

def test_dialog_default_values(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    assert dialog.name_input.text() == ""
    assert dialog.description_input.toPlainText() == ""
    assert dialog.priority_input.currentText() == "Niski"
    assert dialog.deadline_checkbox.isChecked() is False
    assert dialog.deadline_input.isEnabled() is False

def test_dialog_text_input(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.show()

    qtbot.keyClicks(dialog.name_input, "Nauka Pythona")
    qtbot.keyClicks(dialog.description_input, "Testowanie aplikacji")

    assert dialog.name_input.text() == "Nauka Pythona"
    assert dialog.description_input.toPlainText() == "Testowanie aplikacji"

def test_dialog_priority_selection(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.priority_input.setCurrentText("Wysoki")

    assert dialog.priority_input.currentText() == "Wysoki"

def test_dialog_deadline_checkbox(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.show()

    assert dialog.deadline_input.isEnabled() is False

    qtbot.mouseClick(
        dialog.deadline_checkbox,
        Qt.MouseButton.LeftButton,
        pos=QPoint(10, dialog.deadline_checkbox.height() // 2)
    )

    assert dialog.deadline_checkbox.isChecked() is True
    assert dialog.deadline_input.isEnabled() is True

    qtbot.mouseClick(
        dialog.deadline_checkbox,
        Qt.MouseButton.LeftButton,
        pos=QPoint(10, dialog.deadline_checkbox.height() // 2)
    )

    assert dialog.deadline_checkbox.isChecked() is False
    assert dialog.deadline_input.isEnabled() is False

def test_dialog_deadline_selection(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.deadline_checkbox.setChecked(True)
    dialog.deadline_input.setDate(QDate(2027, 5, 15))

    assert dialog.deadline_input.date() == QDate(2027, 5, 15)
    assert dialog.deadline_input.date().toString("yyyy-MM-dd") == "2027-05-15"

def test_dialog_save(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.show()

    qtbot.keyClicks(dialog.name_input, "Nauka Pythona")
    qtbot.keyClicks(dialog.description_input, "Testowanie GUI")

    dialog.priority_input.setCurrentText("Wysoki")

    dialog.deadline_checkbox.setChecked(True)
    dialog.deadline_input.setDate(QDate(2027, 5, 15))

    qtbot.mouseClick(
        dialog.save_button,
        Qt.MouseButton.LeftButton
    )

    assert dialog.result() == QDialog.DialogCode.Accepted

    task = dialog.get_task()

    assert isinstance(task, Task)
    assert task.title == "Nauka Pythona"
    assert task.description == "Testowanie GUI"
    assert task.get_priority() == "Wysoki"
    assert task.get_status() == "Nowe"
    assert task.deadline == "2027-05-15"

def test_dialog_cancel(qtbot):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.show()

    qtbot.keyClicks(dialog.name_input, "Nauka Pythona")

    qtbot.mouseClick(
        dialog.cancel_button,
        Qt.MouseButton.LeftButton
    )

    assert dialog.result() == QDialog.DialogCode.Rejected
    assert dialog.isVisible() is False

def test_dialog_empty_title(qtbot, monkeypatch):

    dialog = TaskDialog()
    qtbot.addWidget(dialog)

    dialog.show()

    warnings = []

    def fake_warning(*args, **kwargs):
        warnings.append(args)
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    qtbot.mouseClick(
        dialog.save_button,
        Qt.MouseButton.LeftButton
    )

    assert len(warnings) == 1
    assert dialog.isVisible() is True
    assert dialog.result() != QDialog.DialogCode.Accepted

def test_dialog_load_task(qtbot):

    task = Task(
        title="Nauka Pythona",
        description="Testowanie aplikacji",
        priority="Wysoki",
        deadline="2027-05-15"
    )

    dialog = TaskDialog(task=task)
    qtbot.addWidget(dialog)

    assert dialog.name_input.text() == "Nauka Pythona"
    assert dialog.description_input.toPlainText() == "Testowanie aplikacji"
    assert dialog.priority_input.currentText() == "Wysoki"
    assert dialog.deadline_checkbox.isChecked() is True
    assert dialog.deadline_input.isEnabled() is True
    assert dialog.deadline_input.date() == QDate(2027, 5, 15)

def test_dialog_edit_task(qtbot):

    task = Task(
        title="Nauka Pythona",
        description="Stary opis",
        priority="Niski",
        deadline="2027-05-15"
    )

    dialog = TaskDialog(task=task)
    qtbot.addWidget(dialog)

    dialog.show()

    dialog.name_input.clear()
    qtbot.keyClicks(dialog.name_input, "Nauka Linuxa")

    dialog.description_input.clear()
    qtbot.keyClicks(dialog.description_input, "Nowy opis")

    dialog.priority_input.setCurrentText("Wysoki")
    dialog.deadline_checkbox.setChecked(False)

    qtbot.mouseClick(
        dialog.save_button,
        Qt.MouseButton.LeftButton
    )

    assert dialog.result() == QDialog.DialogCode.Accepted

    updated_task = dialog.get_task()

    assert updated_task.title == "Nauka Linuxa"
    assert updated_task.description == "Nowy opis"
    assert updated_task.get_priority() == "Wysoki"
    assert updated_task.deadline is None

    assert task.title == "Nauka Pythona"
    assert task.description == "Stary opis"
    assert task.get_priority() == "Niski"
    assert task.deadline == "2027-05-15"