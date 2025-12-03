from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtGui import QIcon
import os


class TextEditorManager:
    def __init__(self, controller):
        self.controller = controller
        self.main = controller.main
        self.isEditing = False
        self.isTranslating = False

    def set_actions_enabled(self, enabled: bool):
        self.main.actionStartEditing.setEnabled(enabled)
        self.main.actionSaveChanges.setEnabled(enabled)
        self.main.actionDiscardChanges.setEnabled(enabled)
        self.main.actionOriginalView.setEnabled(enabled)
        self.main.actionToggleTranslate.setEnabled(enabled)

        self.main.QTextEdit.editButton.setEnabled(enabled)
        self.main.QTextEdit.viewButton.setEnabled(enabled)
        self.main.QTextEdit.translateButton.setEnabled(enabled)


    def start_editing(self):
        if self.isEditing:
            return
        self.isEditing = True
        self.main.QTextEdit.setReadOnly(False)
        self.main.statusbar.showMessage("Text editing enabled")
        self.main.QTextEdit.editButton.setIcon(QIcon("resourses/icons/diskette.png"))
        self.main.actionStartEditing.setText("Stop Editing")
        self.main.QTextEdit.editButton.clicked.disconnect()
        self.main.QTextEdit.editButton.clicked.connect(self.save_changes)

    def stop_editing(self):
        if not self.isEditing:
            return
        self.isEditing = False
        self.main.QTextEdit.setReadOnly(True)
        self.main.statusbar.showMessage("Text editing disabled")
        self.main.QTextEdit.editButton.setIcon(QIcon("resourses/icons/pencil.png"))
        self.main.actionStartEditing.setText("Start Editing")
        self.main.QTextEdit.editButton.clicked.disconnect()
        self.main.QTextEdit.editButton.clicked.connect(self.main.actionStartEditing.trigger)

    def _confirm_save_original(self) -> bool:
        if not getattr(self.controller, "isOriginal", False):
            return True

        reply = QMessageBox.question(
            self.main,
            "Edit Original Text",
            "If you save editing in original text, previous changes will be lost.\nDo you want to continue?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No |
            QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            return True
        else:
            return False


    def toggle_editing(self):
        if self.isEditing:
            self.stop_editing()
            return
        else:
            self.start_editing()

    def toggle_translate(self):
        if self.isTranslating:
            self.stop_translate()
        else:
            self.start_translate()

    def save_changes(self):
        if getattr(self.controller, "isOriginal", False):
            if not self._confirm_save_original():
                return

        try:
            text = self.main.QTextEdit.toPlainText()
        except Exception as e:
            QtWidgets.QMessageBox.warning(self.main, "Error", f"Cannot read text:\n{e}")
            return

        controller = self.controller

        if getattr(controller, 'isTranslated', False):
            if controller.current_base_name and controller.data_path:
                new_name = f"{controller.current_base_name}_CZ_new.txt"
                new_path = os.path.join(controller.data_path + "_CZ", new_name)
            elif controller.current_txt_path:
                base, ext = controller.current_txt_path.rsplit(".", 1)
                new_path = base + "_new." + ext
            else:
                QtWidgets.QMessageBox.warning(self.main, "Error", "No loaded file to save.")
                return
        else:
            if controller.current_base_name and controller.data_path:
                new_name = f"{controller.current_base_name}_new.txt"
                new_path = os.path.join(controller.data_path, new_name)
            elif controller.current_txt_path:
                base, ext = controller.current_txt_path.rsplit(".", 1)
                new_path = base + "_new." + ext
            else:
                QtWidgets.QMessageBox.warning(self.main, "Error", "No loaded file to save.")
                return

        try:
            dirpath = os.path.dirname(new_path)
            if not os.path.exists(dirpath):
                os.makedirs(dirpath, exist_ok=True)

            with open(new_path, "w", encoding="utf-8") as f:
                f.write(text)

            controller.unsaved_changes = False
            controller.last_loaded_text = text
            controller.current_txt_path = new_path
            controller.isOriginal = False

            self.exit_original_view()
            self.stop_editing()

            self.main.statusbar.showMessage(f"Saved to {os.path.basename(new_path)}")

        except Exception as e:
            QtWidgets.QMessageBox.warning(self.main, "Error", f"Cannot save file:\n{e}")

    def discard_changes(self):
        self.main.QTextEdit.setPlainText(self.controller.last_loaded_text)
        self.controller.unsaved_changes = False
        self.stop_editing()
        self.main.statusbar.showMessage("Text editing disabled")
        print("Discard Changes triggered")

    def on_text_changed(self):
        if not self.isEditing:
            return
        current = self.main.QTextEdit.toPlainText()
        self.controller.unsaved_changes = (current != self.controller.last_loaded_text)



    def toggle_original(self):
        controller = self.controller
        if getattr(controller, "isOriginal", False):
            self.exit_original_view()
        else:
            self.original_view()

    def original_view(self):
        controller = self.controller

        if not controller._confirm_unsaved_changes():
            return

        if controller.current_page_number is None or controller.year is None:
            QtWidgets.QMessageBox.warning(self.main, "Error", "No page is currently loaded.")
            return

        controller.isOriginal = True
        self.main.actionOriginalView.setText("Exit Original View")
        self.main.QTextEdit.viewButton.setIcon(QIcon("resourses/icons/eyebrow.png"))

        controller.load_page(
            controller.year,
            controller.current_page_number,
            isOriginal=True,
            loadImage=False,
            isTranslated = controller.isTranslated
        )

        self.main.statusbar.showMessage("You are viewing the original text.")

    def exit_original_view(self):
        controller = self.controller

        if not controller._confirm_unsaved_changes():
            return

        self.main.QTextEdit.viewButton.setIcon(QIcon("resourses/icons/view.png"))
        self.main.actionOriginalView.setText("View Original")
        controller.isOriginal = False
        if controller.year and controller.current_page_number:
            controller.load_page(controller.year, controller.current_page_number, isOriginal=False, loadImage=False, isTranslated = controller.isTranslated)
            self.main.statusbar.showMessage("Returned to edited version.")
        else:
            QtWidgets.QMessageBox.information(self.main, "Info", "No page is currently open.")

    def start_translate(self):
        controller = self.controller


        if controller.year is None or controller.current_page_number is None:
            QMessageBox.information(self.main, "Info", "No page is currently open.")
            return

        if not controller._confirm_unsaved_changes():
            return

        if self.isTranslating:
            return

        self.isTranslating = True
        try:
            self.main.actionToggleTranslate.setText("Stop Translate")
        except Exception:
            pass


        is_original = getattr(controller, "isOriginal", False)
        try:
            controller.load_page(
                controller.year,
                controller.current_page_number,
                isOriginal=is_original,
                loadImage=False,
                isTranslated = True
            )
            self.main.QTextEdit.translateButton.setText("CZ")
            self.main.statusbar.showMessage("Translation view enabled.")
        except Exception as e:
            QMessageBox.warning(self.main, "Error", f"Cannot switch to translate view:\n{e}")
            self.isTranslating = False

    def stop_translate(self):
        controller = self.controller

        if not self.isTranslating:
            return

        if not controller._confirm_unsaved_changes():
            return

        self.isTranslating = False
        try:
            self.main.actionToggleTranslate.setText("Translate")
        except Exception:
            pass

        is_original = getattr(controller, "isOriginal", False)
        try:
            controller.load_page(
                controller.year,
                controller.current_page_number,
                isOriginal=is_original,
                loadImage=False,
                isTranslated = False
            )
            self.main.QTextEdit.translateButton.setText("DE")
            self.main.statusbar.showMessage("Translation view disabled.")
        except Exception as e:
            QMessageBox.warning(self.main, "Error", f"Cannot exit translate view:\n{e}")
            self.isTranslating = True
