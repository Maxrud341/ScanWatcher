from PyQt6 import QtCore, QtWidgets
from contents_loader import load_contents



class Ui_Contents(object):
    def __init__(self):
        self.data = {}
        self.year_buttons = []
        self.chapter_buttons = []
        self.current_year = None        # сохраняем выбранный год

    def setupUi(self, Form):
        Form.setObjectName("Form")
        Form.resize(700, 600)                                # шире базовое окно
        self.horizontalLayout = QtWidgets.QHBoxLayout(Form)
        self.horizontalLayout.setContentsMargins(6, 6, 6, 6)
        self.horizontalLayout.setSpacing(8)

        # ==== ЛЕВАЯ ПАНЕЛЬ (годы) ====
        self.leftScrollArea = QtWidgets.QScrollArea(parent=Form)
        self.leftScrollArea.setMinimumWidth(150)             # фиксированная ширина
        self.leftScrollArea.setMaximumWidth(200)
        self.leftScrollArea.setWidgetResizable(True)

        self.leftWidget = QtWidgets.QWidget()
        self.leftLayout = QtWidgets.QVBoxLayout(self.leftWidget)
        self.leftLayout.setContentsMargins(6, 6, 6, 6)

        self.leftLayout.addItem(QtWidgets.QSpacerItem(
            20, 40,
            QtWidgets.QSizePolicy.Policy.Minimum,
            QtWidgets.QSizePolicy.Policy.Expanding
        ))

        self.leftScrollArea.setWidget(self.leftWidget)
        self.horizontalLayout.addWidget(self.leftScrollArea)

        # ==== ПРАВАЯ ПАНЕЛЬ (главы) ====
        self.rightScrollArea = QtWidgets.QScrollArea(parent=Form)
        self.rightScrollArea.setWidgetResizable(True)

        self.rightWidget = QtWidgets.QWidget()
        self.rightLayout = QtWidgets.QVBoxLayout(self.rightWidget)
        self.rightLayout.setContentsMargins(6, 6, 6, 6)
        self.rightLayout.setSpacing(4)

        self.rightLayout.addItem(QtWidgets.QSpacerItem(
            20, 40,
            QtWidgets.QSizePolicy.Policy.Minimum,
            QtWidgets.QSizePolicy.Policy.Expanding
        ))

        self.rightScrollArea.setWidget(self.rightWidget)
        self.horizontalLayout.addWidget(self.rightScrollArea, stretch=1)

        self.retranslateUi(Form)
        QtCore.QMetaObject.connectSlotsByName(Form)

        # Загрузка данных и кнопки лет
        self.data = load_contents()
        self.add_year_buttons()

    def add_year_buttons(self):
        for year in sorted(self.data.keys()):
            btn = QtWidgets.QPushButton(str(year))
            btn.clicked.connect(lambda checked, y=year: self.show_chapters(y))
            self.leftLayout.insertWidget(self.leftLayout.count() - 1, btn)
            self.year_buttons.append(btn)

    def show_chapters(self, year):
        self.current_year = year
        for btn in self.chapter_buttons:
            btn.deleteLater()
        self.chapter_buttons.clear()

        chapters = self.data.get(year, [])
        for chapter in chapters:
            title = chapter['title']
            page = chapter['page']
            btn = QtWidgets.QPushButton(f"{page} – {title}")
            btn.setStyleSheet("text-align: left; padding-left: 8px;")
            btn.clicked.connect(lambda checked, p=page, t=title: self.chapter_clicked(year, p, t))
            self.rightLayout.insertWidget(self.rightLayout.count() - 1, btn)
            self.chapter_buttons.append(btn)

    def chapter_clicked(self, year, page, title):
        print(f"Year {year} | Page {page}: {title}")
        self.main_window.load_page(year, page)

    def retranslateUi(self, Form):
        _translate = QtCore.QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "Contents"))


def openContentsWindow(main_window):
    window = QtWidgets.QWidget()
    window.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose, True)
    ui = Ui_Contents()
    ui.main_window = main_window
    ui.setupUi(window)
    window.show()
    return window


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    openContentsWindow()
    sys.exit(app.exec())
