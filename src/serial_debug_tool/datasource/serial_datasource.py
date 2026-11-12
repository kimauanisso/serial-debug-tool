from typing import override

from .datasource import DataSource
from ..models.datastore import Datapoint, Datastore

import serial
import threading


class SerialDataSource(DataSource):
    _port: str
    _baudrate: int

    def __init__(self, store: Datastore, port: str, baudrate: int) -> None:
        super().__init__(store)
        self._port = port
        self._baudrate = baudrate
        self._serial = None
        self._thread = None
        self._running = threading.Event()

    def read_loop(self):
        while self._running.is_set():
            try:
                line = self._serial.readline()
                if not line:
                    continue

                parsed = self.parse_line(line)
                if not parsed:
                    continue

                (key, datapoint) = parsed
                self._store.push(key, datapoint)
            except serial.SerialException, OSError:
                self._running.clear()
                break

    @override
    def connect(self):
        self._serial = serial.Serial(self._port, self._baudrate, timeout=0.1)
        self._running.set()
        self._thread = threading.Thread(target=self.read_loop, daemon=True)
        self._thread.start()

    @override
    def disconnect(self):
        self._running.clear()

        # Wait for thread to finish if it's still reading
        if self._thread is not None:
            self._thread.join()

        self._serial.close()
        self._serial = None

        self._thread = None

    @staticmethod
    def parse_line(raw: bytes) -> tuple[str, Datapoint] | None:
        line = raw.decode("utf-8")
        data = line.strip().split(",")

        if len(data) != 3:
            return

        key = data[0]
        timestamp = int(data[1])
        value = float(data[2])
        d = Datapoint(timestamp, value)
        return (key, d)
