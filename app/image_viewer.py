from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QMessageBox, QComboBox, QTextBrowser
from PyQt6.QtGui import QImage, QPixmap, QPainter, QWheelEvent, QResizeEvent
from PyQt6.QtCore import Qt
import os
from PyQt6 import  QtGui

class ImageViewer(QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.base_scale: float | None = None

        self.event_controller = None

        self.mode_combo = QComboBox(self)
        self.mode_combo.addItems(["Obrázek", "Německý text", "Český text"])
        self.mode_combo.setCurrentIndex(0)
        self.mode_combo.setToolTip("Vyberte režim zobrazení")
        self.mode_combo.setEnabled(False)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        self.mode_combo.raise_()

        self.text_browser = QTextBrowser(self)
        self.text_browser.hide()
        self.text_browser.setReadOnly(True)
        self.text_browser.raise_()

        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)

        self.setScene(QGraphicsScene(self))
        self.pixmap_item: QGraphicsPixmapItem | None = None

        self.scale_factor: float = 1.0
        self.min_scale: float = 0.7
        self.max_scale: float = 7.0
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

    def get_event_controller(self):
        if self.event_controller is not None:
            return self.event_controller
        parent_window = self.parent()
        while parent_window and not hasattr(parent_window, "event_controller"):
            parent_window = parent_window.parent()
        self.event_controller = getattr(parent_window, "event_controller", None)
        return self.event_controller

    def _on_mode_changed(self):
        mode = self.mode_combo.currentText()
        print("Mode selected:", mode)
        if mode == "Obrázek":
            self._show_image_mode()
        else:
            ev = self.get_event_controller()
            if ev is None:
                QMessageBox.warning(self, "Chyba", "Event controller nenalezen.")
                self.mode_combo.setCurrentIndex(0)
                return
            base = getattr(ev, "current_base_name", None)
            data_path = getattr(ev, "data_path", None)
            if not base or not data_path:
                QMessageBox.warning(self, "Chyba", "Není vybrána stránka (current_base_name nebo data_path chybí).")
                self.mode_combo.setCurrentIndex(0)
                return
            if mode == "Německý text":
                txt_file = os.path.join(data_path, base + ".txt")
            else:
                txt_file = os.path.join(data_path + "_CZ", base + "_CZ" + ".txt")
            print("Text file path:", txt_file)
            self._show_text_file(txt_file)

    def _show_image_mode(self):
        self.text_browser.hide()
        if self.pixmap_item is not None:
            self.pixmap_item.setVisible(True)
            img_rect = self.pixmap_item.boundingRect()
            margin_w = self.viewport().width()
            margin_h = self.viewport().height()
            self.scene().setSceneRect(-margin_w, -margin_h, img_rect.width() + 2 * margin_w,
                                      img_rect.height() + 2 * margin_h)

            self.resetTransform()
            self.scale_factor = 1.0
            view_rect = self.viewport().rect()
            scale_x = view_rect.width() / img_rect.width()
            scale_y = view_rect.height() / img_rect.height()
            self.base_scale = min(scale_x, scale_y, 1.0) * 0.9
            total_scale = (self.base_scale or 1.0) * self.scale_factor
            self.scale(total_scale, total_scale)
            self.centerOn(img_rect.center())

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.mode_combo.raise_()

    def _show_text_file(self, path: str):
        if not os.path.exists(path):
            QMessageBox.warning(self, "Chyba", f"Soubor nenalezen:\n{path}")
            self.mode_combo.setCurrentIndex(0)
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            QMessageBox.warning(self, "Chyba", f"Nepodařilo se otevřít {path}:\n{e}")
            self.mode_combo.setCurrentIndex(0)
            return

        if self.pixmap_item is not None:
            self.pixmap_item.setVisible(False)

        self.text_browser.setPlainText(content)
        self.text_browser.show()
        self.text_browser.setGeometry(self.rect())
        self.text_browser.raise_()
        self.mode_combo.raise_()
        self.resetTransform()
        self.scale_factor = 1.0

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.apply_font_from_config()

    def apply_font_from_config(self):
        ev = self.get_event_controller()
        if ev is None:
            return

        config = getattr(ev, "_last_font_config", None)
        if config is None:
            try:
                import json
                with open("conf.json", "r", encoding="utf-8") as f:
                    config = json.load(f)
            except Exception as e:
                return

        font_name = config.get("font", "Arial")
        size = int(config.get("size", 12))
        bold = bool(config.get("bold", False))
        italic = bool(config.get("italic", False))
        underline = bool(config.get("underline", False))

        font = QtGui.QFont(font_name, size)
        font.setBold(bold)
        font.setItalic(italic)
        font.setUnderline(underline)

        self.text_browser.setFont(font)
        self.text_browser.setCurrentFont(font)

    def load_image(self, fileName: str) -> None:
        image = QImage(fileName)
        if image.isNull():
            QMessageBox.information(self, "Image Viewer", f"Nepodařilo se načíst {fileName}")
            return

        pixmap = QPixmap.fromImage(image)

        self.resetTransform()
        self.scale_factor = 1.0

        # if self.text_browser.isVisible():
        #     self.text_browser.hide()

        self.scene().clear()
        self.pixmap_item = QGraphicsPixmapItem(pixmap)
        self.scene().addItem(self.pixmap_item)

        img_rect = self.pixmap_item.boundingRect()
        margin_w = self.viewport().width()
        margin_h = self.viewport().height()
        self.scene().setSceneRect(-margin_w, -margin_h, img_rect.width() + 2 * margin_w,
                                  img_rect.height() + 2 * margin_h)

        view_rect = self.viewport().rect()
        scale_x = view_rect.width() / img_rect.width()
        scale_y = view_rect.height() / img_rect.height()
        self.base_scale = min(scale_x, scale_y, 1.0) * 0.9

        total_scale = (self.base_scale or 1.0) * self.scale_factor
        self.scale(total_scale, total_scale)
        self.centerOn(img_rect.center())
        self._on_mode_changed()
        self.mode_combo.setEnabled(True)
        self.mode_combo.raise_()

    def wheelEvent(self, event: QWheelEvent) -> None:
        if self.pixmap_item is None or self.mode_combo.currentText() != "Obrázek":
            return

        factor = 1.1 if event.angleDelta().y() > 0 else 0.9
        new_scale = self.scale_factor * factor
        if new_scale < self.min_scale or new_scale > self.max_scale:
            return

        self.scale(factor, factor)
        self.scale_factor = new_scale

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        margin = 8

        combo_w = self.mode_combo.sizeHint().width()
        combo_h = self.mode_combo.sizeHint().height()
        vp_rect = self.viewport().rect()
        self.mode_combo.setGeometry(margin, vp_rect.height() - combo_h - margin, combo_w, combo_h)
        self.mode_combo.raise_()

        if self.text_browser.isVisible():
            self.text_browser.setGeometry(self.rect())
            self.text_browser.raise_()
            self.mode_combo.raise_()
        elif self.pixmap_item is not None:
            img_rect = self.pixmap_item.boundingRect()
            if img_rect.width() <= 0 or img_rect.height() <= 0:
                return
            view_rect = self.viewport().rect()
            scale_x = view_rect.width() / img_rect.width()
            scale_y = view_rect.height() / img_rect.height()
            self.base_scale = min(scale_x, scale_y, 1.0) * 0.9
            total = (self.base_scale or 1.0) * self.scale_factor
            self.resetTransform()
            self.scale(total, total)
            self.mode_combo.raise_()