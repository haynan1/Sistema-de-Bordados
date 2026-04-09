from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter


@dataclass(frozen=True)
class StitchPoint:
    x: float
    y: float
    command: str
    color_index: int


class BaseRenderer(ABC):
    """Base strategy for painting embroidery data on a Qt canvas."""

    FALLBACK_COLORS = [
        "#2D6A4F",
        "#BC4749",
        "#355070",
        "#6D597A",
        "#CA6702",
        "#0077B6",
        "#9C6644",
        "#AE2012",
        "#5F0F40",
        "#3A86FF",
    ]

    def __init__(self, thread_colors: list[QColor] | None = None) -> None:
        self.thread_colors = thread_colors or []
        self.viewport = QRectF()
        self.design_bounds = QRectF()
        self.margin = 24.0
        self.rotation_degrees = 0.0
        self.zoom_factor = 1.0
        self.pan_offset = QPointF(0.0, 0.0)

    def set_thread_colors(self, thread_colors: list[QColor]) -> None:
        self.thread_colors = thread_colors

    def set_viewport(self, viewport: QRectF) -> None:
        self.viewport = QRectF(viewport)

    def set_design_bounds(self, bounds: QRectF) -> None:
        self.design_bounds = QRectF(bounds)

    def set_rotation(self, rotation_degrees: float) -> None:
        self.rotation_degrees = rotation_degrees

    def set_zoom(self, zoom_factor: float) -> None:
        self.zoom_factor = max(0.2, min(zoom_factor, 20.0))

    def set_pan_offset(self, pan_offset: QPointF) -> None:
        self.pan_offset = QPointF(pan_offset)

    def setup_canvas(self, painter: QPainter) -> None:
        painter.fillRect(self.viewport, QColor("#f8f7f2"))
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.TextAntialiasing, True)

    def transform_coordinates(self, stitches: Iterable[StitchPoint]) -> list[QPointF]:
        stitches = list(stitches)
        if not stitches or self.viewport.isEmpty():
            return []

        if self.design_bounds.isEmpty():
            xs = [item.x for item in stitches]
            ys = [item.y for item in stitches]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
        else:
            min_x = self.design_bounds.left()
            max_x = self.design_bounds.right()
            min_y = self.design_bounds.top()
            max_y = self.design_bounds.bottom()

        center_x = (min_x + max_x) / 2.0
        center_y = (min_y + max_y) / 2.0
        angle = math.radians(self.rotation_degrees)
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)

        rotated_points: list[tuple[float, float]] = []
        for stitch in stitches:
            dx = stitch.x - center_x
            dy = stitch.y - center_y
            rotated_x = dx * cos_angle - dy * sin_angle
            rotated_y = dx * sin_angle + dy * cos_angle
            rotated_points.append((rotated_x, rotated_y))

        rotated_xs = [point[0] for point in rotated_points]
        rotated_ys = [point[1] for point in rotated_points]
        rotated_min_x = min(rotated_xs)
        rotated_max_x = max(rotated_xs)
        rotated_min_y = min(rotated_ys)
        rotated_max_y = max(rotated_ys)

        width = max(rotated_max_x - rotated_min_x, 1.0)
        height = max(rotated_max_y - rotated_min_y, 1.0)
        drawable_width = max(self.viewport.width() - self.margin * 2, 1.0)
        drawable_height = max(self.viewport.height() - self.margin * 2, 1.0)
        scale = min(drawable_width / width, drawable_height / height) * self.zoom_factor

        offset_x = self.viewport.left() + (self.viewport.width() - width * scale) / 2.0 + self.pan_offset.x()
        offset_y = self.viewport.top() + (self.viewport.height() - height * scale) / 2.0 + self.pan_offset.y()

        transformed = []
        for rotated_x, rotated_y in rotated_points:
            px = offset_x + (rotated_x - rotated_min_x) * scale
            py = offset_y + (rotated_y - rotated_min_y) * scale
            transformed.append(QPointF(px, py))
        return transformed

    def color_for_index(self, color_index: int) -> QColor:
        if 0 <= color_index < len(self.thread_colors):
            return QColor(self.thread_colors[color_index])
        fallback = self.FALLBACK_COLORS[color_index % len(self.FALLBACK_COLORS)]
        return QColor(fallback)

    def draw_background_grid(self, painter: QPainter) -> None:
        painter.save()
        painter.setPen(QColor(0, 0, 0, 20))
        step = 24
        x = int(self.viewport.left())
        y = int(self.viewport.top())
        while x < int(self.viewport.right()):
            painter.drawLine(x, int(self.viewport.top()), x, int(self.viewport.bottom()))
            x += step
        while y < int(self.viewport.bottom()):
            painter.drawLine(int(self.viewport.left()), y, int(self.viewport.right()), y)
            y += step
        painter.restore()

    @abstractmethod
    def render(self, stitches: list[StitchPoint], painter: QPainter) -> None:
        raise NotImplementedError
