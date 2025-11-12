import json
import os
from PyQt6 import QtWidgets, QtCore
from app.font_settings import FontSettingsWidget

CONFIG_PATH = "conf.json"

class SettingsWindow(QtWidgets.QMainWindow):
    config_saved = QtCore.pyqtSignal(dict)

    def __init__(self, config_path: str = CONFIG_PATH):
        super().__init__(parent=None)
        self.setWindowTitle("Settings")
        self.resize(800, 600)
        self.config_path = config_path
        self._emitted = False
        self._skip_close_confirmation = False

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        grid_main = QtWidgets.QGridLayout(central)

        self.list_settings = QtWidgets.QListWidget()
        self.list_settings.setMaximumWidth(200)
        self.list_settings.addItem("Font Settings")
        grid_main.addWidget(self.list_settings, 0, 0, 2, 1)

        line = QtWidgets.QFrame()
        line.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        line.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        grid_main.addWidget(line, 0, 1, 2, 1)

        self.font_widget = FontSettingsWidget(config_path=self.config_path)
        grid_main.addWidget(self.font_widget, 0, 2, 2, 1)

        button_frame = QtWidgets.QFrame()
        hbox = QtWidgets.QHBoxLayout(button_frame)
        hbox.setContentsMargins(0, 2, 0, 0)
        hbox.addStretch()
        self.btn_ok = QtWidgets.QPushButton("Ok")
        self.btn_cancel = QtWidgets.QPushButton("Cancel")
        self.btn_ok.setFixedSize(80, 25)
        self.btn_cancel.setFixedSize(80, 25)
        hbox.addWidget(self.btn_ok)
        hbox.addWidget(self.btn_cancel)
        grid_main.addWidget(button_frame, 2, 2, 1, 1)

        self.btn_ok.clicked.connect(self._on_ok)
        self.btn_cancel.clicked.connect(self.close)

        self.original_config = self._load_file_config()

    def _load_file_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _on_ok(self):
        self.font_widget.save_config(self.config_path)
        if not self._emitted:
            self.config_saved.emit(self.font_widget.config.copy())
            self._emitted = True
        self._skip_close_confirmation = True
        self.close()

    def closeEvent(self, event):
        if getattr(self, "_skip_close_confirmation", False):
            event.accept()
            return

        current_config = self.font_widget.config
        if current_config != self.original_config:
            msg = QtWidgets.QMessageBox(self)
            msg.setIcon(QtWidgets.QMessageBox.Icon.Warning)
            msg.setWindowTitle("Unsaved Changes")
            msg.setText("Configuration has changed. Do you want to save changes?")
            msg.setStandardButtons(
                QtWidgets.QMessageBox.StandardButton.Yes |
                QtWidgets.QMessageBox.StandardButton.No |
                QtWidgets.QMessageBox.StandardButton.Cancel
            )
            ret = msg.exec()

            if ret == QtWidgets.QMessageBox.StandardButton.Yes:
                self.font_widget.save_config(self.config_path)
                if not self._emitted:
                    self.config_saved.emit(current_config.copy())
                    self._emitted = True
                event.accept()
            elif ret == QtWidgets.QMessageBox.StandardButton.No:
                if not self._emitted:
                    self.config_saved.emit(current_config.copy())
                    self._emitted = True
                event.accept()
            else:
                event.ignore()
        else:
            if not self._emitted:
                self.config_saved.emit(current_config.copy())
                self._emitted = True
            event.accept()
