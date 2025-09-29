# app.py
import sys
from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QFileDialog
from app.ui_mainwindow import Ui_MainWindow


class MainController(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)


        self.actionOpenImage.triggered.connect(self.openImage)
        self.actionOpenText.triggered.connect(self.openText)

    def openImage(self) -> None:
        options = QFileDialog.Option.ReadOnly
        fileName, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpeg *.jpg *.bmp *.gif);;All Files (*)",
            options=options
        )
        if fileName:
            self.imageViewer.load_image(fileName)

    def openText(self) -> None:
        options = QFileDialog.Option.ReadOnly
        fileName, _ = QFileDialog.getOpenFileName(
            self, "Open Text File", "",
            "Text Files (*.txt *.log *.md);;All Files (*)",
            options=options
        )
        if fileName:
            try:
                with open(fileName, "r", encoding="utf-8") as f:
                    content = f.read()
                self.textBrowser.setPlainText(content)
            except Exception as e:
                QtWidgets.QMessageBox.warning(
                    self, "Error", f"Cannot open {fileName}:\n{e}"
                )


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainController()
    window.show()
    sys.exit(app.exec())



