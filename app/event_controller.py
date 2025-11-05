import os
import glob
from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from PyQt6.QtGui import QShortcut, QKeySequence
from app.contents import openContentsWindow
from edit_controller import TextEditorManager


class EventController:
    def __init__(self, main):
        self.main = main
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(self.base_dir)

        self.year = None
        self.data_path = None
        self.contentsWindow = None

        self.max_page = 0

        self.current_base_name = None
        self.current_page_number = None
        self.current_txt_path = None
        self.last_loaded_text = ""
        self.unsaved_changes = False

        self.isOriginal = False

        self.editor = TextEditorManager(self)

        self.main.actionOpenImage.triggered.connect(self.openImage)
        self.main.actionOpenText.triggered.connect(self.openText)
        self.main.actionOpenСontents.triggered.connect(self.openContents)

        self.main.actionStartEditing.triggered.connect(self.editor.toggle_editing)
        self.main.actionSaveChanges.triggered.connect(self.editor.save_changes)
        self.main.actionDiscardChanges.triggered.connect(self.editor.discard_changes)

        self.main.actionIncreaseFont.triggered.connect(self.increaseFont)
        self.main.actionDecreaseFont.triggered.connect(self.decreaseFont)
        self.main.actionResetFont.triggered.connect(self.resetFont)

        self.main.bottomBar.set_page(0)
        self.main.bottomBar.set_max_page(self.max_page)
        self.main.bottomBar.setEnabled(False)
        self.main.bottomBar.pageChanged.connect(self._on_page_changed)

        # self.main.actionOriginalEdit.triggered.connect(self.editor.original_edit)
        self.main.actionOriginalView.triggered.connect(self.editor.toggle_original)


        self.editor.set_actions_enabled(False)
        if hasattr(self.main.QTextEdit, "textChanged"):
            self.main.QTextEdit.textChanged.connect(self.editor.on_text_changed)

        self.shortcut_save = QShortcut(QKeySequence("Ctrl+S"), self.main)
        self.shortcut_save.activated.connect(self.editor.save_changes)

    def _confirm_unsaved_changes(self) -> bool:
        if not self.unsaved_changes:
            return True

        reply = QMessageBox.question(
            self.main,
            "Unsaved Changes",
            " Do you want to save before changes closing? \n",
            QMessageBox.StandardButton.Save |
            QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save
        )

        if reply == QMessageBox.StandardButton.Save:
            self.editor.save_changes()
            return not self.unsaved_changes
        elif reply == QMessageBox.StandardButton.Discard:
            self.unsaved_changes = False
            return True
        else:
            return False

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
            self.main.bottomBar.set_page(0)
            return
        if page_number == self.current_page_number:
            return
        self.load_page(self.year, page_number, self.isOriginal)

    def load_page(self, year: int, page_number: int, isOriginal: bool = False, loadImage : bool = True):
        if not self._confirm_unsaved_changes():
            if self.current_page_number is not None:
                self.main.bottomBar.set_page(self.current_page_number)
            return

        self.editor.stop_editing()

        self.year = year
        self.data_path = self._get_year_path(year)
        self.isOriginal = isOriginal


        base_name = f"r{year}_s{page_number:03d}"
        img_file = os.path.join(self.data_path, base_name + ".jpg")
        txt_file = os.path.join(self.data_path, base_name + ".txt")
        new_txt_file = os.path.join(self.data_path, base_name + "_new.txt")

        self.current_base_name = base_name
        self.current_page_number = page_number
        self.current_txt_path = None

        if (os.path.exists(img_file)):
            if loadImage:
                self.main.imageViewer.load_image(img_file)
        else:
            QtWidgets.QMessageBox.warning(self.main, "Error", f"Cannot open image file:\n{img_file}")

        chosen_txt = None
        if not isOriginal and os.path.exists(new_txt_file):
            chosen_txt = new_txt_file
        elif os.path.exists(txt_file):
            chosen_txt = txt_file

        if chosen_txt:
            try:
                with open(chosen_txt, "r", encoding="utf-8") as f:
                    content = f.read()
                self.main.QTextEdit.setPlainText(content)
                self.last_loaded_text = content
                self.current_txt_path = chosen_txt
                self.unsaved_changes = False
                self.editor.stop_editing()
            except Exception as e:
                QtWidgets.QMessageBox.warning(self.main, "Error", f"Cannot open {chosen_txt}:\n{e}")
        else:
            self.main.QTextEdit.clear()
            self.last_loaded_text = ""
            self.current_txt_path = None
            self.unsaved_changes = False
            QtWidgets.QMessageBox.warning(self.main, "Error", f"Text file not found:\n{txt_file}")

        self.max_page = self.get_max_page(year)
        self.main.bottomBar.set_max_page(self.max_page)
        self.main.bottomBar.setEnabled(self.max_page > 0)
        self.main.bottomBar.set_page(page_number)

        self.editor.set_actions_enabled(True)




    def openImage(self) -> None:
        options = QFileDialog.Option.ReadOnly
        fileName, _ = QFileDialog.getOpenFileName(
            self.main, "Open Image", "",
            "Images (*.png *.jpeg *.jpg *.bmp *.gif);;All Files (*)",
            options=options
        )
        if fileName:
            self.main.imageViewer.load_image(fileName)

    def openText(self) -> None:
        if not self._confirm_unsaved_changes():
            return
        options = QFileDialog.Option.ReadOnly
        fileName, _ = QFileDialog.getOpenFileName(
            self.main, "Open Text File", "",
            "Text Files (*.txt *.log *.md);;All Files (*)",
            options=options
        )
        if fileName:
            try:
                with open(fileName, "r", encoding="utf-8") as f:
                    content = f.read()
                self.main.QTextEdit.setPlainText(content)
                self.last_loaded_text = content
                self.current_txt_path = fileName
                self.current_base_name = None
                self.current_page_number = None
                self.unsaved_changes = False
                self.editor.stop_editing()
                self.editor.set_actions_enabled(True)
            except Exception as e:
                QtWidgets.QMessageBox.warning(self.main, "Error", f"Cannot open {fileName}:\n{e}")

    def openContents(self) -> None:
        if self.contentsWindow is None or not self.contentsWindow.isVisible():
            self.contentsWindow = openContentsWindow(self.main)
            self.contentsWindow.destroyed.connect(self.onContentsClosed)
        else:
            self.contentsWindow.raise_()
            self.contentsWindow.activateWindow()

    def onContentsClosed(self):
        self.contentsWindow = None


    def closeEvent(self, event):
        if not self._confirm_unsaved_changes():
            if event is not None:
                event.ignore()
            return
        if self.contentsWindow is not None and self.contentsWindow.isVisible():
            self.contentsWindow.close()
        if event is not None:
            event.accept()
        QtWidgets.QApplication.quit()

    def increaseFont(self):
        print("increaseFont")
        text_edit = self.main.QTextEdit
        font = text_edit.font()
        current_size = font.pointSize()

        new_size = min(current_size + 1, 36)
        font.setPointSize(new_size)
        text_edit.setFont(font)

        self._updateFontButtons(new_size)

    def decreaseFont(self):
        print("decreaseFont")
        text_edit = self.main.QTextEdit
        font = text_edit.font()
        current_size = font.pointSize()

        new_size = max(current_size - 1, 8)
        font.setPointSize(new_size)
        text_edit.setFont(font)

        self._updateFontButtons(new_size)

    def resetFont(self):
        print("resetFont")
        text_edit = self.main.QTextEdit
        default_size = 12

        font = text_edit.font()
        font.setPointSize(default_size)
        text_edit.setFont(font)

        self.main.actionIncreaseFont.setEnabled(True)
        self.main.actionDecreaseFont.setEnabled(True)

    def _updateFontButtons(self, current_size: int):
        self.main.actionIncreaseFont.setEnabled(current_size < 36)
        self.main.actionDecreaseFont.setEnabled(current_size > 8)