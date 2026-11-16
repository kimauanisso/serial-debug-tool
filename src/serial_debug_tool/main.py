import sys
from PySide6.QtWidgets import QApplication
import pyqtgraph as pg

from .models.datastore import Datastore
from .interface.window import SerialMonitor
from .datasource.serial_datasource import SerialDataSource


def main():

    app = QApplication(sys.argv)

    pg.setConfigOptions(antialias=True)

    datastore = Datastore()

    window = SerialMonitor(datastore)
    window.show()

    datasrc = SerialDataSource(datastore, "/dev/ttyACM0", 9600)
    datasrc.connect()

    app.aboutToQuit.connect(datasrc.disconnect)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
