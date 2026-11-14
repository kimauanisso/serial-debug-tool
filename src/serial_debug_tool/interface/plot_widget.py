import pyqtgraph as pg

from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
)


class PlotWidget(QFrame):
    COLORS = [
        "#22c55e",
        "#3b82f6",
        "#eab308",
        "#a855f7",
        "#ef4444",
        "#06b6d4",
        "#f97316",
    ]

    def __init__(self, variables, datastore, on_remove):
        super().__init__()

        self.datastore = datastore
        self.variables = list(variables)
        self.on_remove = on_remove

        self.curves = {}

        self.setStyleSheet("""
            PlotWidget {
                background-color: #20242b;
                border: 1px solid #343a46;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 12)

        # Header
        header = QHBoxLayout()

        title = QLabel("Plot")

        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: white;
        """)

        remove_button = QPushButton("✕")
        remove_button.setFixedSize(30, 26)

        remove_button.clicked.connect(self.remove)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(remove_button)

        layout.addLayout(header)

        # Graph
        self.graph = pg.PlotWidget()
        self.graph.setBackground("#20242b")

        self.graph.showGrid(x=True, y=True, alpha=0.25)

        self.graph.addLegend()
        self.graph.setLabel("bottom", "Time")

        layout.addWidget(self.graph)

        # Create curves
        for i, key in enumerate(self.variables):
            color = self.COLORS[i % len(self.COLORS)]

            self.curves[key] = self.graph.plot(name=key, pen=pg.mkPen(color, width=2))

    def update_plot(self):

        for key, curve in self.curves.items():
            data = self.datastore.get_data(key)

            if not data:
                continue

            x = []
            y = []

            for i, point in enumerate(data):
                if hasattr(point, "timestamp"):
                    x.append(point.timestamp)
                elif hasattr(point, "time"):
                    x.append(point.time)
                else:
                    x.append(i)

                if hasattr(point, "value"):
                    y.append(point.value)
                elif hasattr(point, "y"):
                    y.append(point.y)
                elif isinstance(point, (int, float)):
                    y.append(point)
                else:
                    continue

            if x and len(x) == len(y):
                curve.setData(x, y)

    def remove(self):
        self.on_remove(self)
