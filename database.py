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

        try:
            self.cursor.execute("INSERT INTO tasks (title, description, priority, status, deadline) VALUES (?, ?, ?, ?, ?)",
                                (task.title, task.description, task.get_priority(), task.get_status(), task.deadline)
            )
            self.connection.commit()
            task_id = self.cursor.lastrowid

            return task_id

        except sqlite3.Error:
            self.connection.rollback()
            raise

    def get_tasks(self):

        self.cursor.execute("SELECT * FROM tasks")
        results = self.cursor.fetchall()

        tasks = []

        for row in results:
            task = Task(
                task_id=row[0],
                title=row[1],
                description=row[2],
                priority=row[3],
                status=row[4],
                deadline=row[5]
            )
            tasks.append(task)

        return tasks

    def update_task(self, task):

        try:
            self.cursor.execute("""
                UPDATE tasks
                SET title=?,
                    description=?,
                    priority=?,
                    status=?,
                    deadline=?
                WHERE id=?;
                """,
                (task.title, task.description, task.get_priority(), task.get_status(), task.deadline, task.task_id)
                )
            
            self.connection.commit()

        except sqlite3.Error:
            self.connection.rollback()
            raise

    def delete_task(self, task_id):

        try:
            self.cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            self.connection.commit()

        except sqlite3.Error:
            self.connection.rollback()
            raise

if __name__ == "__main__":
    db = Database(":memory:")

    task = Task(title="Zadanie testowe")
    task.task_id = db.add_task(task)

    task.title = "Zadanie po edycji"
    task.change_priority("Wysoki")

    db.update_task(task)

    tasks = db.get_tasks()

    for saved_task in tasks:
        print(f"{saved_task.task_id} | {saved_task.title} | {saved_task.get_priority()}")

    db.delete_task(task.task_id)
    tasks = db.get_tasks()

    print(f"Liczba zadan po usunieciu: {len(tasks)}")

    db.close()



