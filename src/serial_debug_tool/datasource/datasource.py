from abc import ABC, abstractmethod
from ..models.datastore import Datastore


class DataSource(ABC):
    def __init__(self, store: Datastore) -> None:
        self._store: Datastore = store

    @abstractmethod
    def fetch_data(self):
        pass

    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass
