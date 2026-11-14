from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
)


class VariableSidebar(QWidget):
    def __init__(self):
        super().__init__()

        self.setMinimumWidth(210)
        self.setMaximumWidth(280)

        layout = QVBoxLayout(self)

        title = QLabel("VARIABLES")
        title.setStyleSheet("""
            font-size: 13px;
            font-weight: bold;
            color: #9ca3af;
        """)

        layout.addWidget(title)

        self.variable_list = QListWidget()

        self.variable_list.setStyleSheet("""
            QListWidget {
                background: #20242b;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 5px;
            }

            QListWidget::item {
                padding: 7px;
            }

            QListWidget::item:selected {
                background: #374151;
            }
        """)

        layout.addWidget(self.variable_list)

        self.add_button = QPushButton("+ Criar plot")
        self.add_button.setMinimumHeight(38)

        self.add_button.setStyleSheet("""
            QPushButton {
                background: #2563eb;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #1d4ed8;
            }
        """)

        layout.addWidget(self.add_button)

    def update_variables(self, variables):

        current = {
            self.variable_list.item(i).text() for i in range(self.variable_list.count())
        }

        for variable in variables:
            if variable in current:
                continue

            item = QListWidgetItem(variable)

            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)

            item.setCheckState(Qt.CheckState.Unchecked)

            self.variable_list.addItem(item)

    def get_selected_variables(self):

        selected = []

        for i in range(self.variable_list.count()):
            item = self.variable_list.item(i)

            if item.checkState() == Qt.CheckState.Checked:
                selected.append(item.text())

        return selected
