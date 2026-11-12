from abc import ABC, abstractmethod
from ..models.datastore import Datastore


class DataSource(ABC):
    _store: Datastore

    def __init__(self, store: Datastore) -> None:
        self._store = store

    @abstractmethod
    def fetch_data(self):
        pass

    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass
