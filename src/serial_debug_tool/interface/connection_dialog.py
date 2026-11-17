from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QStackedWidget,
    QFrame,
)

from ..models.datastore import Datastore
from ..datasource.datasource import DataSource
from ..datasource.registry import (
    CommunicationMethod,
    get_available_methods,
)


class ConnectionDialog(QDialog):
    """Screen for selecting communication method and device in clean Adwaita Dark style."""

    datasource_changed = Signal(object)  # Emits new DataSource or None

    def __init__(
        self,
        datastore: Datastore,
        current_datasource: DataSource | None = None,
        parent=None,
    ):
        super().__init__(parent)

        self.datastore = datastore
        self.current_datasource = current_datasource
        self.new_datasource: DataSource | None = current_datasource

        self.setWindowTitle("Configuração de Conexão")
        self.setMinimumWidth(460)
        self.setModal(True)

        self.setStyleSheet("""
            QDialog {
                background-color: #242424;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        # Title & Subtitle
        header_vbox = QVBoxLayout()
        header_vbox.setSpacing(4)

        title_label = QLabel("Conexão com Dispositivo")
        title_label.setStyleSheet("font-size: 17px; font-weight: 700; color: #ffffff;")
        header_vbox.addWidget(title_label)

        desc_label = QLabel(
            "Selecione o método de comunicação e configure os parâmetros do dispositivo:"
        )
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #c0bfbc; font-size: 13px;")
        header_vbox.addWidget(desc_label)

        layout.addLayout(header_vbox)

        # Current connection status card (Adwaita flat card style - borderless)
        self.current_status_box = QFrame()
        self.current_status_box.setStyleSheet("""
            QFrame {
                background-color: #2e2e2e;
                border: none;
                border-radius: 8px;
            }
        """)
        status_box_layout = QHBoxLayout(self.current_status_box)
        status_box_layout.setContentsMargins(12, 10, 12, 10)
        status_box_layout.setSpacing(8)

        self.status_icon = QLabel("●")
        self.status_text = QLabel()
        self.status_text.setStyleSheet("font-size: 13px; font-weight: 500; color: #ffffff;")
        status_box_layout.addWidget(self.status_icon)
        status_box_layout.addWidget(self.status_text, stretch=1)

        layout.addWidget(self.current_status_box)
        self.update_status_display()

        # Configuration Card (borderless boxed card)
        config_card = QFrame()
        config_card.setStyleSheet("""
            QFrame#configCard {
                background-color: #2e2e2e;
                border: none;
                border-radius: 10px;
            }
        """)
        config_card.setObjectName("configCard")
        card_layout = QVBoxLayout(config_card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(14)

        # Method selector
        method_layout = QHBoxLayout()
        method_layout.setSpacing(12)
        method_label = QLabel("Método:")
        method_label.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: 600;")
        method_label.setFixedWidth(80)

        self.method_combo = QComboBox()
        self.method_combo.setMinimumHeight(36)
        self.method_combo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.method_combo.setStyleSheet("""
            QComboBox {
                background-color: #383838;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 13px;
                font-weight: 500;
            }
            QComboBox:hover {
                background-color: #424242;
            }
            QComboBox:focus {
                border: 2px solid #3584e4;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 28px;
                border: none;
                background: transparent;
            }
            QComboBox::down-arrow {
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #deddda;
                width: 0;
                height: 0;
            }
            QComboBox QAbstractItemView {
                background-color: #2e2e2e;
                color: #ffffff;
                selection-background-color: #3584e4;
                selection-color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 4px;
            }
        """)

        self.methods: list[CommunicationMethod] = get_available_methods()
        for method in self.methods:
            self.method_combo.addItem(method.display_name, method.id)

        method_layout.addWidget(method_label)
        method_layout.addWidget(self.method_combo, stretch=1)
        card_layout.addLayout(method_layout)

        # Separator line inside card
        card_sep = QFrame()
        card_sep.setFrameShape(QFrame.Shape.HLine)
        card_sep.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); border: none; max-height: 1px;")
        card_layout.addWidget(card_sep)

        # Stacked configuration widgets
        self.config_stack = QStackedWidget()
        self.config_widgets: list = []

        for method in self.methods:
            config_widget = method.create_config_widget(self)
            self.config_widgets.append(config_widget)
            self.config_stack.addWidget(config_widget)

        self.method_combo.currentIndexChanged.connect(self.config_stack.setCurrentIndex)
        card_layout.addWidget(self.config_stack)

        layout.addWidget(config_card)

        # Error banner (hidden by default)
        self.error_label = QLabel()
        self.error_label.setStyleSheet("""
            color: #ff7b72;
            background-color: #3f191b;
            border: 1px solid #7d262a;
            border-radius: 6px;
            padding: 10px 12px;
            font-size: 13px;
            font-weight: 500;
        """)
        self.error_label.setWordWrap(True)
        self.error_label.setVisible(False)
        layout.addWidget(self.error_label)

        layout.addSpacing(4)

        # Action Buttons (Adwaita style dialog button box)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.disconnect_btn = QPushButton("Desconectar")
        self.disconnect_btn.setMinimumHeight(36)
        self.disconnect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.disconnect_btn.setStyleSheet("""
            QPushButton {
                background-color: #c01c28;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 600;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #e01b24;
            }
            QPushButton:pressed {
                background-color: #a51d2d;
                padding: 6px 16px;
            }
            QPushButton:disabled {
                background-color: #383838;
                color: #777777;
            }
        """)
        self.disconnect_btn.clicked.connect(self.handle_disconnect)
        btn_layout.addWidget(self.disconnect_btn)

        btn_layout.addStretch()

        self.cancel_btn = QPushButton("Cancelar")
        self.cancel_btn.setMinimumHeight(36)
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #383838;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 500;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #424242;
            }
            QPushButton:pressed {
                background-color: #2e2e2e;
                padding: 6px 16px;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        self.connect_btn = QPushButton("Conectar")
        self.connect_btn.setDefault(True)
        self.connect_btn.setMinimumHeight(36)
        self.connect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #3584e4;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 20px;
                font-weight: 700;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #4790e8;
            }
            QPushButton:pressed {
                background-color: #1c71d8;
                padding: 6px 20px;
            }
        """)
        self.connect_btn.clicked.connect(self.handle_connect)
        btn_layout.addWidget(self.connect_btn)

        layout.addLayout(btn_layout)

        self.refresh_buttons_state()

    def update_status_display(self):
        if self.current_datasource and self.current_datasource.is_connected():
            self.status_icon.setStyleSheet("color: #33d17a; font-size: 13px;")
            self.status_text.setText(
                f"Conectado: {self.current_datasource.description()}"
            )
            self.current_status_box.setVisible(True)
        else:
            self.status_icon.setStyleSheet("color: #9a9996; font-size: 13px;")
            self.status_text.setText("Nenhum dispositivo conectado")
            self.current_status_box.setVisible(True)

    def refresh_buttons_state(self):
        is_conn = (
            self.current_datasource is not None
            and self.current_datasource.is_connected()
        )
        self.disconnect_btn.setEnabled(is_conn)
        if is_conn:
            self.connect_btn.setText("Reconectar")
        else:
            self.connect_btn.setText("Conectar")

    def show_error(self, message: str):
        self.error_label.setText(message)
        self.error_label.setVisible(True)

    def hide_error(self):
        self.error_label.setVisible(False)
        self.error_label.setText("")

    def handle_disconnect(self):
        self.hide_error()
        if self.current_datasource:
            self.current_datasource.disconnect()
            self.current_datasource = None
            self.new_datasource = None
            self.datasource_changed.emit(None)

        self.update_status_display()
        self.refresh_buttons_state()

    def handle_connect(self):
        self.hide_error()
        current_idx = self.method_combo.currentIndex()
        if current_idx < 0 or current_idx >= len(self.methods):
            self.show_error("Nenhum método de comunicação selecionado.")
            return

        method = self.methods[current_idx]
        config_widget = self.config_widgets[current_idx]

        # If already connected, disconnect current one first
        if self.current_datasource and self.current_datasource.is_connected():
            self.current_datasource.disconnect()
            self.current_datasource = None

        try:
            # Instantiate data source
            new_ds = method.create_datasource(self.datastore, config_widget)
            # Connect
            new_ds.connect()

            self.current_datasource = new_ds
            self.new_datasource = new_ds
            self.datasource_changed.emit(new_ds)
            self.accept()
        except Exception as e:
            self.show_error(f"Erro ao conectar: {e}")
            self.current_datasource = None
            self.new_datasource = None
            self.update_status_display()
            self.refresh_buttons_state()

    def get_datasource(self) -> DataSource | None:
        return self.new_datasource
