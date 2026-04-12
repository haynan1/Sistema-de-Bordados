from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QIcon,
    QKeySequence,
    QMouseEvent,
    QPainter,
    QPixmap,
    QShortcut,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListView,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QSplitter,
    QVBoxLayout,
    QWidget,
)
from pyembroidery import COLOR_CHANGE, END, JUMP, STITCH, TRIM, EmbPattern

from renderer.base_renderer import StitchPoint
from renderer.dotted_renderer import DottedRenderer
from renderer.realistic_renderer import RealisticRenderer

THUMBNAIL_SIZE = 140
THUMBNAIL_ITEM_WIDTH = 150
THUMBNAIL_ITEM_HEIGHT = 198


@dataclass
class EmbroideryDocument:
    stitches: list[StitchPoint]
    thread_colors: list[QColor]
    bounds: QRectF
    source_path: Path | None = None

    @property
    def stitch_count(self) -> int:
        return sum(1 for stitch in self.stitches if stitch.command == "stitch")

    @property
    def size_mm(self) -> tuple[float, float]:
        # pyembroidery exposes stitch coordinates in tenths of a millimeter.
        return (self.bounds.width() / 10.0, self.bounds.height() / 10.0)


@dataclass
class EmbroideryThumbnail:
    path: Path
    icon: QIcon
    document: EmbroideryDocument | None
    error: str | None = None


def format_dimension_cm(value_mm: float) -> str:
    value_cm = value_mm / 10.0
    rounded = round(value_cm)
    if abs(value_cm - rounded) < 0.05:
        return str(int(rounded))
    return f"{value_cm:.1f}".replace(".", ",")


def format_matrix_label(document: EmbroideryDocument | None) -> str | None:
    if document is None:
        return None

    width_mm, height_mm = document.size_mm
    smaller = min(width_mm, height_mm)
    larger = max(width_mm, height_mm)
    return f"Desenho {format_dimension_cm(smaller)}x{format_dimension_cm(larger)} cm"


def extract_nominal_hoop_label(path: Path) -> str | None:
    stem = path.stem
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*[xX]\s*(\d+(?:[.,]\d+)?)", stem)
    if match:
        first, second = match.groups()
        values = sorted((float(first.replace(",", ".")), float(second.replace(",", "."))))
        return f"Matriz {format_dimension_cm(values[0] * 10.0)}x{format_dimension_cm(values[1] * 10.0)} cm"

    match = re.search(r"(\d+(?:[.,]\d+)?)\s*CM\b", stem, re.IGNORECASE)
    if match:
        value_cm = float(match.group(1).replace(",", "."))
        return f"Matriz nominal {format_dimension_cm(value_cm * 10.0)} cm"

    return None


def build_thumbnail_label(path: Path, document: EmbroideryDocument | None) -> str:
    design_label = format_matrix_label(document)
    nominal_label = extract_nominal_hoop_label(path)

    if design_label is None and nominal_label is None:
        return path.name

    details = design_label or nominal_label
    return f"{path.name}\n{details}"


def build_thumbnail_tooltip(path: Path, thumbnail: EmbroideryThumbnail) -> str:
    if thumbnail.error:
        return thumbnail.error

    details = [str(path)]
    nominal_label = extract_nominal_hoop_label(path)
    design_label = format_matrix_label(thumbnail.document)

    if nominal_label is not None:
        details.append(nominal_label)
    if design_label is not None:
        details.append(design_label)

    if len(details) == 1:
        return str(path)
    return "\n".join(details)


def decode_command(command: int) -> str | None:
    mapping = {
        STITCH: "stitch",
        JUMP: "jump",
        COLOR_CHANGE: "color_change",
        TRIM: "trim",
        END: None,
    }
    return mapping.get(command)


def load_pes_document(path: str | Path) -> EmbroideryDocument:
    path = str(path)
    pattern = EmbPattern.static_read(path)
    stitches: list[StitchPoint] = []
    current_color = 0
    xs: list[float] = []
    ys: list[float] = []

    for _, x, y, command, *_ in pattern.get_as_stitches():
        decoded = decode_command(command)
        if decoded is None:
            continue

        xs.append(x)
        ys.append(y)

        if decoded == "color_change":
            current_color += 1
            stitches.append(StitchPoint(x=x, y=y, command=decoded, color_index=current_color))
            continue

        stitches.append(StitchPoint(x=x, y=y, command=decoded, color_index=current_color))

    if xs and ys:
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
    else:
        min_x = min_y = 0.0
        max_x = max_y = 1.0

    thread_colors = []
    for index in range(max(pattern.count_threads(), current_color + 1)):
        thread = pattern.get_thread_or_filler(index)
        thread_colors.append(QColor(thread.get_red(), thread.get_green(), thread.get_blue()))

    return EmbroideryDocument(
        stitches=stitches,
        thread_colors=thread_colors,
        bounds=QRectF(min_x, min_y, max(max_x - min_x, 1.0), max(max_y - min_y, 1.0)),
        source_path=Path(path),
    )


def render_document_pixmap(
    document: EmbroideryDocument,
    size: QSize,
    mode: str = "realistic",
    rotation: int = 0,
    zoom: float = 1.0,
    pan_offset: QPointF | None = None,
) -> QPixmap:
    pixmap = QPixmap(size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    renderer = DottedRenderer() if mode == "dotted" else RealisticRenderer()
    renderer.set_thread_colors(document.thread_colors)
    renderer.set_design_bounds(document.bounds)
    renderer.set_rotation(rotation)
    renderer.set_zoom(zoom)
    renderer.set_pan_offset(pan_offset or QPointF(0.0, 0.0))
    renderer.set_viewport(QRectF(0, 0, size.width(), size.height()))
    renderer.render(document.stitches, painter)

    painter.save()
    painter.setPen(QColor(0, 0, 0, 35))
    painter.drawRect(pixmap.rect().adjusted(0, 0, -1, -1))
    painter.restore()
    painter.end()
    return pixmap


def build_thumbnail(path: Path) -> EmbroideryThumbnail:
    try:
        document = load_pes_document(path)
    except Exception as exc:  # pragma: no cover - preview error path
        pixmap = QPixmap(THUMBNAIL_SIZE, THUMBNAIL_SIZE)
        pixmap.fill(QColor("#f8f7f2"))
        painter = QPainter(pixmap)
        painter.setPen(QColor("#a33d3d"))
        painter.drawRect(pixmap.rect().adjusted(0, 0, -1, -1))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "Erro\nPES")
        painter.end()
        return EmbroideryThumbnail(path=path, icon=QIcon(pixmap), document=None, error=str(exc))

    pixmap = render_document_pixmap(document, QSize(THUMBNAIL_SIZE, THUMBNAIL_SIZE))
    return EmbroideryThumbnail(path=path, icon=QIcon(pixmap), document=document)


class EmbroideryView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(320, 240)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.document: EmbroideryDocument | None = None
        self.mode = "dotted"
        self.rotation_degrees = 0
        self.zoom_factor = 1.0
        self.pan_offset = QPointF(0.0, 0.0)
        self._last_mouse_pos: QPoint | None = None
        self.renderers = {
            "dotted": DottedRenderer(),
            "realistic": RealisticRenderer(),
        }
        self._cache = QPixmap()
        self._cache_key: tuple[str, int, int, str | None, str, str, str, str] | None = None

    def set_document(self, document: EmbroideryDocument | None) -> None:
        self.document = document
        self.zoom_factor = 1.0
        self.pan_offset = QPointF(0.0, 0.0)
        self.invalidate_cache()
        self.update()

    def set_mode(self, mode: str) -> None:
        if mode == self.mode:
            return
        self.mode = mode
        self.invalidate_cache()
        self.update()

    def invalidate_cache(self) -> None:
        self._cache = QPixmap()
        self._cache_key = None

    def set_rotation(self, rotation_degrees: int) -> None:
        if rotation_degrees == self.rotation_degrees:
            return
        self.rotation_degrees = rotation_degrees
        self.invalidate_cache()
        self.update()

    def set_zoom(self, zoom_factor: float) -> None:
        clamped_zoom = max(0.2, min(zoom_factor, 20.0))
        if abs(clamped_zoom - self.zoom_factor) < 1e-6:
            return
        self.zoom_factor = clamped_zoom
        self.invalidate_cache()
        self.update()

    def reset_view(self) -> None:
        self.rotation_degrees = 0
        self.zoom_factor = 1.0
        self.pan_offset = QPointF(0.0, 0.0)
        self._last_mouse_pos = None
        self.invalidate_cache()
        self.update()

    def resizeEvent(self, event) -> None:  # noqa: N802
        self.invalidate_cache()
        super().resizeEvent(event)

    def _render_to_cache(self) -> None:
        width = max(self.width(), 1)
        height = max(self.height(), 1)
        source = str(self.document.source_path) if self.document and self.document.source_path else None
        cache_key = (
            self.mode,
            width,
            height,
            source,
            str(self.rotation_degrees),
            f"{self.zoom_factor:.4f}",
            f"{self.pan_offset.x():.2f}",
            f"{self.pan_offset.y():.2f}",
        )
        if self._cache_key == cache_key and not self._cache.isNull():
            return

        pixmap = QPixmap(width, height)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing, True)

        if self.document:
            renderer = self.renderers[self.mode]
            renderer.set_thread_colors(self.document.thread_colors)
            renderer.set_design_bounds(self.document.bounds)
            renderer.set_rotation(self.rotation_degrees)
            renderer.set_zoom(self.zoom_factor)
            renderer.set_pan_offset(self.pan_offset)
            renderer.set_viewport(QRectF(self.rect()))
            renderer.render(self.document.stitches, painter)
        else:
            painter.fillRect(self.rect(), QColor("#f8f7f2"))
            painter.setPen(QColor("#5c5c5c"))
            painter.drawText(self.rect(), Qt.AlignCenter, "Selecione um arquivo .PES na lateral ou abra um arquivo")

        painter.end()
        self._cache = pixmap
        self._cache_key = cache_key

    def paintEvent(self, event) -> None:  # noqa: N802
        self._render_to_cache()
        canvas = QPainter(self)
        if not self._cache.isNull():
            canvas.drawPixmap(0, 0, self._cache)
        canvas.end()
        super().paintEvent(event)

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802
        delta = event.angleDelta().y()
        if delta == 0:
            event.ignore()
            return

        factor = 1.15 if delta > 0 else 1 / 1.15
        self.set_zoom(self.zoom_factor * factor)
        event.accept()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self._last_mouse_pos = event.position().toPoint()
            self.setCursor(Qt.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._last_mouse_pos is not None and event.buttons() & Qt.LeftButton:
            current_pos = event.position().toPoint()
            delta = current_pos - self._last_mouse_pos
            self.pan_offset = QPointF(
                self.pan_offset.x() + float(delta.x()),
                self.pan_offset.y() + float(delta.y()),
            )
            self._last_mouse_pos = current_pos
            self.invalidate_cache()
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self._last_mouse_pos = None
            self.unsetCursor()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class MainWindow(QMainWindow):
    def __init__(self, initial_path: Path | None = None) -> None:
        super().__init__()
        self.setWindowTitle("Visualizador PES")
        self.resize(1320, 820)
        self.setMinimumSize(780, 520)

        self.thumbnail_cache: dict[Path, EmbroideryThumbnail] = {}
        self.current_folder: Path | None = None

        self.viewer = EmbroideryView()
        self.mode_selector = QComboBox()
        self.mode_selector.addItem("Pontilhado", userData="dotted")
        self.mode_selector.addItem("Bordado", userData="realistic")
        self.mode_selector.currentIndexChanged.connect(self.on_mode_changed)

        self.rotation_spin = QSpinBox()
        self.rotation_spin.setRange(-180, 180)
        self.rotation_spin.setSingleStep(15)
        self.rotation_spin.setSuffix("°")
        self.rotation_spin.valueChanged.connect(self.on_rotation_changed)

        rotate_left_button = QPushButton("Girar -90°")
        rotate_left_button.clicked.connect(lambda: self.rotation_spin.setValue(self.rotation_spin.value() - 90))

        rotate_right_button = QPushButton("Girar +90°")
        rotate_right_button.clicked.connect(lambda: self.rotation_spin.setValue(self.rotation_spin.value() + 90))

        reset_view_button = QPushButton("Resetar visualização")
        reset_view_button.clicked.connect(self.reset_view)

        fullscreen_button = QPushButton("Tela cheia")
        fullscreen_button.clicked.connect(self.toggle_fullscreen)

        open_button = QPushButton("Abrir .PES")
        open_button.clicked.connect(self.open_file)

        open_folder_button = QPushButton("Abrir pasta .PES")
        open_folder_button.clicked.connect(self.open_folder)

        self.info_label = QLabel("Nenhum arquivo carregado")
        self.info_label.setWordWrap(True)
        self.info_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.info_label.setStyleSheet("color: #4e4e4e; padding-left: 8px;")

        self.thumbnail_list = QListWidget()
        self.thumbnail_list.setViewMode(QListView.IconMode)
        self.thumbnail_list.setIconSize(QSize(THUMBNAIL_SIZE, THUMBNAIL_SIZE))
        self.thumbnail_list.setResizeMode(QListWidget.Adjust)
        self.thumbnail_list.setGridSize(QSize(THUMBNAIL_ITEM_WIDTH, THUMBNAIL_ITEM_HEIGHT))
        self.thumbnail_list.setSpacing(8)
        self.thumbnail_list.setWordWrap(True)
        self.thumbnail_list.itemClicked.connect(self.on_thumbnail_clicked)

        sidebar_label = QLabel("Miniaturas da pasta")
        sidebar_label.setStyleSheet("font-weight: 600;")

        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 8, 8, 8)
        sidebar_layout.setSpacing(8)
        sidebar_layout.addWidget(sidebar_label)
        sidebar_layout.addWidget(self.thumbnail_list)

        controls = QHBoxLayout()
        controls.addWidget(open_button)
        controls.addWidget(open_folder_button)
        controls.addWidget(QLabel("Modo:"))
        controls.addWidget(self.mode_selector)
        controls.addWidget(QLabel("Rotação:"))
        controls.addWidget(self.rotation_spin)
        controls.addWidget(rotate_left_button)
        controls.addWidget(rotate_right_button)
        controls.addWidget(reset_view_button)
        controls.addWidget(fullscreen_button)
        controls.addStretch(1)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)
        right_layout.addLayout(controls)
        right_layout.addWidget(self.info_label)
        right_layout.addWidget(self.viewer)

        splitter = QSplitter()
        splitter.addWidget(sidebar)
        splitter.addWidget(right_panel)
        splitter.setChildrenCollapsible(True)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([260, 1060])

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addWidget(splitter)

        self.setCentralWidget(container)
        QShortcut(QKeySequence("F11"), self, activated=self.toggle_fullscreen)

        if initial_path is not None:
            self.load_path(initial_path)

    def on_mode_changed(self, index: int) -> None:
        mode = self.mode_selector.itemData(index)
        self.viewer.set_mode(mode)

    def on_rotation_changed(self, value: int) -> None:
        self.viewer.set_rotation(value)

    def reset_view(self) -> None:
        self.rotation_spin.blockSignals(True)
        self.rotation_spin.setValue(0)
        self.rotation_spin.blockSignals(False)
        self.viewer.reset_view()

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
            return
        self.showFullScreen()

    def open_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecione um arquivo PES",
            str(self.current_folder or Path.home()),
            "Arquivos de bordado (*.pes)",
        )
        if path:
            self.load_path(Path(path))

    def open_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecione a pasta com arquivos PES",
            str(self.current_folder or Path.home()),
        )
        if not folder:
            return
        self.populate_thumbnails(Path(folder))

    def load_path(self, path: Path) -> None:
        normalized = path.expanduser().resolve()
        if not normalized.exists():
            QMessageBox.warning(self, "Arquivo não encontrado", f"Não encontrei: {path}")
            return

        if normalized.is_dir():
            self.populate_thumbnails(normalized)
            return

        self.show_single_file(normalized)
        self.open_document(normalized)

    def show_single_file(self, path: Path) -> None:
        path = path.expanduser().resolve()
        self.current_folder = path.parent

        thumbnail = self.thumbnail_cache.get(path)
        if thumbnail is None:
            thumbnail = build_thumbnail(path)
            self.thumbnail_cache[path] = thumbnail

        self.thumbnail_list.clear()
        item = QListWidgetItem(thumbnail.icon, build_thumbnail_label(path, thumbnail.document))
        item.setData(Qt.UserRole, str(path))
        item.setToolTip(build_thumbnail_tooltip(path, thumbnail))
        self.thumbnail_list.addItem(item)
        self.thumbnail_list.setCurrentItem(item)

    def populate_thumbnails(self, folder: Path) -> None:
        folder = folder.expanduser().resolve()
        self.current_folder = folder
        pes_files = sorted({pes_file.resolve() for pes_file in folder.glob("*.[pP][eE][sS]")})

        self.thumbnail_list.clear()
        if not pes_files:
            placeholder = QListWidgetItem("Nenhum .PES encontrado")
            placeholder.setFlags(Qt.NoItemFlags)
            self.thumbnail_list.addItem(placeholder)
            return

        for pes_file in pes_files:
            thumbnail = self.thumbnail_cache.get(pes_file)
            if thumbnail is None:
                thumbnail = build_thumbnail(pes_file)
                self.thumbnail_cache[pes_file] = thumbnail

            item = QListWidgetItem(thumbnail.icon, build_thumbnail_label(pes_file, thumbnail.document))
            item.setData(Qt.UserRole, str(pes_file))
            item.setToolTip(build_thumbnail_tooltip(pes_file, thumbnail))
            self.thumbnail_list.addItem(item)

    def select_thumbnail(self, path: Path) -> None:
        normalized = str(path.resolve())
        for index in range(self.thumbnail_list.count()):
            item = self.thumbnail_list.item(index)
            if item.data(Qt.UserRole) == normalized:
                self.thumbnail_list.setCurrentItem(item)
                self.thumbnail_list.scrollToItem(item)
                break

    def on_thumbnail_clicked(self, item: QListWidgetItem) -> None:
        path_data = item.data(Qt.UserRole)
        if not path_data:
            return
        self.open_document(Path(path_data))

    def open_document(self, path: Path) -> None:
        normalized = path.expanduser().resolve()
        thumbnail = self.thumbnail_cache.get(normalized)
        if thumbnail and thumbnail.document is not None:
            document = thumbnail.document
        else:
            try:
                document = load_pes_document(normalized)
            except Exception as exc:  # pragma: no cover - defensive UI path
                QMessageBox.critical(self, "Erro ao abrir arquivo", str(exc))
                return
            self.thumbnail_cache[normalized] = EmbroideryThumbnail(
                path=normalized,
                icon=QIcon(render_document_pixmap(document, QSize(THUMBNAIL_SIZE, THUMBNAIL_SIZE))),
                document=document,
            )

        self.viewer.set_document(document)
        self.update_info(document)
        self.select_thumbnail(normalized)

    def update_info(self, document: EmbroideryDocument) -> None:
        filename = document.source_path.name if document.source_path else "arquivo"
        colors = max((stitch.color_index for stitch in document.stitches), default=-1) + 1
        folder_text = str(document.source_path.parent) if document.source_path else ""
        nominal_label = extract_nominal_hoop_label(document.source_path) if document.source_path else None
        design_label = format_matrix_label(document) or "Desenho desconhecido"
        size_label = f"{nominal_label} | {design_label}" if nominal_label else design_label
        self.info_label.setText(
            f"{filename} | {size_label} | {document.stitch_count} pontos | {colors} cores | {len(document.stitches)} eventos | {folder_text}"
        )


def main() -> int:
    app = QApplication(sys.argv)
    initial_path = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else None
    window = MainWindow(initial_path=initial_path)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
