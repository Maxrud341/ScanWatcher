# main.py
import sys
from PyQt6 import QtWidgets
from app.ui_mainwindow import Ui_MainWindow
from app.event_controller import EventController

class MainController(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.event_controller = EventController(self)
        self.closeEvent = self.event_controller.closeEvent

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainController()
    window.setWindowTitle("Scan Watcher")
    window.show()
    sys.exit(app.exec())

