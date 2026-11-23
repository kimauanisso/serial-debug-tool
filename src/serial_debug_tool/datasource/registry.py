from abc import ABC, abstractmethod
import serial.tools.list_ports
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QFormLayout,
)

from ..models.datastore import Datastore
from .datasource import DataSource
from .serial_datasource import SerialDataSource


class SerialConfigWidget(QWidget):
    """Configuration widget for Serial (TTY) communication with borderless Adwaita Dark styling."""

    BAUD_RATES = [
        300,
        1200,
        2400,
        4800,
        9600,
        19200,
        38400,
        57600,
        115200,
        230400,
        460800,
        921600,
    ]

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        layout = QFormLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        # Port selection with refresh button
        port_container = QWidget()
        port_layout = QHBoxLayout(port_container)
        port_layout.setContentsMargins(0, 0, 0, 0)
        port_layout.setSpacing(8)

        self.port_combo = QComboBox()
        self.port_combo.setEditable(True)
        self.port_combo.setMinimumHeight(36)
        self.port_combo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.port_combo.setPlaceholderText(
            "Selecione ou digite a porta (ex: /dev/ttyACM0)"
        )
        self.port_combo.setStyleSheet("""
            QComboBox {
                background-color: #383838;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 13px;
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
            QLineEdit {
                background-color: transparent;
                color: #ffffff;
                border: none;
                font-size: 13px;
            }
        """)
        port_layout.addWidget(self.port_combo, stretch=1)

        self.refresh_btn = QPushButton("🔄")
        self.refresh_btn.setToolTip("Atualizar lista de portas")
        self.refresh_btn.setFixedSize(36, 36)
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #383838;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #484848;
            }
            QPushButton:pressed {
                background-color: #2e2e2e;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_ports)
        port_layout.addWidget(self.refresh_btn)

        port_label = QLabel("Porta / Dispositivo:")
        port_label.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: 500;")
        layout.addRow(port_label, port_container)

        # Baud rate selection
        self.baud_combo = QComboBox()
        self.baud_combo.setMinimumHeight(36)
        self.baud_combo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.baud_combo.setStyleSheet("""
            QComboBox {
                background-color: #383838;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 13px;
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
        for baud in self.BAUD_RATES:
            self.baud_combo.addItem(str(baud), baud)

        # Default to 115200 bps
        default_index = self.baud_combo.findText("115200")
        if default_index >= 0:
            self.baud_combo.setCurrentIndex(default_index)

        baud_label = QLabel("Taxa de Transmissão (Baud):")
        baud_label.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: 500;")
        layout.addRow(baud_label, self.baud_combo)

        # Initial scan of ports
        self.refresh_ports()

    def refresh_ports(self):
        current_text = self.port_combo.currentText().strip()
        self.port_combo.clear()

        ports = serial.tools.list_ports.comports()

        # Sort ports so USB / ACM devices are listed first
        def port_sort_key(p):
            device = p.device.lower()
            if "ttyacm" in device or "ttyusb" in device:
                return (0, device)
            return (1, device)

        sorted_ports = sorted(ports, key=port_sort_key)

        for port_info in sorted_ports:
            desc = (
                port_info.description
                if port_info.description and port_info.description != "n/a"
                else ""
            )
            label = f"{port_info.device} ({desc})" if desc else port_info.device
            self.port_combo.addItem(label, port_info.device)

        # If a port was previously entered/selected, restore it
        if current_text:
            idx = self.port_combo.findData(current_text)
            if idx >= 0:
                self.port_combo.setCurrentIndex(idx)
            else:
                self.port_combo.setEditText(current_text)
        elif self.port_combo.count() > 0:
            self.port_combo.setCurrentIndex(0)

    def get_selected_port(self) -> str:
        idx = self.port_combo.currentIndex()
        if idx >= 0 and self.port_combo.itemText(idx) == self.port_combo.currentText():
            data = self.port_combo.itemData(idx)
            if data:
                return str(data)
        return self.port_combo.currentText().strip()

    def get_selected_baudrate(self) -> int:
        baud = self.baud_combo.currentData()
        if baud:
            return int(baud)
        try:
            return int(self.baud_combo.currentText().strip())
        except ValueError:
            return 9600


class CommunicationMethod(ABC):
    """Abstract base class representing an extensible communication backend."""

    @property
    @abstractmethod
    def id(self) -> str:
        """Unique identifier (e.g. 'serial', 'socket', etc.)."""
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """User-friendly name displayed in the interface."""
        pass

    @abstractmethod
    def create_config_widget(self, parent: QWidget | None = None) -> QWidget:
        """Creates the configuration UI for this method."""
        pass

    @abstractmethod
    def create_datasource(self, store: Datastore, config_widget: QWidget) -> DataSource:
        """Creates a DataSource instance from the widget configuration."""
        pass


class SerialCommunicationMethod(CommunicationMethod):
    @property
    def id(self) -> str:
        return "serial"

    @property
    def display_name(self) -> str:
        return "Serial (TTY)"

    def create_config_widget(self, parent: QWidget | None = None) -> QWidget:
        return SerialConfigWidget(parent)

    def create_datasource(self, store: Datastore, config_widget: QWidget) -> DataSource:
        if not isinstance(config_widget, SerialConfigWidget):
            raise TypeError("Expected SerialConfigWidget")
        port = config_widget.get_selected_port()
        baud = config_widget.get_selected_baudrate()
        return SerialDataSource(store, port=port, baudrate=baud)


# Global registry of communication methods
_COMMUNICATION_METHODS: list[CommunicationMethod] = [
    SerialCommunicationMethod(),
]


def get_available_methods() -> list[CommunicationMethod]:
    """Returns the list of registered communication methods."""
    return list(_COMMUNICATION_METHODS)


def register_communication_method(method: CommunicationMethod) -> None:
    """Registers a new communication method (e.g. TCP/IP, Bluetooth, Mock)."""
    _COMMUNICATION_METHODS.append(method)
