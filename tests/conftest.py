import pytest

from database import Database
from task import Task


@pytest.fixture
def sample_task():
    return Task("Testowe zadanie")