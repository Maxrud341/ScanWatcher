from PyQt6 import QtWidgets, QtGui, QtCore


class PageController(QtWidgets.QWidget):
    pageChanged = QtCore.pyqtSignal(int)

    def __init__(self, parent=None, max_page: int = 0):
        """Initialize page controller with buttons and input field."""
        super().__init__(parent)

        self.max_page = max_page
        self.current_page = 0

        self.setMinimumSize(QtCore.QSize(782, 60))
        self.setMaximumSize(QtCore.QSize(16777215, 80))
        self.setFixedHeight(67)

        self.layout = QtWidgets.QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, -1)

        # Add left stretch to center the buttons
        self.layout.addStretch(1)

        # Previous button
        self.pushButtonPrev = QtWidgets.QPushButton("<", self)
        self.pushButtonPrev.setMinimumSize(QtCore.QSize(50, 50))
        self.pushButtonPrev.setMaximumSize(QtCore.QSize(50, 50))
        self.layout.addWidget(self.pushButtonPrev)


        self.layout.addSpacing(10)

        # Page input field
        self.lineEdit = QtWidgets.QLineEdit(self)
        self.lineEdit.setMinimumSize(QtCore.QSize(50, 50))
        self.lineEdit.setMaximumSize(QtCore.QSize(50, 50))
        font = QtGui.QFont()
        font.setPointSize(12)
        self.lineEdit.setFont(font)
        self.lineEdit.setText(str(self.current_page))
        self.lineEdit.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignHCenter | QtCore.Qt.AlignmentFlag.AlignVCenter
        )

        # Only numeric input allowed
        self.validator = QtGui.QIntValidator(0, 9999, self)
        self.lineEdit.setValidator(self.validator)
        self.lineEdit.setMaxLength(4)
        self.layout.addWidget(self.lineEdit)


        self.layout.addSpacing(10)

        # Next button
        self.pushButtonNext = QtWidgets.QPushButton(">", self)
        self.pushButtonNext.setMinimumSize(QtCore.QSize(50, 50))
        self.pushButtonNext.setMaximumSize(QtCore.QSize(50, 50))
        self.layout.addWidget(self.pushButtonNext)

        # Add right stretch to center the buttons
        self.layout.addStretch(1)

        # Connect buttons
        self.pushButtonPrev.clicked.connect(self.decrement)
        self.pushButtonNext.clicked.connect(self.increment)

        # Handle Enter key in input field
        self.lineEdit.returnPressed.connect(self.page_entered)

        # Update button states initially
        self.update_buttons_state()

    def set_max_page(self, value: int):
        """Set maximum page number."""
        self.max_page = max(0, value)
        self.update_buttons_state()

    def set_page(self, value: int):
        """Set current page and update UI."""
        self.current_page = max(0, min(value, self.max_page))
        self.lineEdit.setText(str(self.current_page))
        self.update_buttons_state()

    def increment(self):
        """Go to next page if possible."""
        if self.current_page < self.max_page:
            self.set_page(self.current_page + 1)
            self.pageChanged.emit(self.current_page)

    def decrement(self):
        """Go to previous page if possible."""
        if self.current_page > 0:
            self.set_page(self.current_page - 1)
            self.pageChanged.emit(self.current_page)

    def page_entered(self):
        """Set page based on input field."""
        page = int(self.lineEdit.text() or 0)
        self.set_page(page)
        self.pageChanged.emit(self.current_page)

    def update_buttons_state(self):
        """Enable or disable navigation buttons at boundaries."""
        self.pushButtonPrev.setEnabled(self.current_page > 0)
        self.pushButtonNext.setEnabled(self.current_page < self.max_page)
