from PyQt6 import QtCore, QtWidgets
from contents_loader import load_contents
from contents_search import bind_search


class Ui_Contents(object):
    def __init__(self):
        self.main_window = None
        self.data = {}
        self.year_buttons = []
        self.chapter_buttons = []
        self.current_year = None  # remember selected year

    def setupUi(self, Form):
        Form.setObjectName("Form")
        Form.resize(700, 600)

        # === Main vertical layout ===
        self.mainLayout = QtWidgets.QVBoxLayout(Form)
        self.mainLayout.setContentsMargins(6, 6, 6, 6)
        self.mainLayout.setSpacing(8)

        # === Top LineEdit (search/filter field) ===
        self.lineEdit = QtWidgets.QLineEdit(parent=Form)
        self.lineEdit.setPlaceholderText("Enter text to search or filter...")
        self.mainLayout.addWidget(self.lineEdit)

        # === Horizontal layout below the LineEdit ===
        self.horizontalLayout = QtWidgets.QHBoxLayout()
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setSpacing(8)

        # ==== LEFT PANEL ====
        self.leftScrollArea = QtWidgets.QScrollArea(parent=Form)
        self.leftScrollArea.setMinimumWidth(150)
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

        # ==== RIGHT PANEL ====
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

        # === Add horizontal layout to the main vertical layout ===
        self.mainLayout.addLayout(self.horizontalLayout)

        self.retranslateUi(Form)
        QtCore.QMetaObject.connectSlotsByName(Form)

        # === Load data and create year buttons ===
        self.data = load_contents()
        self.add_year_buttons()

        # Attach search handler from contents_search
        bind_search(self)

    def add_year_buttons(self):
        for year in sorted(self.data.keys()):
            btn = QtWidgets.QPushButton(str(year))
            btn.clicked.connect(lambda checked, y=year: self.show_chapters(y))

            btn_height = btn.sizeHint().height()
            btn.setMinimumHeight(btn_height + 4)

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

            btn_height = btn.sizeHint().height()
            btn.setMinimumHeight(btn_height + 4)

            self.rightLayout.insertWidget(self.rightLayout.count() - 1, btn)
            self.chapter_buttons.append(btn)

    def chapter_clicked(self, year, page, title):
        print(f"Year {year} | Page {page}: {title}")
        self.main_window.load_page(year, page)
        self.main_window.raise_()

    def retranslateUi(self, Form):
        _translate = QtCore.QCoreApplication.translate
        Form.setWindowTitle(_translate("Form", "Obsah"))


def openContentsWindow(main_window):
    window = QtWidgets.QWidget()
    window.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose, True)
    ui = Ui_Contents()
    ui.main_window = main_window
    ui.setupUi(window)
    window.show()
    return window
