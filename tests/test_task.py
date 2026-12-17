from datetime import (
    date,
    timedelta,
)
import pytest

from task import Task


TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()
TOMORROW = (date.today() + timedelta(days=1)).isoformat()

@pytest.mark.parametrize(
    "priority",
    [
        "Niski",
        "Sredni",
        "Wysoki"
    ]
)
def test_valid_priorities(sample_task, priority):

    sample_task.change_priority(priority)

    assert sample_task.get_priority() == priority

def test_create_task():

    task = Task(
        title="Python",
        description="Testowanie aplikacji",
        priority="Wysoki",
        status="W trakcie",
        deadline="2027-01-15",
        task_id=1
        )

    assert task.title == "Python"
    assert task.description == "Testowanie aplikacji"
    assert task.get_priority() == "Wysoki"
    assert task.get_status() == "W trakcie"
    assert task.deadline == "2027-01-15"
    assert task.task_id == 1

def test_default_values():

    task = Task("Python_2")

    assert task.title == "Python_2"
    assert task.description == ""
    assert task.get_priority() == "Niski"
    assert task.get_status() == "Nowe"
    assert task.deadline is None
    assert task.task_id is None

def test_complete_task(sample_task):

    sample_task.complete()

    assert sample_task.get_status() == "Gotowe"

def test_empty_title():

    with pytest.raises(ValueError):
        task = Task("")

def test_remove_deadline():

    task = Task("test_remove_deadline", deadline="2027-02-15")

    task.change_deadline(None)

    assert task.deadline is None

def test_task_without_deadline():

    task = Task("test_overdue")

    assert task.is_overdue() is False

@pytest.mark.parametrize(
    "priority",
    [
        "Pilny",
        "Bardzo wysoki",
        "",
        "wysoki",
        None
    ]
)
def test_invalid_priorities(sample_task, priority):

    with pytest.raises(ValueError):
        sample_task.change_priority(priority)

@pytest.mark.parametrize(
    "status",
    [
        "Nowe",
        "W trakcie",
        "Gotowe"
    ]
)
def test_valid_statuses(sample_task, status):

    sample_task.change_status(status)

    assert sample_task.get_status() == status

@pytest.mark.parametrize(
    "status",
    [
        "Anulowane",
        "Zakonczone",
        "",
        "gotowe",
        None
    ]
)
def test_invalid_statuses(sample_task, status):

    with pytest.raises(ValueError):
        sample_task.change_status(status)

@pytest.mark.parametrize(
    "deadline",
    [
        "2027-01-15",
        "2027-12-31",
        "2028-02-29",
        None
    ]
)
def test_valid_deadlines(sample_task, deadline):

    sample_task.change_deadline(deadline)

    assert sample_task.deadline == deadline

@pytest.mark.parametrize(
    "deadline",
    [
        "15.02.2027",
        "2027-02-30",
        "2027-02-29",
        "2027-13-01",
        "2027-00-15",
        "2027-1-5",
        "",
        "jutro",
        123
    ]
)
def test_invalid_deadlines(sample_task, deadline):

    with pytest.raises(ValueError):
        sample_task.change_deadline(deadline)

@pytest.mark.parametrize(
    "deadline, status, expected",
    [
        (YESTERDAY, "Nowe", True),
        (TOMORROW, "Nowe", False),
        (TODAY, "Nowe", False),
        (None, "Nowe", False),
        (YESTERDAY, "Gotowe", False)
    ]
)
def test_is_overdue(deadline, status, expected):

    task = Task(
        "Testowe zadanie",
        deadline=deadline,
        status=status
    )

    assert task.is_overdue() is expected

@pytest.mark.parametrize("title", [
    " ",
    "     ",
    "\t",
    "\n",
    " \t\n "
])
def test_task_whitespace_title(title):

    with pytest.raises(ValueError):
        Task(title)

def test_task_title_strip():

    task = Task("   Nauka Pythona   ")

    assert task.title == "Nauka Pythona"

@pytest.mark.parametrize("title", [
    "Zażółć gęślą jaźń",
    "Nauka C++",
    "Python & SQL",
    "Zadanie #123",
    "Naprawa pliku (test.py)",
    "SELECT * FROM tasks;"
])
def test_task_special_characters(title):

    task = Task(title)

    assert task.title == title

def test_task_long_title():

    title = "A" * 10000

    task = Task(title)

    assert task.title == title
    assert len(task.title) == 10000