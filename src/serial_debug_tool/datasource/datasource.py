from abc import abstractmethod
from collections import deque
from threading import Lock
from PySide6.QtCore import QObject, Signal
from ..models.datastore import Datastore


class DataSource(QObject):
    connected = Signal(str)
    disconnected = Signal()
    error_occurred = Signal(str)

    def __init__(self, store: Datastore, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._store: Datastore = store
        self._raw_lines = deque(maxlen=10000)
        self._raw_lock = Lock()

    def record_raw(self, raw: bytes) -> None:
        with self._raw_lock:
            self._raw_lines.append(raw.decode("utf-8", errors="replace").rstrip("\r\n"))

    def take_raw_lines(self) -> list[str]:
        with self._raw_lock:
            lines = list(self._raw_lines)
            self._raw_lines.clear()
        return lines

    @abstractmethod
    def connect(self) -> None:
        """Establishes connection to the data source."""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnects and cleans up resources."""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Returns True if currently connected and streaming."""
        pass

    @abstractmethod
    def description(self) -> str:
        """Returns a human-readable description of the current connection."""
        pass
