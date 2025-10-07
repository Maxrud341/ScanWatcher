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

        # Path to book data
        base_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.dirname(base_dir)
        self.data_path = os.path.join(root_dir, "resourses", "data", "r1891")

        # Menu actions
        self.actionOpenImage.triggered.connect(self.openImage)
        self.actionOpenText.triggered.connect(self.openText)
        self.actionOpenСontents.triggered.connect(self.openContents)
        self.contentsWindow = None

        # Page controller setup
        self.max_page = self.get_max_page()
        self.bottomBar.set_page(0)
        self.bottomBar.set_max_page(self.max_page)
        self.bottomBar.pageChanged.connect(self.load_page)

        # Load first page
        # self.load_page(0)

    def get_max_page(self) -> int:
        """Return highest page number found in JPG files."""
        pattern = os.path.join(self.data_path, "r1891_s*.jpg")
        files = glob.glob(pattern)
        if not files:
            return 0
        pages = []
        for f in files:
            name = os.path.basename(f)
            try:
                num = int(name.split("_s")[-1].split(".")[0])
                pages.append(num)
            except ValueError:
                pass
        return max(pages) if pages else 0

    def load_page(self, year: int, page_number: int):
        """Load image and text for a specific page."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.dirname(base_dir)
        self.data_path = os.path.join(root_dir, "resourses", "data", "r"+str(year))

        base_name = f"r{year}_s{page_number:03d}"
        img_file = os.path.join(self.data_path, base_name + ".jpg")
        txt_file = os.path.join(self.data_path, base_name + ".txt")

        # Load image
        if os.path.exists(img_file):
            self.imageViewer.load_image(img_file)
        else:
            QtWidgets.QMessageBox.warning(
                self, "Error", f"Cannot open image file:\n{img_file}"
            )

        # Load text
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

        # Update page number in controller
        self.bottomBar.set_page(page_number)

    def openImage(self) -> None:
        """Open an image file manually."""
        options = QFileDialog.Option.ReadOnly
        fileName, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpeg *.jpg *.bmp *.gif);;All Files (*)",
            options=options
        )
        if fileName:
            self.imageViewer.load_image(fileName)

    def openText(self) -> None:
        """Open a text file manually."""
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
            self.contentsWindow = openContentsWindow(self)  # передаем self
            self.contentsWindow.destroyed.connect(self.onContentsClosed)
        else:
            self.contentsWindow.raise_()
            self.contentsWindow.activateWindow()

    def onContentsClosed(self):
        self.contentsWindow = None


if __name__ == "__main__":
    # Launch the application
    app = QtWidgets.QApplication(sys.argv)
    window = MainController()
    window.show()
    sys.exit(app.exec())
