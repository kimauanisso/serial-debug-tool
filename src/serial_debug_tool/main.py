import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
import pyqtgraph as pg

from .models.datastore import Datastore
from .interface.window import SerialMonitor


def setup_theme(app: QApplication):
    """Configures global Adwaita Dark palette."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#242424"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#1e1e1e"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#2e2e2e"))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor("#2e2e2e"))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#383838"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.BrightText, QColor("#ff5555"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#3584e4"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)


def main():
    app = QApplication(sys.argv)
    setup_theme(app)

    pg.setConfigOptions(antialias=True)

    datastore = Datastore()

    window = SerialMonitor(datastore)
    window.show()

    app.aboutToQuit.connect(window.cleanup)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
