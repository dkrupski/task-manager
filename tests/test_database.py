import pytest

from database import Database
from task import Task


@pytest.fixture
def database():
    db = Database(":memory:")

    yield db

    db.close()


def test_empty_database(database):

    assert not database.get_tasks()

def test_add_task(database, sample_task):

    task_id = database.add_task(sample_task)

    tasks = database.get_tasks()

    assert task_id == 1
    assert len(tasks) == 1
    assert tasks[0].title == "Testowe zadanie"
    assert tasks[0].task_id == task_id
    assert tasks[0].get_priority() == "Niski"
    assert tasks[0].get_status() == "Nowe"

def test_get_multiple_tasks(database):

    task_1 = Task("Test1", priority="Wysoki", status="W trakcie")
    task_2 = Task("Test2", priority="Sredni", status="Nowe")
    task_3 = Task("Test3", priority="Niski", status="Gotowe")

    database.add_task(task_1)
    database.add_task(task_2)
    database.add_task(task_3)

    tasks = database.get_tasks()

    titles = [task.title for task in tasks]
    ids = [task.task_id for task in tasks]

    assert len(tasks) == 3
    assert set(titles) == {"Test1", "Test2", "Test3"}
    assert len(set(ids)) == len(ids)

def test_update_task(database, sample_task):

    sample_task.task_id = database.add_task(sample_task)

    sample_task.change_title("Zaktualizowane zadanie")
    sample_task.description = "Nowy opis"
    sample_task.change_priority("Wysoki")
    sample_task.change_status("W trakcie")
    sample_task.change_deadline("2027-03-15")

    database.update_task(sample_task)

    tasks = database.get_tasks()

    assert len(tasks) == 1
    assert tasks[0].title == "Zaktualizowane zadanie"
    assert tasks[0].task_id == sample_task.task_id
    assert tasks[0].get_priority() == "Wysoki"
    assert tasks[0].get_status() == "W trakcie"
    assert tasks[0].deadline == "2027-03-15"
    assert tasks[0].description == "Nowy opis"

def test_delete_task(database):

    task_1 = Task("Test1")
    task_2 = Task("Test2")

    task_id_1 = database.add_task(task_1)
    task_id_2 = database.add_task(task_2)

    tasks = database.get_tasks()

    assert len(tasks) == 2

    database.delete_task(task_id_1)

    tasks = database.get_tasks()

    assert len(tasks) == 1
    assert tasks[0].title == "Test2"
    assert tasks[0].task_id == task_id_2

def test_database_persistence(tmp_path, sample_task):

    db_path = tmp_path / "test.db"

    db = Database(db_path)

    sample_task.task_id = db.add_task(sample_task)

    db.close()

    db_2 = Database(db_path)

    tasks = db_2.get_tasks()

    db_2.close()

    assert db_path.exists()
    assert len(tasks) == 1
    assert tasks[0].title == "Testowe zadanie"
    assert tasks[0].task_id == sample_task.task_id
    assert tasks[0].get_priority() == "Niski"
    assert tasks[0].get_status() == "Nowe"

def test_database_isolation(database, sample_task):

    database.add_task(sample_task)

    db_2 = Database(":memory:")

    tasks_1 = database.get_tasks()
    tasks_2 = db_2.get_tasks()

    db_2.close()

    assert len(tasks_1) == 1
    assert tasks_1[0].title == "Testowe zadanie"
    assert len(tasks_2) == 0