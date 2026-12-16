from datetime import date, timedelta
import pytest

from task import Task
from task_service import TaskService


@pytest.fixture
def task_service():
    task = TaskService(":memory:")

    yield task

    task.close()

def test_empty_service(task_service):

    assert not task_service.get_tasks()

def test_add_task(task_service, sample_task):

    task_service.add_task(sample_task)

    tasks = task_service.get_tasks()
    db_tasks = task_service.db.get_tasks()

    assert len(tasks) == 1
    assert tasks[0].title == "Testowe zadanie"
    assert tasks[0].task_id == 1
    assert len(db_tasks) == 1
    assert db_tasks[0].task_id == sample_task.task_id

def test_get_task_by_id(task_service):

    task_1 = Task("Test1")
    task_2 = Task("Test2")

    task_service.add_task(task_1)
    task_service.add_task(task_2)

    found_task = task_service.get_task_by_id(task_2.task_id)

    assert found_task is not None
    assert found_task.title== "Test2"
    assert found_task.task_id == 2

def test_get_nonexistent_task(task_service, sample_task):

    task_service.add_task(sample_task)

    found_task = task_service.get_task_by_id(999)

    assert found_task is None

def test_edit_task(task_service, sample_task):

    task_service.add_task(sample_task)

    task_id = sample_task.task_id

    updated_task = Task(
        title="Zmienione zadanie",
        description="Nowy opis",
        priority="Wysoki",
        deadline="2027-04-15",
        status="Nowe"
        )

    task_service.edit_task(sample_task, updated_task)

    tasks = task_service.get_tasks()
    tasks_db = task_service.db.get_tasks()

    for task_list in (tasks, tasks_db):

        assert len(task_list) == 1
        assert task_list[0].title == "Zmienione zadanie"
        assert task_list[0].description == "Nowy opis"
        assert task_list[0].get_priority() == "Wysoki"
        assert task_list[0].get_status() == "Nowe"
        assert task_list[0].deadline == "2027-04-15"
        assert task_list[0].task_id == task_id

def test_delete_task(task_service, sample_task):

    task_service.add_task(sample_task)
    task_service.delete_task(sample_task)

    assert not task_service.get_tasks()
    assert not task_service.db.get_tasks()

def test_change_task_priority(task_service, sample_task):

    task_service.add_task(sample_task)

    task_service.change_task_priority(sample_task, "Wysoki")

    tasks = task_service.get_tasks()
    tasks_db = task_service.db.get_tasks()

    assert tasks[0].get_priority() == "Wysoki"
    assert tasks_db[0].get_priority() == "Wysoki"

def test_change_task_status(task_service, sample_task):

    task_service.add_task(sample_task)

    task_service.change_task_status(sample_task, "Gotowe")

    tasks = task_service.get_tasks()
    tasks_db = task_service.db.get_tasks()

    assert tasks[0].get_status() == "Gotowe"
    assert tasks_db[0].get_status() == "Gotowe"

def test_search_tasks(task_service):

    task_1 = Task("Test 1")
    task_2 = Task("Test 2")
    task_3 = Task("trzeci")

    task_service.add_task(task_1)
    task_service.add_task(task_2)
    task_service.add_task(task_3)

    filtered_tasks = task_service.filter_tasks(search_text="  TEST   ")

    assert len(filtered_tasks) == 2
    assert filtered_tasks[0].title == "Test 1"
    assert filtered_tasks[1].title == "Test 2"

def test_filter_by_priority(task_service):

    task_1 = Task("Test 1", priority="Wysoki")
    task_2 = Task("Test 2", priority="Niski")
    task_3 = Task("Test 3", priority="Wysoki")

    task_service.add_task(task_1)
    task_service.add_task(task_2)
    task_service.add_task(task_3)

    filtered_tasks = task_service.filter_tasks(priority="Wysoki")

    assert len(filtered_tasks) == 2
    assert filtered_tasks[0].title == "Test 1"
    assert filtered_tasks[1].title == "Test 3"

    for task in filtered_tasks:
        assert task.get_priority() == "Wysoki"

def test_filter_by_status(task_service):

    task_1 = Task("Test 1", status="Gotowe")
    task_2 = Task("Test 2", status="W trakcie")
    task_3 = Task("Test 3", status="Gotowe")

    task_service.add_task(task_1)
    task_service.add_task(task_2)
    task_service.add_task(task_3)

    filtered_tasks = task_service.filter_tasks(status="Gotowe")

    assert len(filtered_tasks) == 2
    assert filtered_tasks[0].title == "Test 1"
    assert filtered_tasks[1].title == "Test 3"

    for task in filtered_tasks:
        assert task.get_status() == "Gotowe"

def test_combined_filters(task_service):

    task_1 = Task("Nauka Pythona", priority="Wysoki", status="Nowe")
    task_2 = Task("Nauka Linuxa", priority="Wysoki", status="Gotowe")
    task_3 = Task("Nauka SQL", priority="Niski", status="Nowe")
    task_4 = Task("Zakupy", priority="Wysoki", status="Nowe")
    task_5 = Task("Nauka Bash", priority="Wysoki", status="Nowe")

    task_service.add_task(task_1)
    task_service.add_task(task_2)
    task_service.add_task(task_3)
    task_service.add_task(task_4)
    task_service.add_task(task_5)

    filtered_tasks = task_service.filter_tasks(
        search_text="NAUKA",
        priority="Wysoki",
        status="Nowe"
    )

    assert len(filtered_tasks) == 2
    assert filtered_tasks[0].title == "Nauka Pythona"
    assert filtered_tasks[1].title == "Nauka Bash"

    for task in filtered_tasks:
        assert "nauka" in task.title.lower()
        assert task.get_priority() == "Wysoki"
        assert task.get_status() == "Nowe"


def test_sort_title_ascending(task_service):

    task_service.add_task(Task("Zadanie"))
    task_service.add_task(Task("backup"))
    task_service.add_task(Task("Archiwum"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(tasks, sort_by="Nazwa A-Z")

    assert len(sorted_tasks) == 3
    assert sorted_tasks[0].title == "Archiwum"
    assert sorted_tasks[1].title == "backup"
    assert sorted_tasks[2].title == "Zadanie"

def test_sort_title_descending(task_service):

    task_service.add_task(Task("Zadanie"))
    task_service.add_task(Task("backup"))
    task_service.add_task(Task("Archiwum"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(tasks, sort_by="Nazwa Z-A")

    assert len(sorted_tasks) == 3
    assert sorted_tasks[0].title == "Zadanie"
    assert sorted_tasks[1].title == "backup"
    assert sorted_tasks[2].title == "Archiwum"

def test_sort_priority_ascending(task_service):

    task_service.add_task(Task("Test 1", priority="Wysoki"))
    task_service.add_task(Task("Test 2", priority="Niski"))
    task_service.add_task(Task("Test 3", priority="Sredni"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(
        tasks, sort_by="Priorytet rosnaco"
    )

    assert len(sorted_tasks) == 3
    assert sorted_tasks[0].get_priority() == "Niski"
    assert sorted_tasks[1].get_priority() == "Sredni"
    assert sorted_tasks[2].get_priority() == "Wysoki"
def test_sort_priority_descending(task_service):

    task_service.add_task(Task("Test 1", priority="Wysoki"))
    task_service.add_task(Task("Test 2", priority="Niski"))
    task_service.add_task(Task("Test 3", priority="Sredni"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(
        tasks, sort_by="Priorytet malejaco"
    )

    assert len(sorted_tasks) == 3
    assert sorted_tasks[0].get_priority() == "Wysoki"
    assert sorted_tasks[1].get_priority() == "Sredni"
    assert sorted_tasks[2].get_priority() == "Niski"


def test_sort_status(task_service):

    task_service.add_task(Task("Test 1", status="Gotowe"))
    task_service.add_task(Task("Test 2", status="Nowe"))
    task_service.add_task(Task("Test 3", status="W trakcie"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(tasks, sort_by="Status")

    assert len(sorted_tasks) == 3
    assert sorted_tasks[0].get_status() == "Nowe"
    assert sorted_tasks[1].get_status() == "W trakcie"
    assert sorted_tasks[2].get_status() == "Gotowe"


def test_sort_deadline_ascending(task_service):

    task_service.add_task(Task("Test 1", deadline="2027-03-15"))
    task_service.add_task(Task("Test 2", deadline=None))
    task_service.add_task(Task("Test 3", deadline="2027-01-15"))
    task_service.add_task(Task("Test 4", deadline="2027-02-15"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(
        tasks, sort_by="Termin rosnaco"
    )

    assert len(sorted_tasks) == 4
    assert sorted_tasks[0].deadline == "2027-01-15"
    assert sorted_tasks[1].deadline == "2027-02-15"
    assert sorted_tasks[2].deadline == "2027-03-15"
    assert sorted_tasks[3].deadline is None

def test_sort_deadline_descending(task_service):

    task_service.add_task(Task("Test 1", deadline="2027-03-15"))
    task_service.add_task(Task("Test 2", deadline=None))
    task_service.add_task(Task("Test 3", deadline="2027-01-15"))
    task_service.add_task(Task("Test 4", deadline="2027-02-15"))

    tasks = task_service.get_tasks()

    sorted_tasks = task_service.sort_tasks(
        tasks, sort_by="Termin malejaco"
    )

    assert len(sorted_tasks) == 4
    assert sorted_tasks[0].deadline == "2027-03-15"
    assert sorted_tasks[1].deadline == "2027-02-15"
    assert sorted_tasks[2].deadline == "2027-01-15"
    assert sorted_tasks[3].deadline is None

def test_empty_statistics(task_service):

    statistics = task_service.get_task_statistics()

    assert statistics == {
        "total": 0,
        "active": 0,
        "completed": 0,
        "overdue": 0
    }

def test_task_statistics(task_service):

    yesterday = (date.today() - timedelta(days=1)).isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    task_service.add_task(Task("Test 1", status="Nowe"))
    task_service.add_task(Task("Test 2", status="W trakcie", deadline=yesterday))
    task_service.add_task(Task("Test 3", status="Gotowe"))
    task_service.add_task(Task("Test 4", status="Nowe", deadline=tomorrow))
    task_service.add_task(Task("Test 5", status="Gotowe", deadline=yesterday))

    statistics = task_service.get_task_statistics()

    assert statistics == {
        "total": 5,
        "active": 3,
        "completed": 2,
        "overdue": 1
    }

def test_empty_completion_percentage(task_service):

    percentage = task_service.get_completion_percentage()

    assert percentage == 0

def test_completion_percentage(task_service):

    task_service.add_task(Task("Test 1", status="Gotowe"))
    task_service.add_task(Task("Test 2", status="Gotowe"))
    task_service.add_task(Task("Test 3", status="Nowe"))

    percentage = task_service.get_completion_percentage()

    assert percentage == 67

def test_full_completion_percentage(task_service):

    task_service.add_task(Task("Test 1", status="Gotowe"))
    task_service.add_task(Task("Test 2", status="Gotowe"))
    task_service.add_task(Task("Test 3", status="Gotowe"))

    percentage = task_service.get_completion_percentage()

    assert percentage == 100

def test_get_tasks_for_date(task_service):

    task_service.add_task(Task("Test 1", deadline="2027-01-15"))
    task_service.add_task(Task("Test 2", deadline="2027-02-15"))
    task_service.add_task(Task("Test 3", deadline="2027-01-15"))
    task_service.add_task(Task("Test 4"))

    tasks = task_service.get_tasks_for_date("2027-01-15")

    assert len(tasks) == 2
    assert tasks[0].title == "Test 1"
    assert tasks[1].title == "Test 3"

    for task in tasks:
        assert task.deadline == "2027-01-15"

def test_get_tasks_for_empty_date(task_service):

    task_service.add_task(Task("Test 1", deadline="2027-01-15"))

    tasks = task_service.get_tasks_for_date("2027-02-15")

    assert not tasks

def test_get_deadline_dates(task_service):

    task_service.add_task(Task("Test 1", deadline="2027-01-15"))
    task_service.add_task(Task("Test 2", deadline="2027-02-15"))
    task_service.add_task(Task("Test 3", deadline="2027-01-15"))
    task_service.add_task(Task("Test 4"))

    deadlines = task_service.get_deadline_dates()

    assert deadlines == {"2027-01-15", "2027-02-15"}

def test_empty_deadline_dates(task_service):

    task_service.add_task(Task("Test 1"))
    task_service.add_task(Task("Test 2"))

    deadlines = task_service.get_deadline_dates()

    assert deadlines == set()

def test_get_upcoming_tasks(task_service):

    today = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    next_week = (date.today() + timedelta(days=7)).isoformat()

    task_service.add_task(Task("Test 1", deadline=next_week))
    task_service.add_task(Task("Test 2", deadline=yesterday))
    task_service.add_task(Task("Test 3", deadline=tomorrow))
    task_service.add_task(Task("Test 4", deadline=today))
    task_service.add_task(Task("Test 5"))
    task_service.add_task(
        Task("Test 6", deadline=tomorrow, status="Gotowe")
    )

    tasks = task_service.get_upcoming_tasks()

    assert len(tasks) == 3
    assert tasks[0].title == "Test 4"
    assert tasks[1].title == "Test 3"
    assert tasks[2].title == "Test 1"

def test_upcoming_tasks_limit(task_service):

    for i in range(5, 0, -1):

        deadline = (date.today() + timedelta(days=i)).isoformat()

        task_service.add_task(
            Task(f"Test {i}", deadline=deadline)
        )

    tasks = task_service.get_upcoming_tasks()

    assert len(tasks) == 3
    assert tasks[0].title == "Test 1"
    assert tasks[1].title == "Test 2"
    assert tasks[2].title == "Test 3"

def test_empty_upcoming_tasks(task_service):

    tasks = task_service.get_upcoming_tasks()

    assert not tasks