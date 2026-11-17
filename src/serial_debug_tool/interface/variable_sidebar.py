from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QStyle,
    QStyleOptionViewItem,
)

ASSETS_DIR = Path(__file__).parent / "assets"
CHECKMARK_SVG = (ASSETS_DIR / "checkmark.svg").resolve().as_posix()


class VariableListWidget(QListWidget):
    """ListWidget where clicking on the item text also toggles the checkbox."""

    def mouseReleaseEvent(self, event):
        pos = event.position().toPoint()
        item = self.itemAt(pos)
        if item and event.button() == Qt.MouseButton.LeftButton:
            opt = QStyleOptionViewItem()
            opt.initFrom(self)
            opt.rect = self.visualItemRect(item)
            opt.features |= QStyleOptionViewItem.ViewItemFeature.HasCheckIndicator
            opt.checkState = item.checkState()
            ind_rect = self.style().subElementRect(
                QStyle.SubElement.SE_ItemViewItemCheckIndicator, opt, self
            )

            # If clicked anywhere outside the checkbox indicator box (e.g. on the text), toggle state
            if not ind_rect.contains(pos):
                new_state = (
                    Qt.CheckState.Unchecked
                    if item.checkState() == Qt.CheckState.Checked
                    else Qt.CheckState.Checked
                )
                item.setCheckState(new_state)

        super().mouseReleaseEvent(event)


class VariableSidebar(QWidget):
    """Sidebar for variable selection in Adwaita Dark style."""

    def __init__(self):
        super().__init__()

        self.setMinimumWidth(220)
        self.setMaximumWidth(290)

        self.setStyleSheet("""
            QWidget {
                background-color: #242424;
                color: #ffffff;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Header Title (Adwaita Section Caption)
        title = QLabel("VARIÁVEIS")
        title.setStyleSheet("""
            font-size: 11px;
            font-weight: 700;
            color: #9a9996;
            letter-spacing: 0.6px;
            padding-left: 4px;
        """)
        layout.addWidget(title)

        # Variable List (Boxed list card style with checkmark icon)
        self.variable_list = VariableListWidget()
        self.variable_list.setCursor(Qt.CursorShape.PointingHandCursor)
        self.variable_list.setStyleSheet(f"""
            QListWidget {{
                background-color: #2e2e2e;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 6px;
                outline: none;
            }}
            QListWidget::item {{
                padding: 8px 10px;
                border-radius: 6px;
                color: #ffffff;
                font-size: 13px;
                font-weight: 500;
                margin-bottom: 2px;
            }}
            QListWidget::item:hover {{
                background-color: rgba(255, 255, 255, 0.08);
            }}
            QListWidget::item:selected {{
                background-color: rgba(255, 255, 255, 0.14);
                color: #ffffff;
            }}
            QListWidget::indicator {{
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid rgba(255, 255, 255, 0.25);
                background-color: #383838;
                margin-right: 8px;
            }}
            QListWidget::indicator:hover {{
                border: 1px solid #3584e4;
            }}
            QListWidget::indicator:checked {{
                background-color: #3584e4;
                border: 1px solid #3584e4;
                image: url("{CHECKMARK_SVG}");
            }}
        """)
        layout.addWidget(self.variable_list)

        # Action Button (Adwaita Suggested Action)
        self.add_button = QPushButton("+ Criar plot")
        self.add_button.setFixedHeight(38)
        self.add_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_button.setStyleSheet("""
            QPushButton {
                background-color: #3584e4;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 600;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #4790e8;
            }
            QPushButton:pressed {
                background-color: #1c71d8;
                padding: 6px 16px;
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

    def deselect_all(self):
        """Unchecks all variables and clears list selection."""
        for i in range(self.variable_list.count()):
            item = self.variable_list.item(i)
            item.setCheckState(Qt.CheckState.Unchecked)
        self.variable_list.clearSelection()
