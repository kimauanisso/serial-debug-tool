import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
)

MAX_POINTS = 1000


class PlotWidget(QFrame):
    """Plot container card in Adwaita Dark style."""

    # GNOME / Adwaita official palette colors (Level 3)
    COLORS = [
        "#3584e4",  # Blue 3
        "#33d17a",  # Green 3
        "#f6d32d",  # Yellow 3
        "#ff7800",  # Orange 3
        "#e01b24",  # Red 3
        "#9141ac",  # Purple 3
        "#26a1b6",  # Teal 3
    ]

    def __init__(self, variables, datastore, on_remove):
        super().__init__()

        self.datastore = datastore
        self.variables = list(variables)
        self.on_remove = on_remove
        self.curves = {}

        self.setObjectName("plotCard")
        self.setStyleSheet("""
            QFrame#plotCard {
                background-color: #2a2a2a;
                border: 1px solid rgba(255, 255, 255, 0.07);
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 14)
        layout.setSpacing(10)

        # Header
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(8)

        # Title showing plotted variables
        vars_text = ", ".join(self.variables)
        title = QLabel(f"Gráfico — {vars_text}")
        title.setStyleSheet("""
            font-size: 13px;
            font-weight: 700;
            color: #ffffff;
        """)
        header.addWidget(title)
        header.addStretch()

        # Remove button (destructive on hover)
        remove_button = QPushButton("✕")
        remove_button.setFixedSize(28, 28)
        remove_button.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_button.setToolTip("Remover este gráfico")
        remove_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08);
                color: #deddda;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c01c28;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #a51d2d;
            }
        """)
        remove_button.clicked.connect(self.remove)
        header.addWidget(remove_button)

        layout.addLayout(header)

        # Graph Canvas
        self.graph = pg.PlotWidget()
        self.graph.setBackground("#202020")
        self.graph.showGrid(x=True, y=True, alpha=0.15)
        self.graph.setLabel("bottom", "Tempo (s)")

        # Style axes
        for axis_name in ("bottom", "left"):
            axis = self.graph.getAxis(axis_name)
            axis.setPen(pg.mkPen("#5e5c64"))
            axis.setTextPen(pg.mkPen("#deddda"))

        legend = self.graph.addLegend()
        if legend is not None:
            legend.setLabelTextColor("#ffffff")

        layout.addWidget(self.graph)

        # Create curves
        for i, key in enumerate(self.variables):
            color = self.COLORS[i % len(self.COLORS)]
            self.curves[key] = self.graph.plot(
                name=key, pen=pg.mkPen(color, width=2)
            )

    def update_plot(self):
        for key, curve in self.curves.items():
            data = self.datastore.get_data(key)
            if not data:
                curve.setData([], [])
                continue

            data = data[-MAX_POINTS:]
            x = [point.timestamp for point in data]
            y = [point.value for point in data]

            curve.setData(x, y)

    def clear(self):
        for curve in self.curves.values():
            curve.setData([], [])

    def remove(self):
        self.on_remove(self)
