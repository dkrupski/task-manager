from datetime import date


class Task:

    def __init__(self, title, description="", priority="Niski", status="Nowe", deadline=None, task_id=None):
        self.title = title
        self.description = description
        self.__priority = "Niski"
        self.change_priority(priority)
        self.__status = "Nowe"
        self.change_status(status)
        self.deadline = deadline
        self.task_id = task_id

    def complete(self):
        self.change_status("Gotowe")

    def change_priority(self, new_priority):
        if new_priority in ["Niski", "Sredni", "Wysoki"]:
            self.__priority = new_priority
        else:
            print("Nieprawidlowy priorytet")

    def get_priority(self):
        return self.__priority

    def change_status(self, new_status):
        if new_status in ["Nowe", "W trakcie", "Gotowe"]:
            self.__status = new_status
        else:
            print("Nieprawidlowy status")

    def get_status(self):
        return self.__status

    def display_info(self):
        print(f"{self.title} | {self.description} | {self.__priority} | {self.__status} | {self.deadline}")

    def is_overdue(self):

        if self.deadline is None:
            return False
        elif self.get_status() == "Gotowe":
            return False
        
        formatted_date = date.fromisoformat(self.deadline)
        today = date.today()

        return formatted_date < today

if __name__ == "__main__":
    task2 = Task(priority="Wysoki", title="Nauka SQL")

    print(task2.get_priority())
    print(task2.get_status())

    task2.complete()

    print(task2.get_status())


