from typing import Dict, List
from .datapoint import Datapoint


class Datastore:
    def __init__(self) -> None:
        self._data: Dict[str, List[Datapoint]] = {}

    def push(self, key: str, d: Datapoint):
        # Create list if it doesn't exist
        if key not in self._data:
            self._data[key] = []

        self._data[key].append(d)

    def get_data(self, key: str) -> List[Datapoint]:
        return self._data.get(key, [])

    def get_variables(self) -> List[str]:
        return list(self._data.keys())

    def export(self) -> None:
        pass

    def clear(self) -> None:
        self._data = {}
