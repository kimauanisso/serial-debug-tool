import serial
import threading
from typing import override
from PySide6.QtCore import QObject

from .datasource import DataSource
from ..models.datastore import Datapoint, Datastore


class SerialDataSource(DataSource):
    def __init__(
        self,
        store: Datastore,
        port: str,
        baudrate: int,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(store, parent)
        self._port: str = port
        self._baudrate: int = baudrate
        self._serial: serial.Serial | None = None
        self._thread: threading.Thread | None = None
        self._running = threading.Event()

    @property
    def port(self) -> str:
        return self._port

    @property
    def baudrate(self) -> int:
        return self._baudrate

    @override
    def is_connected(self) -> bool:
        return (
            self._serial is not None
            and self._serial.is_open
            and self._running.is_set()
        )

    @override
    def description(self) -> str:
        return f"{self._port} @ {self._baudrate} bps"

    def read_loop(self) -> None:
        while self._running.is_set():
            try:
                if self._serial is None or not self._serial.is_open:
                    break

                line = self._serial.readline()
                if not line:
                    continue

                self.record_raw(line)
                parsed = self.parse_line(line)
                if not parsed:
                    continue

                (key, datapoint) = parsed
                self._store.push(key, datapoint)
            except (serial.SerialException, OSError) as e:
                self._running.clear()
                self.error_occurred.emit(f"Erro na comunicação serial: {e}")
                self.disconnected.emit()
                break
            except Exception:
                continue

    @override
    def connect(self) -> None:
        if self.is_connected():
            return

        # Attempt to open serial port (raises serial.SerialException on failure)
        self._serial = serial.Serial(self._port, self._baudrate, timeout=0.1)
        self._running.set()
        self._thread = threading.Thread(target=self.read_loop, daemon=True)
        self._thread.start()
        self.connected.emit(self.description())

    @override
    def disconnect(self) -> None:
        self._running.clear()

        # Join thread if called from outside the read thread
        if self._thread is not None and self._thread != threading.current_thread():
            self._thread.join(timeout=0.5)
            self._thread = None

        if self._serial is not None:
            try:
                self._serial.close()
            except Exception:
                pass
            self._serial = None

        self.disconnected.emit()

    @staticmethod
    def parse_line(raw: bytes) -> tuple[str, Datapoint] | None:
        try:
            line = raw.decode("utf-8", errors="replace").strip()
            data = line.split(",")

            if len(data) != 3:
                return None

            key = data[0].strip()
            timestamp = float(data[1].strip()) / 1000.0
            value = float(data[2].strip())
            d = Datapoint(int(timestamp), value)
            return (key, d)
        except Exception:
            return None
