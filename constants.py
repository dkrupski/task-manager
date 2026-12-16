PRIORITY_LOW = "Niski"
PRIORITY_MEDIUM = "Sredni"
PRIORITY_HIGH = "Wysoki"
STATUS_NEW = "Nowe"
STATUS_IN_PROGRESS = "W trakcie"
STATUS_COMPLETED = "Gotowe"
FILTER_ALL = "Wszystkie"

PRIORITIES = (PRIORITY_LOW, PRIORITY_MEDIUM, PRIORITY_HIGH)
STATUSES = (STATUS_NEW, STATUS_IN_PROGRESS, STATUS_COMPLETED)

DEFAULT_PRIORITY = PRIORITY_LOW
DEFAULT_STATUS = STATUS_NEW

PRIORITY_COLORS = {
                PRIORITY_LOW: "#16a34a",
                PRIORITY_MEDIUM: "#d97706",
                PRIORITY_HIGH: "#dc2626"
                }
PRIORITY_ORDER = {
    priority: index
    for index, priority in enumerate(PRIORITIES, start=1)
}
STATUS_ORDER = {
    status: index
    for index, status in enumerate(STATUSES, start=1)
}
