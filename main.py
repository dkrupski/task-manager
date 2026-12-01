import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QLabel, QPushButton, QLineEdit, QVBoxLayout, QHBoxLayout


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)
        self.setup_ui()

    def add_task(self):

        text = self.search_input.text().strip()
        if text:
            self.subtitle_label.setText(f"Dodano zadanie: {text}")
            self.search_input.clear()
        else:
            self.subtitle_label.setText("Wpisz nazwe zadania!")

    def setup_ui(self):

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.sidebar_widget = QWidget()
        self.sidebar_widget.setFixedWidth(200)

        self.content_widget = QWidget()

        self.title_label = QLabel("Moje zadania")
        self.title_label.setStyleSheet("font-size: 28px; font-weight: bold")

        self.subtitle_label = QLabel("Zarzadzaj swoimi zadaniami")
        self.subtitle_label.setStyleSheet("font-size: 16px")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Szukaj zadania...")
        self.search_input.setFixedHeight(40)

        self.add_button = QPushButton("+ Dodaj zadanie")
        self.add_button.setFixedHeight(40)
        self.add_button.setFixedWidth(160)
        self.add_button.clicked.connect(self.add_task)

        self.desktop_button = QPushButton("Pulpit")

        self.tasks_button = QPushButton("Zadania")

        self.deadlines_button = QPushButton("Terminy")

        self.completed_button = QPushButton("Ukonczone")

        self.settings_button = QPushButton("Ustawienia")

        self.toolbar_layout = QHBoxLayout()
        self.toolbar_layout.addWidget(self.search_input)
        self.toolbar_layout.addWidget(self.add_button)

        self.sidebar_layout = QVBoxLayout(self.sidebar_widget)
        self.sidebar_layout.addWidget(self.desktop_button)
        self.sidebar_layout.addWidget(self.tasks_button)
        self.sidebar_layout.addWidget(self.deadlines_button)
        self.sidebar_layout.addWidget(self.completed_button)
        self.sidebar_layout.addWidget(self.settings_button)
        self.sidebar_layout.addStretch()

        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.addWidget(self.title_label)
        self.content_layout.addWidget(self.subtitle_label)
        self.content_layout.addLayout(self.toolbar_layout)
        self.content_layout.addStretch()

        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(30, 20, 30 ,20)
        self.main_layout.setSpacing(15)
        self.main_layout.addWidget(self.sidebar_widget)
        self.main_layout.addWidget(self.content_widget)




if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

