import sys
from PySide6.QtWidgets import QApplication, QMainWindow


app = QApplication(sys.argv)


window = QMainWindow()
window.setWindowTitle("Task Manager")
window.resize(1000, 600)
window.show()

sys.exit(app.exec())

