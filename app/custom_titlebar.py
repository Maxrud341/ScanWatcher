# from PyQt6 import QtCore, QtWidgets, QtGui
#
#
# def _make_icon(symbol: str, size: int = 14) -> QtGui.QIcon:
#     codepoints = {
#         "min":     "\uE921",
#         "max":     "\uE922",
#         "restore": "\uE923",
#         "close":   "\uE8BB",
#     }
#
#     font = QtGui.QFont("Segoe Fluent Icons", size)
#     if not QtGui.QFontInfo(font).exactMatch():
#         font = QtGui.QFont("Segoe MDL2 Assets", size)
#
#     scale = 4  # рисуем в 2x, выглядит чётко на любом DPI
#     px_size = 32 * scale
#
#     pixmap = QtGui.QPixmap(px_size, px_size)
#     pixmap.setDevicePixelRatio(scale)
#     pixmap.fill(QtCore.Qt.GlobalColor.transparent)
#
#     painter = QtGui.QPainter(pixmap)
#     painter.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing)
#     painter.setFont(font)
#     painter.setPen(QtGui.QColor("white"))
#     painter.drawText(
#         QtCore.QRect(0, 0, 32, 32),
#         QtCore.Qt.AlignmentFlag.AlignCenter,
#         codepoints[symbol]
#     )
#     painter.end()
#
#     return QtGui.QIcon(pixmap)
#
#
# class TitleBar(QtWidgets.QWidget):
#     def __init__(self, parent=None):
#         super().__init__(parent)
#         self._drag_pos = None
#         self.setFixedHeight(38)
#         self.setObjectName("titleBar")
#         self.setStyleSheet("""
#             #titleBar {
#                 background-color: #1e1e1e;
#             }
#             QPushButton {
#                 background: #1e1e1e;
#                 border: none;
#                 border-radius: 0;
#             }
#             QPushButton#minButton:hover,
#             QPushButton#maxButton:hover {
#                 background-color: #2d2d2d;
#             }
#             QPushButton#closeButton:hover {
#                 background-color: #e81123;
#             }
#         """)
#
#         layout = QtWidgets.QHBoxLayout(self)
#         layout.setContentsMargins(0, 0, 0, 0)
#         layout.setSpacing(0)
#
#         self.title_label = QtWidgets.QLabel()
#         self.title_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignVCenter | QtCore.Qt.AlignmentFlag.AlignLeft)
#         self.title_label.setContentsMargins(8, 0, 0, 0)
#         self.title_label.setStyleSheet("background: #1e1e1e; color: white;")
#         layout.addWidget(self.title_label)
#         layout.addStretch()
#
#         self.btn_min = QtWidgets.QPushButton()
#         self.btn_max = QtWidgets.QPushButton()
#         self.btn_close = QtWidgets.QPushButton()
#
#         self.btn_min.setObjectName("minButton")
#         self.btn_max.setObjectName("maxButton")
#         self.btn_close.setObjectName("closeButton")
#
#         button_size = QtCore.QSize(46, 38)
#         icon_size = QtCore.QSize(16, 16)
#         for btn in (self.btn_min, self.btn_max, self.btn_close):
#             btn.setFixedSize(button_size)
#             btn.setIconSize(icon_size)
#             btn.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
#
#         self.btn_min.setIcon(_make_icon("min"))
#         self.btn_max.setIcon(_make_icon("max"))
#         self.btn_close.setIcon(_make_icon("close"))
#
#         layout.addWidget(self.btn_min)
#         layout.addWidget(self.btn_max)
#         layout.addWidget(self.btn_close)
#
#         self.btn_min.clicked.connect(self.window().showMinimized)
#         self.btn_max.clicked.connect(self._toggle_max_restore)
#         self.btn_close.clicked.connect(self.window().close)
#
#     def set_title(self, text: str):
#         self.title_label.setText(text)
#
#     def _toggle_max_restore(self):
#         w = self.window()
#         if w.isMaximized():
#             w.showNormal()
#             self.btn_max.setIcon(_make_icon("max"))
#         else:
#             w.showMaximized()
#             self.btn_max.setIcon(_make_icon("restore"))
#
#     def mousePressEvent(self, event: QtGui.QMouseEvent):
#         if event.button() == QtCore.Qt.MouseButton.LeftButton:
#             self._drag_pos = event.globalPosition().toPoint()
#
#     def mouseMoveEvent(self, event: QtGui.QMouseEvent):
#         if self._drag_pos and event.buttons() & QtCore.Qt.MouseButton.LeftButton:
#             delta = event.globalPosition().toPoint() - self._drag_pos
#             self.window().move(self.window().pos() + delta)
#             self._drag_pos = event.globalPosition().toPoint()
#
#     def mouseDoubleClickEvent(self, event: QtGui.QMouseEvent):
#         if event.button() == QtCore.Qt.MouseButton.LeftButton:
#             self._toggle_max_restore()
#
#     def mouseReleaseEvent(self, event: QtGui.QMouseEvent):
#         self._drag_pos = None
#
#     def paintEvent(self, event):
#         painter = QtGui.QPainter(self)
#         painter.fillRect(self.rect(), QtGui.QColor("#1e1e1e"))