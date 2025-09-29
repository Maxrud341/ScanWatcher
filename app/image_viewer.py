# image_viewer.py
from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QMessageBox
from PyQt6.QtGui import QImage, QPixmap, QPainter, QWheelEvent, QResizeEvent
from PyQt6.QtCore import Qt


class ImageViewer(QGraphicsView):
    """
    QGraphicsView that supports:
      - drag panning
      - mouse-wheel zooming (anchor under mouse)
      - automatic fit-to-window on image load and widget resize
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.base_scale: float | None = None
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)

        # Always show scrollbars (kept as in original behavior)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)

        self.setScene(QGraphicsScene(self))
        self.pixmap_item: QGraphicsPixmapItem | None = None

        # scale_factor — relative zoom around base_scale (1.0 means no extra zoom)
        self.scale_factor: float = 1.0
        self.min_scale: float = 0.7
        self.max_scale: float = 7.0

        # keep the transformation anchor under the mouse for natural zooming
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

    def load_image(self, fileName: str) -> None:
        """Load image from file and fit it into the view."""
        image = QImage(fileName)
        if image.isNull():
            QMessageBox.information(self, "Image Viewer", f"Cannot load {fileName}")
            return

        pixmap = QPixmap.fromImage(image)

        # Reset previous transformations and relative zoom
        self.resetTransform()
        self.scale_factor = 1.0

        # create new pixmap item and reset the scene
        self.scene().clear()
        self.pixmap_item = QGraphicsPixmapItem(pixmap)
        self.scene().addItem(self.pixmap_item)

        # set scene rect with margins around the image
        margin_w = self.viewport().width()
        margin_h = self.viewport().height()
        self.scene().setSceneRect(
            -margin_w, -margin_h,
            pixmap.width() + 2 * margin_w,
            pixmap.height() + 2 * margin_h
        )

        view_rect = self.viewport().rect()
        img_rect = self.pixmap_item.boundingRect()

        scale_x = view_rect.width() / img_rect.width()
        scale_y = view_rect.height() / img_rect.height()
        # do not enlarge beyond 1.0 on load; leave a small margin
        self.base_scale = min(scale_x, scale_y, 1.0) * 0.9

        total_scale = (self.base_scale or 1.0) * self.scale_factor
        self.scale(total_scale, total_scale)

        # center view on image center
        self.centerOn(img_rect.center())

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Zoom in/out with mouse wheel — zoom is relative to base_scale."""
        if self.pixmap_item is None:
            return

        factor = 1.1 if event.angleDelta().y() > 0 else 0.9
        new_scale = self.scale_factor * factor
        if new_scale < self.min_scale or new_scale > self.max_scale:
            return

        # AnchorUnderMouse preserves correct focus while scaling
        self.scale(factor, factor)
        self.scale_factor = new_scale

    def resizeEvent(self, event: QResizeEvent) -> None:
        """
        Recompute base_scale on resize so that when scale_factor == 1.0
        the image still fits into the view. Keep the current relative zoom.
        """
        super().resizeEvent(event)
        if self.pixmap_item is None:
            return

        view_rect = self.viewport().rect()
        img_rect = self.pixmap_item.boundingRect()
        if img_rect.width() <= 0 or img_rect.height() <= 0:
            return

        scale_x = view_rect.width() / img_rect.width()
        scale_y = view_rect.height() / img_rect.height()
        self.base_scale = min(scale_x, scale_y, 1.0) * 0.9

        total = (self.base_scale or 1.0) * self.scale_factor
        self.resetTransform()
        self.scale(total, total)


