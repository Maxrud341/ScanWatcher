# ui_mainwindow.py
from PyQt6 import QtCore, QtGui, QtWidgets
from image_viewer import ImageViewer
from page_controller import PageController


class Ui_MainWindow(object):
    """
    UI builder for the main window.
    Layout: resizable image viewer + text browser and bottom control bar.
    """
    def __init__(self):
        self.centralWidget = None
        self.verticalLayout = None
        self.topWidget = None
        self.topLayout = None
        self.widget_3 = None
        self.horizontalLayout_2 = None
        self.imageViewer = None
        self.textBrowser = None
        self.bottomBar = None
        self.menubar = None
        self.menuFile = None
        self.actionOpenImage = None
        self.actionOpenText = None
        self.statusbar = None
        self.splitter = None

    def setupUi(self, MainWindow: QtWidgets.QMainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(800, 650)
        self.centralWidget = QtWidgets.QWidget(MainWindow)
        self.verticalLayout = QtWidgets.QVBoxLayout(self.centralWidget)

        # Top area: image viewer + text browser
        self.topWidget = QtWidgets.QWidget(self.centralWidget)
        self.topLayout = QtWidgets.QHBoxLayout(self.topWidget)

        # Splitter
        self.splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal, self.topWidget)

        # Image viewer
        self.imageViewer = ImageViewer(self.splitter)
        self.imageViewer.setMinimumWidth(150)

        # Text browser
        self.textBrowser = QtWidgets.QTextBrowser(self.splitter)
        self.textBrowser.setHtml("<p>Hello World!</p>")
        self.textBrowser.setStyleSheet("font-size: 12pt;")
        self.textBrowser.setMinimumWidth(150)

        self.splitter.setSizes([400, 400])
        self.topLayout.addWidget(self.splitter)
        self.verticalLayout.addWidget(self.topWidget)

        # Bottom control bar (PageController)
        self.bottomBar = PageController(self.centralWidget)
        self.verticalLayout.addWidget(self.bottomBar)

        MainWindow.setCentralWidget(self.centralWidget)

        # Menu bar
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        self.menuFile = QtWidgets.QMenu(self.menubar)
        self.menuFile.setTitle("File")

        # Open Image action
        self.actionOpenImage = QtGui.QAction("Open Image", parent=MainWindow)
        self.menuFile.addAction(self.actionOpenImage)

        # Open Text action
        self.actionOpenText = QtGui.QAction("Open Text", parent=MainWindow)
        self.menuFile.addAction(self.actionOpenText)

        # Add File menu to menubar
        self.menubar.addAction(self.menuFile.menuAction())
        MainWindow.setMenuBar(self.menubar)

        # Status bar
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        MainWindow.setStatusBar(self.statusbar)

        # Ограничение движения сплиттера
        self.splitter.splitterMoved.connect(self.on_splitter_moved)

        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def on_splitter_moved(self, pos, index):
        min_left = self.imageViewer.minimumWidth()
        min_right = self.textBrowser.minimumWidth()
        total_width = self.splitter.width()

        if pos < min_left:
            self.splitter.moveSplitter(min_left, index)
        elif pos > total_width - min_right:
            self.splitter.moveSplitter(total_width - min_right, index)
