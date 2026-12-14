from datetime import date


class Task:

    def __init__(self, title, description="", priority="Niski", status="Nowe", deadline=None, task_id=None):

        self.change_title(title)
        self.description = description
        self.__priority = "Niski"
        self.change_priority(priority)
        self.__status = "Nowe"
        self.change_status(status)
        self.change_deadline(deadline)
        self.task_id = task_id

    def complete(self):

        self.change_status("Gotowe")

    def change_priority(self, new_priority):

        if new_priority not in ["Niski", "Sredni", "Wysoki"]:

            raise ValueError("Nieprawidlowy priorytet")

        self.__priority = new_priority

    def get_priority(self):

        return self.__priority

    def change_status(self, new_status):

        if new_status not in ["Nowe", "W trakcie", "Gotowe"]:

            raise ValueError("Nieprawidlowy status")

        self.__status = new_status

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

    def change_title(self, new_title):

        new_title = new_title.strip()

        if not new_title:

            raise ValueError("Nazwa zadania nie moze byc pusta")

        self.title = new_title

    def change_deadline(self, new_deadline):

        if new_deadline is None:
            self.deadline = None
            return 

        try:
            parsed_date = date.fromisoformat(new_deadline)

            if parsed_date.isoformat() != new_deadline:
                raise ValueError()
            
        except (ValueError, TypeError):
            raise ValueError("Nieprawidlowy termin wykonania")

        self.deadline = new_deadline

if __name__ == "__main__":
    task2 = Task(priority="Wysoki", title="Nauka SQL")

    print(task2.get_priority())
    print(task2.get_status())

    task2.complete()

    print(task2.get_status())


