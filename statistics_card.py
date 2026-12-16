from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)
import qtawesome as qta

class StatisticsCard(QWidget):

    def __init__(self, title, value=0, color="#0f172a", icon_name=None):
        super().__init__()
        self.setObjectName("statisticsCard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.title_label = QLabel(title)

        self.icon_label = QLabel()

        if icon_name is not None:
            icon = qta.icon(icon_name, color=color)
            self.icon_label.setPixmap(icon.pixmap(24, 24))

        self.title_label.setObjectName("statisticsTitle")

        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("statisticsValue")
        self.value_label.setStyleSheet(f"color: {color};")

        self.header_layout = QHBoxLayout()
        self.header_layout.addWidget(self.title_label)
        self.header_layout.addStretch()
        self.header_layout.addWidget(self.icon_label)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.addLayout(self.header_layout)
        self.main_layout.addWidget(self.value_label)
        self.main_layout.setContentsMargins(20, 16, 20 ,16)
        self.main_layout.setSpacing(8)
        self.setMinimumHeight(120)

    def set_value(self, value):

        self.value_label.setText(str(value))
