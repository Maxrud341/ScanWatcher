import sys
from PyQt6 import QtWidgets
from pathlib import Path
from app.ui_mainwindow import Ui_MainWindow
from app.event_controller import EventController
from PyQt6.QtGui import QIcon

class MainController(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.event_controller = EventController(self)
        self.closeEvent = self.event_controller.closeEvent
        icon_path = Path("resourses/icons/ScanWatcherIco.png")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainController()
    qss_file = Path("resourses/styles/main_dark.qss")
    if qss_file.exists():
        with qss_file.open("r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    window.setWindowTitle("Scan Watcher")

    window.show()
    sys.exit(app.exec())