import sys
import os
import glob
from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QFileDialog
from app.ui_mainwindow import Ui_MainWindow
from app.contents import openContentsWindow


class MainController(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)


        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(self.base_dir)

        self.year = None
        self.data_path = None
        self.contentsWindow = None

        self.actionOpenImage.triggered.connect(self.openImage)
        self.actionOpenText.triggered.connect(self.openText)
        self.actionOpenСontents.triggered.connect(self.openContents)

        self.max_page = 0
        self.bottomBar.set_page(0)
        self.bottomBar.set_max_page(self.max_page)
        self.bottomBar.setEnabled(False)
        self.bottomBar.pageChanged.connect(self._on_page_changed)

    def _get_year_path(self, year: int) -> str:
        return os.path.join(self.root_dir, "resourses", "data", f"r{year}")

    def get_max_page(self, year: int) -> int:
        data_path = self._get_year_path(year)
        pattern = os.path.join(data_path, f"r{year}_s*.jpg")
        files = glob.glob(pattern)
        if not files:
            return 0
        pages = []
        for f in files:
            try:
                num = int(os.path.basename(f).split("_s")[-1].split(".")[0])
                pages.append(num)
            except ValueError:
                pass
        return max(pages) if pages else 0

    def _on_page_changed(self, page_number: int):
        if self.year is None:
            self.bottomBar.set_page(0)
            return
        self.load_page(self.year, page_number)

    def load_page(self, year: int, page_number: int):
        self.year = year
        self.data_path = self._get_year_path(year)

        base_name = f"r{year}_s{page_number:03d}"
        img_file = os.path.join(self.data_path, base_name + ".jpg")
        txt_file = os.path.join(self.data_path, base_name + ".txt")

        if os.path.exists(img_file):
            self.imageViewer.load_image(img_file)
        else:
            QtWidgets.QMessageBox.warning(
                self, "Error", f"Cannot open image file:\n{img_file}"
            )

        if os.path.exists(txt_file):
            try:
                with open(txt_file, "r", encoding="utf-8") as f:
                    content = f.read()
                self.textBrowser.setPlainText(content)
            except Exception as e:
                QtWidgets.QMessageBox.warning(
                    self, "Error", f"Cannot open {txt_file}:\n{e}"
                )
        else:
            self.textBrowser.clear()
            QtWidgets.QMessageBox.warning(
                self, "Error", f"Text file not found:\n{txt_file}"
            )

        self.max_page = self.get_max_page(year)
        self.bottomBar.set_max_page(self.max_page)
        self.bottomBar.setEnabled(self.max_page > 0)
        self.bottomBar.set_page(page_number)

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

    def openContents(self) -> None:
        if self.contentsWindow is None or not self.contentsWindow.isVisible():
            self.contentsWindow = openContentsWindow(self)
            self.contentsWindow.destroyed.connect(self.onContentsClosed)
        else:
            self.contentsWindow.raise_()
            self.contentsWindow.activateWindow()

    def onContentsClosed(self):
        self.contentsWindow = None


    def closeEvent(self, event):
        if self.contentsWindow is not None and self.contentsWindow.isVisible():
            self.contentsWindow.close()
        event.accept()
        QtWidgets.QApplication.quit()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainController()
    window.setWindowTitle("Scan Watcher")
    window.show()
    sys.exit(app.exec())
