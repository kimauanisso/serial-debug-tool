from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QScrollArea,
    QSplitter,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
)

from .variable_sidebar import VariableSidebar
from .plot_widget import PlotWidget
from .connection_dialog import ConnectionDialog
from ..datasource.datasource import DataSource


class SerialMonitor(QMainWindow):
    def __init__(self, datastore):
        super().__init__()

        self.datastore = datastore
        self.plots = []
        self.datasource: DataSource | None = None

        self.setWindowTitle("Serial Variable Monitor")
        self.resize(1200, 800)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #ffffff;
            }
        """)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Header Bar (Adwaita Dark HeaderBar style, strictly 48px height)
        self.header_bar = QFrame()
        self.header_bar.setFixedHeight(48)
        self.header_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.header_bar.setStyleSheet("""
            QFrame#headerBar {
                background-color: #282828;
                border-bottom: 1px solid #1a1a1a;
            }
        """)
        self.header_bar.setObjectName("headerBar")

        header_layout = QHBoxLayout(self.header_bar)
        header_layout.setContentsMargins(16, 7, 16, 7)
        header_layout.setSpacing(12)

        app_title = QLabel("Serial Debug Tool")
        app_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #ffffff;")
        header_layout.addWidget(app_title)

        # Status badge container (Adwaita flat pill style - border removed)
        self.status_badge = QFrame()
        self.status_badge.setFixedHeight(28)
        self.status_badge.setStyleSheet("""
            QFrame {
                background-color: #353535;
                border: none;
                border-radius: 14px;
            }
        """)
        badge_layout = QHBoxLayout(self.status_badge)
        badge_layout.setContentsMargins(10, 0, 10, 0)
        badge_layout.setSpacing(7)

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #9a9996; font-size: 10px;")
        self.status_label = QLabel("Desconectado")
        self.status_label.setStyleSheet("color: #deddda; font-size: 12px; font-weight: 500;")

        badge_layout.addWidget(self.status_dot)
        badge_layout.addWidget(self.status_label)
        header_layout.addWidget(self.status_badge)

        header_layout.addStretch()

        # Connection Buttons
        self.disconnect_btn = QPushButton("Desconectar")
        self.disconnect_btn.setFixedHeight(34)
        self.disconnect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.disconnect_btn.setVisible(False)
        self.disconnect_btn.setStyleSheet("""
            QPushButton {
                background-color: #c01c28;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: 600;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #e01b24;
            }
            QPushButton:pressed {
                background-color: #a51d2d;
                padding: 6px 14px;
            }
        """)
        self.disconnect_btn.clicked.connect(self.disconnect_device)
        header_layout.addWidget(self.disconnect_btn)

        self.connect_btn = QPushButton("Conectar Dispositivo")
        self.connect_btn.setFixedHeight(34)
        self.connect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.connect_btn.setStyleSheet("""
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
        self.connect_btn.clicked.connect(self.open_connection_dialog)
        header_layout.addWidget(self.connect_btn)

        # Header bar takes 0 stretch (fixed height), remaining space goes to splitter
        root_layout.addWidget(self.header_bar, 0)

        # Main splitter (Sidebar + Plot scroll area)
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

        root_layout.addWidget(splitter, 1)

        # Signals
        self.sidebar.add_button.clicked.connect(self.add_selected_plots)

        # Refresh timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(100)

    def open_connection_dialog(self):
        dialog = ConnectionDialog(self.datastore, self.datasource, self)
        dialog.datasource_changed.connect(self.set_datasource)
        dialog.exec()

    def set_datasource(self, ds: DataSource | None):
        if self.datasource and self.datasource != ds:
            try:
                self.datasource.connected.disconnect(self._on_datasource_connected)
                self.datasource.disconnected.disconnect(self._on_datasource_disconnected)
                self.datasource.error_occurred.disconnect(self._on_datasource_error)
            except (RuntimeError, TypeError):
                pass
            if self.datasource.is_connected():
                self.datasource.disconnect()

        self.datasource = ds

        if self.datasource:
            self.datasource.connected.connect(self._on_datasource_connected)
            self.datasource.disconnected.connect(self._on_datasource_disconnected)
            self.datasource.error_occurred.connect(self._on_datasource_error)
            if self.datasource.is_connected():
                self._on_datasource_connected(self.datasource.description())
            else:
                self._on_datasource_disconnected()
        else:
            self._on_datasource_disconnected()

    def disconnect_device(self):
        if self.datasource and self.datasource.is_connected():
            self.datasource.disconnect()
        self.set_datasource(None)

    def _on_datasource_connected(self, description: str):
        self.status_dot.setStyleSheet("color: #33d17a; font-size: 10px;")
        self.status_label.setText(f"Conectado: {description}")
        self.connect_btn.setText("Configurar Conexão")
        self.disconnect_btn.setVisible(True)

    def _on_datasource_disconnected(self):
        self.status_dot.setStyleSheet("color: #9a9996; font-size: 10px;")
        self.status_label.setText("Desconectado")
        self.connect_btn.setText("Conectar Dispositivo")
        self.disconnect_btn.setVisible(False)

    def _on_datasource_error(self, message: str):
        self.status_dot.setStyleSheet("color: #e01b24; font-size: 10px;")
        self.status_label.setText(f"Erro: {message}")
        self.connect_btn.setText("Reconectar")
        self.disconnect_btn.setVisible(False)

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

    def cleanup(self):
        if self.datasource and self.datasource.is_connected():
            self.datasource.disconnect()

    def closeEvent(self, event):
        self.cleanup()
        event.accept()
