import sqlite3


class Database():

    def __init__(self, db_name="tasks.db"):

        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()

    def close(self):
        
        self.cursor.close()
        self.connection.close()


if __name__ == "__main__":
    db = Database()
    db.cursor.execute("SELECT 20 * 5")
    result = db.cursor.fetchone()
    print(result[0])
    db.close()
