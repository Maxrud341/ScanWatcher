import json
import os
from PyQt6 import QtCore, QtGui, QtWidgets

class FontSettingsWidget(QtWidgets.QFrame):
    def __init__(self, config_path: str = "conf.json", parent=None):
        super().__init__(parent)
        self.config_path = config_path

        self.setMinimumSize(460, 502)
        layout = QtWidgets.QGridLayout(self)

        self.config = {
            "font": "Arial",
            "size": 12,
            "bold": False,
            "italic": False,
            "underline": False
        }

        title = QtWidgets.QLabel("Font Settings")
        tfont = QtGui.QFont()
        tfont.setPointSize(11)
        tfont.setBold(True)
        title.setFont(tfont)
        title.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title, 0, 0, 1, 3)

        layout.addWidget(QtWidgets.QLabel("Fonts"), 1, 0)
        layout.addWidget(QtWidgets.QLabel("Style"), 1, 1)
        layout.addWidget(QtWidgets.QLabel("Size"), 1, 2)

        self.list_fonts = QtWidgets.QListWidget()
        self.list_fonts.setMaximumSize(250, 16777215)
        layout.addWidget(self.list_fonts, 2, 0, 2, 1)
        fonts = sorted(QtGui.QFontDatabase.families())
        self.list_fonts.addItems(fonts)

        self.list_sizes = QtWidgets.QListWidget()
        self.list_sizes.setMaximumSize(80, 16777215)
        layout.addWidget(self.list_sizes, 2, 2, 1, 1)
        self._sizes = ["8","9","10","11","12","14","16","18","20","22","24","26","28","32","36","40","48","56","64","72"]
        self.list_sizes.addItems(self._sizes)

        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setMaximumSize(200, 16777215)
        scroll_area.setWidgetResizable(True)
        scroll_widget = QtWidgets.QWidget()
        vbox = QtWidgets.QVBoxLayout(scroll_widget)

        self.check_bold = QtWidgets.QCheckBox("Bold")
        bold_font = QtGui.QFont()
        bold_font.setBold(True)
        self.check_bold.setFont(bold_font)

        self.check_italic = QtWidgets.QCheckBox("Italic")
        it_font = QtGui.QFont()
        it_font.setItalic(True)
        self.check_italic.setFont(it_font)

        self.check_underline = QtWidgets.QCheckBox("Underlined")
        un_font = QtGui.QFont()
        un_font.setUnderline(True)
        self.check_underline.setFont(un_font)

        vbox.addWidget(self.check_bold)
        vbox.addWidget(self.check_italic)
        vbox.addWidget(self.check_underline)
        scroll_area.setWidget(scroll_widget)
        layout.addWidget(scroll_area, 2, 1, 1, 1)

        frame_sample = QtWidgets.QFrame()
        grid_sample = QtWidgets.QGridLayout(frame_sample)
        self.line_sample = QtWidgets.QLineEdit("Sample")
        self.line_sample.setFixedSize(150, 150)
        self.line_sample.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        grid_sample.addWidget(self.line_sample, 0, 0)
        layout.addWidget(frame_sample, 3, 1, 1, 2)

        self.load_config()
        self._apply_config_to_ui()

        self.list_fonts.currentTextChanged.connect(self.update_sample)
        self.list_sizes.currentTextChanged.connect(self.update_sample)
        self.check_bold.stateChanged.connect(self.update_sample)
        self.check_italic.stateChanged.connect(self.update_sample)
        self.check_underline.stateChanged.connect(self.update_sample)

        self.update_sample()

    def _apply_config_to_ui(self):
        fonts = [self.list_fonts.item(i).text() for i in range(self.list_fonts.count())]
        if self.config.get("font") in fonts:
            self.list_fonts.setCurrentRow(fonts.index(self.config["font"]))

        if str(self.config.get("size")) in self._sizes:
            self.list_sizes.setCurrentRow(self._sizes.index(str(self.config["size"])))

        self.check_bold.setChecked(bool(self.config.get("bold", False)))
        self.check_italic.setChecked(bool(self.config.get("italic", False)))
        self.check_underline.setChecked(bool(self.config.get("underline", False)))

    def update_sample(self):
        font_name = self.list_fonts.currentItem().text() if self.list_fonts.currentItem() else "Arial"
        size = int(self.list_sizes.currentItem().text()) if self.list_sizes.currentItem() else 12
        bold = self.check_bold.isChecked()
        italic = self.check_italic.isChecked()
        underline = self.check_underline.isChecked()

        qfont = QtGui.QFont(font_name, size)
        qfont.setBold(bold)
        qfont.setItalic(italic)
        qfont.setUnderline(underline)
        self.line_sample.setFont(qfont)


        self.config.update({
            "font": font_name,
            "size": size,
            "bold": bold,
            "italic": italic,
            "underline": underline
        })

    def save_config(self, path: str = None):
        path = path or self.config_path
        try:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        except Exception:
            pass
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print("Error saving config:", e)

    def load_config(self):
        path = self.config_path
        if not os.path.exists(path):
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for k in list(self.config.keys()):
                if k in data:
                    self.config[k] = data[k]
        except Exception as e:
            print("Error loading config:", e)
