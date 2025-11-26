from typing import Dict, List
from PyQt6 import QtCore, QtWidgets
import re
from functools import partial

def _filter_contents(data: Dict[int, List[Dict]], query: str) -> Dict[int, List[Dict]]:
    """Return chapters whose title contains query (case-insensitive)."""
    q = query.strip().lower()
    if not q:
        return {}
    filtered: Dict[int, List[Dict]] = {}
    for year, chapters in data.items():
        matches = [ch for ch in chapters if q in ch.get("title", "").lower()]
        if matches:
            filtered[year] = matches
    return filtered


def _clear_left(ui) -> None:
    """Remove all year buttons."""
    for btn in getattr(ui, "year_buttons", []):
        try:
            btn.deleteLater()
        except Exception:
            pass
    ui.year_buttons = []


def _clear_right(ui) -> None:
    """Remove all chapter buttons."""
    for btn in getattr(ui, "chapter_buttons", []):
        try:
            btn.deleteLater()
        except Exception:
            pass
    ui.chapter_buttons = []


def _restore_full(ui) -> None:
    """Restore the full UI listing."""
    _clear_left(ui)
    _clear_right(ui)
    if hasattr(ui, "add_year_buttons"):
        ui.add_year_buttons()


def _apply_filter(ui, query: str) -> None:
    if not hasattr(ui, "data"):
        return

    text = query.strip()
    if not text:
        _restore_full(ui)
        return

    filtered = _filter_contents(ui.data, text)
    _clear_right(ui)
    if not filtered:
        return

    pattern = re.compile(re.escape(text), re.IGNORECASE)

    for year, chapters in filtered.items():
        for ch in chapters:
            title = ch.get("title", "")
            page = ch.get("page", "")
            highlighted_title = pattern.sub(
                lambda m: f'<span style="background-color: yellow; color: black; font-weight: bold;">{m.group(0)}</span>',
                title
            )
            text_html = f"<b>{year} – {page}</b> – {highlighted_title}"

            btn = QtWidgets.QPushButton()
            btn.setFlat(True)
            btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
            btn.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)


            layout = QtWidgets.QHBoxLayout(btn)
            layout.setContentsMargins(6, 0, 3, 0)
            layout.setSpacing(0)

            lbl = QtWidgets.QLabel(text_html)
            lbl.setTextFormat(QtCore.Qt.TextFormat.RichText)
            lbl.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignVCenter)
            lbl.setWordWrap(False)
            lbl.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.NoTextInteraction)
            lbl.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
            lbl.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground, True)
            lbl.setStyleSheet("background: transparent;")

            layout.addWidget(lbl)
            btn.setMinimumHeight(lbl.sizeHint().height() + 4)
            btn.clicked.connect(partial(ui.chapter_clicked, year, page, title, text))
            print(1)

            ui.rightLayout.insertWidget(ui.rightLayout.count() - 1, btn)
            ui.chapter_buttons.append(btn)


class LineEditFilter(QtCore.QObject):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui

    def eventFilter(self, obj, event):
        if event.type() == QtCore.QEvent.Type.FocusIn:
            from contents_search import _apply_filter
            _apply_filter(self.ui, obj.text())
        return super().eventFilter(obj, event)


def bind_search(ui) -> None:
    if not hasattr(ui, "lineEdit"):
        raise AttributeError("UI instance has no 'lineEdit' attribute")

    ui.lineEdit.setPlaceholderText("Zadejte text pro hledání…")


    ui._search_timer = QtCore.QTimer()
    ui._search_timer.setSingleShot(True)
    ui._search_timer.setInterval(500)

    def on_text_changed(text):
        ui._search_timer.stop()
        ui._search_timer.timeout.connect(lambda: _apply_filter(ui, text))
        ui._search_timer.start()

    ui.lineEdit.textChanged.connect(on_text_changed)

    ui._lineEdit_filter = LineEditFilter(ui)
    ui.lineEdit.installEventFilter(ui._lineEdit_filter)




