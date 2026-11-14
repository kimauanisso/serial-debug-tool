from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QScrollArea,
    QSplitter,
)

from .variable_sidebar import VariableSidebar
from .plot_widget import PlotWidget


class SerialMonitor(QMainWindow):
    def __init__(self, datastore):
        super().__init__()

        self.datastore = datastore
        self.plots = []

        self.setWindowTitle("Serial Variable Monitor")
        self.resize(1200, 800)

        self.setStyleSheet("""
            QMainWindow {
                background: #171a20;
            }

            QLabel {
                color: white;
            }
        """)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Sidebar
        self.sidebar = VariableSidebar()
        splitter.addWidget(self.sidebar)

        # Scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.plot_container = QWidget()

        self.plot_layout = QVBoxLayout(self.plot_container)

        self.plot_layout.setContentsMargins(15, 15, 15, 15)
        self.plot_layout.setSpacing(12)

        self.plot_layout.addStretch()

        self.scroll.setWidget(self.plot_container)

        splitter.addWidget(self.scroll)
        splitter.setSizes([240, 960])

        main_layout.addWidget(splitter)

        # Signals
        self.sidebar.add_button.clicked.connect(self.add_selected_plots)

        # Refresh timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(100)

    def add_selected_plots(self):

        variables = self.sidebar.get_selected_variables()

        if not variables:
            return

        plot = PlotWidget(
            variables=variables, datastore=self.datastore, on_remove=self.remove_plot
        )

        self.plots.append(plot)

        self.plot_layout.insertWidget(self.plot_layout.count() - 1, plot)

    def remove_plot(self, plot):

        if plot not in self.plots:
            return

        self.plots.remove(plot)

        self.plot_layout.removeWidget(plot)
        plot.deleteLater()

    def refresh(self):

        variables = self.datastore.get_variables()

        self.sidebar.update_variables(variables)

        for plot in self.plots:
            plot.update_plot()
