import sys
import random

from time import time

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

import pyqtgraph as pg

from .models.datastore import Datastore
from .models.datapoint import Datapoint

from .interface.window import SerialMonitor


def main():

    app = QApplication(sys.argv)

    pg.setConfigOptions(antialias=True)

    datastore = Datastore()

    window = SerialMonitor(datastore)
    window.show()

    # Simulated serial data
    simulation_timer = QTimer()

    def simulate_data():

        t = int(time())

        datastore.push("temperature", Datapoint(t, 25 + random.uniform(-2, 2)))

        datastore.push("pressure", Datapoint(t, 100 + random.uniform(-5, 5)))

        datastore.push("velocity", Datapoint(t, 10 + random.uniform(-1, 1)))

    simulation_timer.timeout.connect(simulate_data)
    simulation_timer.start(50)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
