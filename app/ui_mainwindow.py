from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtWidgets import QApplication
from image_viewer import ImageViewer
from page_controller import PageController

class EditButtonTextEdit(QtWidgets.QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.editButton = QtWidgets.QPushButton(self)
        self.editButton.setIcon(QtGui.QIcon("resourses/icons/pencil.png"))
        self.editButton.setIconSize(QtCore.QSize(20, 20))
        self.editButton.setFixedSize(32, 32)
        self.editButton.setEnabled(False)
        self.editButton.raise_()

        self.viewButton = QtWidgets.QPushButton(self)
        self.viewButton.setIcon(QtGui.QIcon("resourses/icons/view.png"))
        self.viewButton.setIconSize(QtCore.QSize(20, 20))
        self.viewButton.setFixedSize(32, 32)
        self.viewButton.setEnabled(False)
        self.viewButton.raise_()

        self.translateButton = QtWidgets.QPushButton("DE", self)
        self.translateButton.setFixedSize(32, 32)
        self.translateButton.setEnabled(False)
        font = QApplication.font()
        font.setBold(True)
        self.translateButton.setFont(font)
        self.translateButton.setStyleSheet("color: black; font-weight: bold;")
        self.translateButton.setStyleSheet("QPushButton { padding: 5px; }")
        self.translateButton.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.editButton.move(5, self.height() - 37 - 15)
        self.viewButton.move(5, self.height() - 74 - 15)
        self.translateButton.move(5, self.height() - 111 - 15)

class Ui_MainWindow(object):
    def __init__(self):
        self.actionToggleTranslate = None
        self.actionSaveChanges = None
        self.actionStartEditing = None
        self.menuEdit = None
        self.centralWidget = None
        self.verticalLayout = None
        self.topWidget = None
        self.topLayout = None
        self.widget_3 = None
        self.horizontalLayout_2 = None
        self.imageViewer = None
        self.QTextEdit = None
        self.bottomBar = None
        self.menubar = None
        self.menuFile = None
        self.actionOpenImage = None
        self.actionOpenText = None
        self.actionOpenСontents = None
        self.statusbar = None
        self.splitter = None

    def setupUi(self, MainWindow: QtWidgets.QMainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(900, 700)
        self.centralWidget = QtWidgets.QWidget(MainWindow)
        self.verticalLayout = QtWidgets.QVBoxLayout(self.centralWidget)

        self.topWidget = QtWidgets.QWidget(self.centralWidget)
        self.topLayout = QtWidgets.QHBoxLayout(self.topWidget)

        self.splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal, self.topWidget)

        self.imageViewer = ImageViewer(self.splitter)
        self.imageViewer.setMinimumWidth(150)

        self.QTextEdit = EditButtonTextEdit(self.splitter)
        font = self.QTextEdit.font()
        font.setPointSize(12)
        self.QTextEdit.setFont(font)
        self.QTextEdit.setMinimumWidth(150)
        self.QTextEdit.setReadOnly(True)
        self.QTextEdit.document().setDefaultFont(font)


        self.splitter.setSizes([400, 400])
        self.topLayout.addWidget(self.splitter)
        self.verticalLayout.addWidget(self.topWidget)

        self.bottomBar = PageController(self.centralWidget)
        self.verticalLayout.addWidget(self.bottomBar)

        MainWindow.setCentralWidget(self.centralWidget)

        self.menubar = QtWidgets.QMenuBar(MainWindow)
        self.menuFile = QtWidgets.QMenu(self.menubar)
        self.menuFile.setTitle("File")

        self.actionOpenImage = QtGui.QAction("Open Image", parent=MainWindow)
        self.menuFile.addAction(self.actionOpenImage)

        self.actionOpenText = QtGui.QAction("Open Text", parent=MainWindow)
        self.menuFile.addAction(self.actionOpenText)

        self.actionOpenСontents = QtGui.QAction("Obsah", parent=MainWindow)
        self.menuFile.addAction(self.actionOpenСontents)

        self.menuEdit = QtWidgets.QMenu("Edit", MainWindow)
        MainWindow.menuBar().addMenu(self.menuEdit)

        self.actionStartEditing = QtGui.QAction("Start Editing", parent=MainWindow)
        self.QTextEdit.editButton.clicked.connect(lambda: self.actionStartEditing.trigger())
        self.menuEdit.addAction(self.actionStartEditing)

        self.actionToggleTranslate = QtGui.QAction("Translate", parent=MainWindow)
        self.QTextEdit.translateButton.clicked.connect(lambda: self.actionToggleTranslate.trigger())
        self.menuEdit.addAction(self.actionToggleTranslate)


        self.actionSaveChanges = QtGui.QAction("Save Changes", parent=MainWindow)
        self.menuEdit.addAction(self.actionSaveChanges)

        self.actionDiscardChanges = QtGui.QAction("Discard Changes", parent=MainWindow)
        self.menuEdit.addAction(self.actionDiscardChanges)

        self.menuOriginal = QtWidgets.QMenu("Original", MainWindow)
        self.menuEdit.addMenu(self.menuOriginal)


        self.actionOriginalView = QtGui.QAction("View Original", parent=MainWindow)
        self.menuOriginal.addAction(self.actionOriginalView)
        self.QTextEdit.viewButton.clicked.connect(lambda: self.actionOriginalView.trigger())

        # --- Settings menu ---
        self.menuSettings = QtWidgets.QMenu("Settings", self)
        self.actionOpenSettings = self.menuSettings.addAction("Open Settings")


        self.menubar.addAction(self.menuFile.menuAction())
        self.menubar.addAction(self.menuEdit.menuAction())
        self.menubar.addAction(self.menuSettings.menuAction())
        MainWindow.setMenuBar(self.menubar)

        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        MainWindow.setStatusBar(self.statusbar)

        self.splitter.splitterMoved.connect(self.on_splitter_moved)

        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def on_splitter_moved(self, pos, index):
        min_left = self.imageViewer.minimumWidth()
        min_right = self.QTextEdit.minimumWidth()
        total_width = self.splitter.width()

        if pos < min_left:
            self.splitter.moveSplitter(min_left, index)
        elif pos > total_width - min_right:
            self.splitter.moveSplitter(total_width - min_right, index)
