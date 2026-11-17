from abc import abstractmethod
from PySide6.QtCore import QObject, Signal
from ..models.datastore import Datastore


class DataSource(QObject):
    connected = Signal(str)
    disconnected = Signal()
    error_occurred = Signal(str)

    def __init__(self, store: Datastore, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._store: Datastore = store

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
