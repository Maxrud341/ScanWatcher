# page_controller.py
from PyQt6 import QtWidgets, QtGui, QtCore


class PageController(QtWidgets.QWidget):
    """
    Bottom control bar with two buttons and a QLineEdit.
    Buttons adjust the value in lineEdit by ±1.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(QtCore.QSize(782, 60))
        self.setMaximumSize(QtCore.QSize(16777215, 80))

        self.layout = QtWidgets.QHBoxLayout(self)
        self.layout.setContentsMargins(300, 0, 300, -1)

        # Left button
        self.pushButtonPrev = QtWidgets.QPushButton("<", self)
        self.pushButtonPrev.setMinimumSize(QtCore.QSize(50, 50))
        self.pushButtonPrev.setMaximumSize(QtCore.QSize(50, 50))
        self.layout.addWidget(self.pushButtonPrev)

        # Line edit for page/index input
        self.lineEdit = QtWidgets.QLineEdit(self)
        self.lineEdit.setMinimumSize(QtCore.QSize(50, 50))
        self.lineEdit.setMaximumSize(QtCore.QSize(50, 50))
        font = QtGui.QFont()
        font.setPointSize(12)
        self.lineEdit.setFont(font)
        self.lineEdit.setText("21")

        # Center text horizontally and vertically
        self.lineEdit.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignHCenter | QtCore.Qt.AlignmentFlag.AlignVCenter
        )

        # Allow only positive integers up to 4 digits
        self.validator = QtGui.QIntValidator(0, 9999, self)
        self.lineEdit.setValidator(self.validator)
        self.lineEdit.setMaxLength(4)

        self.layout.addWidget(self.lineEdit)

        # Right button
        self.pushButtonNext = QtWidgets.QPushButton(">", self)
        self.pushButtonNext.setMinimumSize(QtCore.QSize(50, 50))
        self.pushButtonNext.setMaximumSize(QtCore.QSize(50, 50))
        self.layout.addWidget(self.pushButtonNext)

        # Connect buttons to update lineEdit
        self.pushButtonPrev.clicked.connect(self.decrement)
        self.pushButtonNext.clicked.connect(self.increment)

    def increment(self):
        """Increase lineEdit value by 1, max 9999."""
        current = int(self.lineEdit.text() or "0")
        if current < 9999:
            self.lineEdit.setText(str(current + 1))

    def decrement(self):
        """Decrease lineEdit value by 1, min 0."""
        current = int(self.lineEdit.text() or "0")
        if current > 0:
            self.lineEdit.setText(str(current - 1))
