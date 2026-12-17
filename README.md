# Task Manager

A desktop task management application built with Python, PySide6 and SQLite.

The application provides a graphical interface for organizing tasks,
managing priorities, tracking deadlines and monitoring progress.

This project demonstrates object-oriented programming, database
integration, GUI development, application architecture, error handling
and automated testing.

## Features

- Create, edit and delete tasks
- Manage task priorities and statuses
- Set optional deadlines
- Search tasks by name
- Filter tasks by priority and status
- Sort tasks by name, priority, status and deadline
- Dashboard with task statistics and completion progress
- Upcoming deadlines overview
- Calendar view with highlighted deadlines
- Overdue task indicators
- Completed tasks overview
- Persistent data storage using SQLite
- Input validation and error handling
- Application logging
- Automated unit, integration and GUI tests

## Technologies

- Python
- PySide6 - graphical user interface
- SQLite - database
- QtAwesome - interface icons
- QSS - interface styling
- pytest - automated testing
- pytest-qt - GUI testing
- Git and GitHub - version control

## Application Architecture

The application separates the graphical interface, business logic,
data models and database operations into independent modules.

- Presentation layer - PySide6 widgets and dialogs
- Business logic layer - TaskService
- Data model - Task
- Data access layer - Database
- Configuration - shared constants and application styles
- Testing layer - automated unit, integration and GUI tests

This separation improves maintainability, testability and code readability.

## Project Structure

```text
task_manager/
├── main.py                 # Application entry point and main window
├── task.py                 # Task data model
├── task_service.py         # Business logic
├── database.py             # SQLite database operations
├── task_dialog.py          # Task creation and editing dialog
├── statistics_card.py      # Reusable dashboard component
├── constants.py            # Shared application constants
├── styles.qss              # GUI stylesheet
├── requirements.txt       # Application dependencies
├── requirements-dev.txt   # Development dependencies
├── pytest.ini              # Test configuration
├── README.md               # Project documentation
├── .gitignore              # Git exclusion rules
└── tests/
    ├── conftest.py
    ├── test_task.py
    ├── test_database.py
    ├── test_task_service.py
    ├── test_task_dialog.py
    └── test_main_window.py
```

## Installation

### Prerequisites

- Python 3.14
- Git

### Clone the repository

```bash
git clone https://github.com/dkrupski/task-manager.git
cd task-manager
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the virtual environment

Linux:

```bash
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
```

The SQLite database and application log file are created automatically
when the application is launched.

No additional database configuration is required.

## Testing

The project includes automated unit, integration and GUI tests
implemented using pytest and pytest-qt.

### Test Coverage

- Task creation and input validation
- Priority, status and deadline validation
- SQLite CRUD operations
- Database persistence and isolation
- Business logic and task management
- Searching, filtering and sorting
- Dashboard statistics
- Calendar functionality
- GUI interactions and dialogs
- Edge cases
- Database error handling
- Data consistency after failed operations

### Install development dependencies

```bash
pip install -r requirements-dev.txt
```

### Run all tests

```bash
python -m pytest -v
```

### Test Suite

| Test module | Tests |
|---|---:|
| test_task.py | 53 |
| test_database.py | 7 |
| test_task_service.py | 31 |
| test_task_dialog.py | 11 |
| test_main_window.py | 59 |
| **Total** | **161** |

Database tests use isolated SQLite databases to prevent
modification of application data.