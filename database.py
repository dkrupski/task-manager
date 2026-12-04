import sqlite3
from task import Task


class Database():

    def __init__(self, db_name="tasks.db"):

        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()

        self.create_table()

    def close(self):
        
        self.cursor.close()
        self.connection.close()

    def create_table(self):

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Niski',
                status TEXT NOT NULL DEFAULT 'Nowe',
                deadline TEXT
            );
        """)
        self.connection.commit()

    def add_task(self, task):

        self.cursor.execute("INSERT INTO tasks (title, description, priority, status, deadline) VALUES (?, ?, ?, ?, ?)",
                            (task.title, task.description, task.get_priority(), task.get_status(), task.deadline)
        )
        self.connection.commit()
        task_id = self.cursor.lastrowid

        return task_id


if __name__ == "__main__":
    db = Database()

    task = Task("Nauka SQLite", "Test metody add_task", "Wysoki", "W trakcie", "2026-12-10")

    

    task_id = db.add_task(task)

    print("Zadanie zapisane w bazie danych", task_id)
    db.close()



