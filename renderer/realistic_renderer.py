from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen

from renderer.base_renderer import BaseRenderer, StitchPoint


class RealisticRenderer(BaseRenderer):
    """Embroidery renderer that favors a stitched-thread appearance."""

    def render(self, stitches: list[StitchPoint], painter: QPainter) -> None:
        self.setup_canvas(painter)
        points = self.transform_coordinates(stitches)
        if not points:
            return

        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)

        current_color = 0
        previous_point = None

        shadow_pen = QPen(QColor(0, 0, 0, 45))
        shadow_pen.setWidthF(4.4)
        shadow_pen.setCapStyle(Qt.RoundCap)
        shadow_pen.setJoinStyle(Qt.RoundJoin)

        fiber_pen = QPen()
        fiber_pen.setWidthF(3.2)
        fiber_pen.setCapStyle(Qt.RoundCap)
        fiber_pen.setJoinStyle(Qt.RoundJoin)

        highlight_pen = QPen()
        highlight_pen.setWidthF(1.4)
        highlight_pen.setCapStyle(Qt.RoundCap)
        highlight_pen.setJoinStyle(Qt.RoundJoin)

        for stitch, point in zip(stitches, points):
            if stitch.command == "color_change":
                current_color = stitch.color_index
                previous_point = None
                continue

            if stitch.command in {"jump", "trim"}:
                previous_point = None
                continue

            if stitch.command != "stitch":
                continue

            color_index = stitch.color_index if stitch.color_index >= 0 else current_color
            thread_color = self.color_for_index(color_index)

            if previous_point is not None:
                painter.setPen(shadow_pen)
                painter.drawLine(previous_point, point)

                fiber_pen.setColor(thread_color)
                painter.setPen(fiber_pen)
                painter.drawLine(previous_point, point)

                highlight = QColor(thread_color)
                highlight.setAlpha(110)
                highlight_pen.setColor(highlight)
                painter.setPen(highlight_pen)
                painter.drawLine(previous_point, point)
            else:
                painter.setPen(Qt.NoPen)
                painter.setBrush(thread_color)
                painter.drawEllipse(point, 1.8, 1.8)

            previous_point = point

        painter.restore()
