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
    QPlainTextEdit,
)

from .variable_sidebar import VariableSidebar
from .plot_widget import PlotWidget
from .connection_dialog import ConnectionDialog
from ..datasource.datasource import DataSource


class HeaderButton(QPushButton):
    """Button ensuring 100% reliable click response across its entire surface (text & padding)."""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._is_down = False

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._is_down = True
            self.setDown(True)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._is_down:
            is_inside = self.rect().contains(event.position().toPoint())
            self.setDown(is_inside)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._is_down:
            self._is_down = False
            self.setDown(False)
            if self.rect().contains(event.position().toPoint()):
                self.clicked.emit()
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class SerialMonitor(QMainWindow):
    def __init__(self, datastore):
        super().__init__()

        self.datastore = datastore
        self.plots = []
        self.datasource: DataSource | None = None

        self.setWindowTitle("Serial Variable Monitor")
        self.resize(1200, 800)

        # Global window and scrollbar styling (Adwaita Dark)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #ffffff;
            }
            QSplitter::handle:horizontal {
                background-color: #1a1a1a;
                width: 1px;
            }
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 8px;
                margin: 0px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 0.2);
                min-height: 24px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 255, 255, 0.35);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
                border: none;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: transparent;
            }
        """)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Header Bar (Adwaita Dark HeaderBar, height 48px)
        self.header_bar = QFrame()
        self.header_bar.setFixedHeight(48)
        self.header_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.header_bar.setStyleSheet("""
            QFrame#headerBar {
                background-color: #282828;
                border-bottom: 1px solid #141414;
            }
        """)
        self.header_bar.setObjectName("headerBar")

        header_layout = QHBoxLayout(self.header_bar)
        header_layout.setContentsMargins(16, 7, 16, 7)
        header_layout.setSpacing(12)

        app_title = QLabel("Serial Debug Tool")
        app_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #ffffff;")
        header_layout.addWidget(app_title)

        # Status badge container (Adwaita flat pill - borderless)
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

        # Action Buttons using HeaderButton for reliable full-surface clicking
        self.toggle_raw_btn = HeaderButton("Ocultar Logs Brutos")
        self.toggle_raw_btn.setFixedHeight(34)
        self.toggle_raw_btn.setStyleSheet("""
            QPushButton {
                background-color: #383838; color: #ffffff; border: none;
                border-radius: 6px; padding: 6px 14px; font-size: 13px;
            }
            QPushButton:hover { background-color: #444444; }
        """)
        self.toggle_raw_btn.clicked.connect(self.toggle_raw_logs)
        header_layout.addWidget(self.toggle_raw_btn)

        self.clear_data_btn = HeaderButton("Limpar Dados")
        self.clear_data_btn.setFixedHeight(34)
        self.clear_data_btn.setToolTip("Limpar todos os dados armazenados no datastore")
        self.clear_data_btn.setStyleSheet("""
            QPushButton {
                background-color: #383838;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: 500;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #444444;
            }
            QPushButton:pressed {
                background-color: #2e2e2e;
                padding: 6px 14px;
            }
        """)
        self.clear_data_btn.clicked.connect(self.clear_datastore)
        header_layout.addWidget(self.clear_data_btn)

        self.disconnect_btn = HeaderButton("Desconectar")
        self.disconnect_btn.setFixedHeight(34)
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

        self.connect_btn = HeaderButton("Conectar Dispositivo")
        self.connect_btn.setFixedHeight(34)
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

        self.header_bar.raise_()
        self.clear_data_btn.raise_()
        self.connect_btn.raise_()

        root_layout.addWidget(self.header_bar, 0)

        # Main splitter (Sidebar + Plot scroll area)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Sidebar
        self.sidebar = VariableSidebar()
        splitter.addWidget(self.sidebar)

        # Scroll area for plots
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.plot_container = QWidget()
        self.plot_container.setStyleSheet("background-color: transparent;")
        self.plot_layout = QVBoxLayout(self.plot_container)
        self.plot_layout.setContentsMargins(18, 16, 18, 16)
        self.plot_layout.setSpacing(14)

        # Empty State Placeholder (shown when no plots exist)
        self.empty_state = QFrame()
        self.empty_state.setStyleSheet("""
            QFrame#emptyState {
                background-color: #242424;
                border: 1px dashed rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                padding: 40px;
            }
        """)
        self.empty_state.setObjectName("emptyState")
        empty_layout = QVBoxLayout(self.empty_state)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.setSpacing(8)

        empty_icon = QLabel("📊")
        empty_icon.setStyleSheet("font-size: 40px; background: transparent;")
        empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_icon)

        empty_title = QLabel("Nenhum Gráfico Aberto")
        empty_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #ffffff; background: transparent;")
        empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_title)

        empty_desc = QLabel(
            "Selecione uma ou mais variáveis no menu lateral e clique em '+ Criar plot' para visualizar os dados em tempo real."
        )
        empty_desc.setStyleSheet("font-size: 13px; color: #9a9996; background: transparent;")
        empty_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_desc.setWordWrap(True)
        empty_layout.addWidget(empty_desc)

        self.plot_layout.addWidget(self.empty_state)
        self.plot_layout.addStretch()

        self.scroll.setWidget(self.plot_container)
        content_splitter = QSplitter(Qt.Orientation.Vertical)
        content_splitter.addWidget(self.scroll)

        self.raw_panel = QFrame()
        raw_layout = QVBoxLayout(self.raw_panel)
        raw_layout.setContentsMargins(18, 8, 18, 16)
        raw_title = QLabel("Logs Brutos")
        raw_title.setStyleSheet("font-size: 14px; font-weight: 700;")
        raw_layout.addWidget(raw_title)
        self.raw_log = QPlainTextEdit()
        self.raw_log.setReadOnly(True)
        self.raw_log.setPlaceholderText("Aguardando dados da porta serial...")
        self.raw_log.document().setMaximumBlockCount(10000)
        self.raw_log.setStyleSheet("""
            QPlainTextEdit {
                background-color: #242424; color: #deddda;
                border: 1px solid #383838; border-radius: 6px;
                padding: 8px; font-family: monospace;
            }
        """)
        raw_layout.addWidget(self.raw_log)
        content_splitter.addWidget(self.raw_panel)
        content_splitter.setSizes([550, 250])
        splitter.addWidget(content_splitter)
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
            self._refresh_raw_logs()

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

    def clear_datastore(self):
        self.datastore.clear()
        if self.datasource:
            self.datasource.take_raw_lines()
        self.raw_log.clear()
        for plot in self.plots:
            plot.clear()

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
        self.empty_state.setVisible(False)
        self.plot_layout.insertWidget(self.plot_layout.count() - 1, plot)

        # Deselect all fields in sidebar after adding plot
        self.sidebar.deselect_all()

    def remove_plot(self, plot):
        if plot not in self.plots:
            return

        self.plots.remove(plot)
        self.plot_layout.removeWidget(plot)
        plot.deleteLater()

        if not self.plots:
            self.empty_state.setVisible(True)

    def refresh(self):
        self._refresh_raw_logs()
        variables = self.datastore.get_variables()
        self.sidebar.update_variables(variables)

        for plot in self.plots:
            plot.update_plot()

    def _refresh_raw_logs(self):
        if not self.datasource:
            return
        lines = self.datasource.take_raw_lines()
        if lines:
            scrollbar = self.raw_log.verticalScrollBar()
            at_bottom = scrollbar.value() == scrollbar.maximum()
            self.raw_log.appendPlainText("\n".join(lines))
            if at_bottom:
                scrollbar.setValue(scrollbar.maximum())

    def toggle_raw_logs(self):
        visible = self.raw_panel.isHidden()
        self.raw_panel.setVisible(visible)
        self.toggle_raw_btn.setText(
            "Ocultar Logs Brutos" if visible else "Mostrar Logs Brutos"
        )

    def cleanup(self):
        if self.datasource and self.datasource.is_connected():
            self.datasource.disconnect()

    def closeEvent(self, event):
        self.cleanup()
        event.accept()
