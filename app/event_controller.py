import os
import glob
import json
from PyQt6 import QtWidgets, QtGui, QtCore
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from PyQt6.QtGui import QShortcut, QKeySequence
from app.contents import openContentsWindow
from edit_controller import TextEditorManager
from settings import SettingsWindow
from PyQt6.QtGui import QFont, QTextCursor, QTextCharFormat

class EventController:
    def __init__(self, main):

        self.main = main
        self.settings_window = None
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
        self.isTranslated = False

        self.editor = TextEditorManager(self)

        self.main.actionOpenImage.triggered.connect(self.openImage)
        self.main.actionOpenText.triggered.connect(self.openText)
        self.main.actionOpenСontents.triggered.connect(self.openContents)

        self.main.actionStartEditing.triggered.connect(self.editor.toggle_editing)
        self.main.actionSaveChanges.triggered.connect(self.editor.save_changes)
        self.main.actionDiscardChanges.triggered.connect(self.editor.discard_changes)
        self.main.actionToggleTranslate.triggered.connect(self.editor.toggle_translate)

        self.main.actionOpenSettings.triggered.connect(self.open_settings)
        self.apply_font_config_at_startup()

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
        self.load_page(self.year, page_number, self.isOriginal, True ,self.isTranslated)

    def load_page(self, year: int, page_number: int, isOriginal: bool = False, loadImage: bool = True,
                  isTranslated: bool = False):
        if not self._confirm_unsaved_changes():
            if self.current_page_number is not None:
                self.main.bottomBar.set_page(self.current_page_number)
            return

        self.editor.stop_editing()

        self.year = year
        self.data_path = self._get_year_path(year)
        self.isOriginal = isOriginal
        self.isTranslated = isTranslated
        if not isTranslated: self.editor.stop_translate()
        else: self.editor.start_translate()

        base_name = f"r{year}_s{page_number:03d}"

        img_file = os.path.join(self.data_path, base_name + ".jpg")
        if not isTranslated:
            txt_file = os.path.join(self.data_path, base_name + ".txt")
            new_txt_file = os.path.join(self.data_path, base_name + "_new.txt")
        else:
            txt_file = os.path.join(self.data_path + "_CZ", base_name + "_CZ" + ".txt")
            new_txt_file = os.path.join(self.data_path + "_CZ", base_name + "_CZ" + "_new.txt")

        self.current_base_name = base_name
        self.current_page_number = page_number
        self.current_txt_path = None

        if os.path.exists(img_file):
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
            if not isTranslated:
                QtWidgets.QMessageBox.warning(self.main, "Error", f"Text file not found:\n{txt_file}")

        self.max_page = self.get_max_page(year)
        self.main.bottomBar.set_max_page(self.max_page)
        self.main.bottomBar.setEnabled(self.max_page > 0)
        self.main.bottomBar.set_page(page_number)

        self.editor.set_actions_enabled(True)

        translated_path = os.path.join(self.root_dir, "resourses", "data", f"r{year}_CZ")
        if os.path.exists(translated_path):
            self.main.actionToggleTranslate.setEnabled(True)
            self.main.QTextEdit.translateButton.setEnabled(True)
        else:
            self.isTranslated = False
            self.main.actionToggleTranslate.setEnabled(False)
            self.main.QTextEdit.translateButton.setEnabled(False)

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
                QtWidgets.QMessageBox.warning(self.main, "EWindowStateChangerror", f"Cannot open {fileName}:\n{e}")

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

    def open_settings(self):
        if self.settings_window is None or not self.settings_window.isVisible():
            self.settings_window = SettingsWindow(config_path="conf.json")
            self.settings_window.config_saved.connect(self.on_config_saved)
            self.settings_window.show()
            self.settings_window.raise_()
            self.settings_window.activateWindow()
        else:
            self.settings_window.raise_()
            self.settings_window.activateWindow()

    def on_config_saved(self, config):

        self._last_font_config = config.copy()

        if not hasattr(self.main, "QTextEdit") or self.main.QTextEdit is None:
            return

        try:
            font_name = config.get("font", "Arial")
            size = int(config.get("size", 12))
            bold = bool(config.get("bold", False))
            italic = bool(config.get("italic", False))
            underline = bool(config.get("underline", False))


            qfont = QFont(font_name, size)
            qfont.setBold(bold)
            qfont.setItalic(italic)
            qfont.setUnderline(underline)

            self.main.QTextEdit.setFont(qfont)
            try:
                self.main.QTextEdit.document().setDefaultFont(qfont)
            except Exception:
                pass

            cursor = QTextCursor(self.main.QTextEdit.document())
            cursor.beginEditBlock()
            cursor.select(QTextCursor.SelectionType.Document)
            char_fmt = QTextCharFormat()
            char_fmt.setFont(qfont)
            cursor.mergeCharFormat(char_fmt)
            cursor.endEditBlock()

            self.main.QTextEdit.setCurrentCharFormat(char_fmt)


        except Exception as e:
            print("[EventController] Error applying font to QTextEdit:", e)

        if self.main.imageViewer.text_browser.isVisible():
            self.main.imageViewer.apply_font_from_config()


    def apply_font_config_at_startup(self):
        config_path = "conf.json"
        if not os.path.exists(config_path):
            return
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
            self.on_config_saved(config)
        except Exception as e:
            print("Error loading font config at startup:", e)

    def highlight_text(self, text: str):
        if not text.strip():
            return

        editor = self.main.QTextEdit
        doc = editor.document()

        highlight_format = QtGui.QTextCharFormat()
        highlight_format.setBackground(QtGui.QColor("yellow"))
        highlight_format.setForeground(QtGui.QColor("black"))

        normal_format = QtGui.QTextCharFormat()
        normal_format.setBackground(QtGui.QBrush())
        normal_format.setForeground(QtGui.QColor("white"))

        matches = []
        cursor = QtGui.QTextCursor(doc)

        while True:
            cursor = doc.find(text, cursor)
            if cursor.isNull():
                break
            matches.append((cursor.selectionStart(), cursor.selectionEnd()))

        if not matches:
            return

        cursor = QtGui.QTextCursor(doc)
        cursor.beginEditBlock()
        for start, end in matches:
            cursor.setPosition(start)
            cursor.setPosition(end, QtGui.QTextCursor.MoveMode.KeepAnchor)
            cursor.mergeCharFormat(highlight_format)
        cursor.endEditBlock()

        def remove_highlight():
            cursor = QtGui.QTextCursor(doc)
            cursor.beginEditBlock()
            for start, end in matches:
                cursor.setPosition(start)
                cursor.setPosition(end, QtGui.QTextCursor.MoveMode.KeepAnchor)
                cursor.mergeCharFormat(normal_format)
            cursor.endEditBlock()

        QtCore.QTimer.singleShot(10 * 1000, remove_highlight)


