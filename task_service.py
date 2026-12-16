from datetime import date

from constants import (
    FILTER_ALL,
    PRIORITY_ORDER,
    STATUS_COMPLETED,
    STATUS_IN_PROGRESS,
    STATUS_NEW,
    STATUS_ORDER,
)
from database import Database
from task import Task


class TaskService():


    def __init__(self, db_name="tasks.db"):

        self.db = Database(db_name)
        self.tasks = self.db.get_tasks()

    def get_tasks(self):

        return self.tasks

    def close(self):

        self.db.close()

    def filter_tasks(self, search_text="", priority=FILTER_ALL, status=FILTER_ALL):

        search_text = search_text.strip().lower()

        filtered_tasks = []

        for task in self.tasks:

            matches_search = search_text in task.title.lower()

            matches_priority = priority == FILTER_ALL or task.get_priority() == priority

            matches_status = status == FILTER_ALL or task.get_status() == status

            if matches_search and matches_priority and matches_status:
                filtered_tasks.append(task)

        return filtered_tasks

    def sort_tasks(self, tasks, sort_by="Domyslnie"):

        if sort_by == "Nazwa A-Z":
            tasks = sorted(tasks, key=lambda task: task.title.lower())

        elif sort_by == "Nazwa Z-A":
            tasks = sorted(tasks, key=lambda task: task.title.lower(), reverse=True)

        elif sort_by == "Priorytet rosnaco":
            tasks = sorted(tasks, key=lambda task: PRIORITY_ORDER[task.get_priority()])

        elif sort_by == "Priorytet malejaco":
            tasks = sorted(tasks, key=lambda task: PRIORITY_ORDER[task.get_priority()], reverse=True)

        elif sort_by == "Status":
            tasks = sorted(tasks, key=lambda task: STATUS_ORDER[task.get_status()])

        elif sort_by in ["Termin rosnaco", "Termin malejaco"]:
                    
            with_deadlines = []
            without_deadlines = []

            for task in tasks:
                if task.deadline is None:
                    without_deadlines.append(task)
                else:
                    with_deadlines.append(task)

            if sort_by == "Termin rosnaco":
                with_deadlines = sorted(with_deadlines, key=lambda task: task.deadline)
            else:
                with_deadlines = sorted(with_deadlines, key=lambda task: task.deadline, reverse=True)

            tasks = with_deadlines + without_deadlines

        return tasks

    def get_task_statistics(self):

        total = len(self.tasks)

        active = 0

        completed = 0

        overdue = 0

        for task in self.tasks:
            if task.get_status() in [STATUS_NEW, STATUS_IN_PROGRESS]:
                active += 1
            else:
                completed += 1

            if task.is_overdue():
                overdue += 1

        return {
            "total": total,
            "active": active,
            "completed": completed,
            "overdue": overdue
        }

    def get_completion_percentage(self):

        statistics = self.get_task_statistics()
        total = statistics["total"]
        completed = statistics["completed"]

        if total == 0:
            return 0
        else:
            progress = round((completed / total) * 100)
            return progress

    def get_upcoming_tasks(self):

        tasks = []

        today = date.today()

        for task in self.tasks:
            if task.deadline is not None and task.get_status() != STATUS_COMPLETED:
                data = date.fromisoformat(task.deadline)
                if data >= today:
                    tasks.append(task)

        tasks = sorted(tasks, key=lambda task: task.deadline)

        return tasks[:3]

    def get_task_by_id(self, task_id):

        for task in self.tasks:
            if task.task_id == task_id:
                return task
            
        return None

    def add_task(self, task):

        task.task_id = self.db.add_task(task)
        self.tasks.append(task)

        return task

    def edit_task(self, task, updated_task):

        updated_task.task_id = task.task_id
        updated_task.change_status(task.get_status())

        self.db.update_task(updated_task)

        task.change_title(updated_task.title)
        task.description = updated_task.description
        task.change_priority(updated_task.get_priority())
        task.change_deadline(updated_task.deadline)

    def delete_task(self, task):

        self.db.delete_task(task.task_id)
        self.tasks.remove(task)

    def change_task_status(self, task, new_status):

        updated_task = Task(
            title=task.title,
            description=task.description,
            priority=task.get_priority(),
            status=new_status,
            deadline=task.deadline,
            task_id=task.task_id
        )

        self.db.update_task(updated_task)

        task.change_status(new_status)

    def change_task_priority(self, task, new_priority):

        updated_task = Task(
            title=task.title,
            description=task.description,
            priority=new_priority,
            status=task.get_status(),
            deadline=task.deadline,
            task_id=task.task_id
        )

        self.db.update_task(updated_task)

        task.change_priority(new_priority)

    def get_completed_tasks(self):

        completed_tasks = []

        for task in self.tasks:
            if task.get_status() == STATUS_COMPLETED:
                completed_tasks.append(task)

        return completed_tasks

    def get_tasks_for_date(self, selected_date):

        filtered_tasks = []

        for task in self.tasks:
            if task.deadline == selected_date:
                filtered_tasks.append(task)

        return filtered_tasks

    def get_deadline_dates(self):

        deadlines_items = set()

        for task in self.tasks:
            if task.deadline is not None:
                deadlines_items.add(task.deadline)

        return deadlines_items