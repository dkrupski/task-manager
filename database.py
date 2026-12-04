import sqlite3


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


if __name__ == "__main__":
    db = Database()
    db.cursor.execute("PRAGMA table_info(tasks)")
    result = db.cursor.fetchall()

    for row in result:
        print(row)

    db.close()



