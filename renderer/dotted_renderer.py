from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen

from renderer.base_renderer import BaseRenderer, StitchPoint


class DottedRenderer(BaseRenderer):
    """Technical renderer that exposes every stitch and machine transition."""

    def __init__(self, thread_colors=None, show_point_numbers: bool = False) -> None:
        super().__init__(thread_colors)
        self.show_point_numbers = show_point_numbers

    def render(self, stitches: list[StitchPoint], painter: QPainter) -> None:
        self.setup_canvas(painter)
        self.draw_background_grid(painter)
        points = self.transform_coordinates(stitches)
        if not points:
            return

        line_pen = QPen()
        line_pen.setWidthF(1.0)
        line_pen.setCapStyle(Qt.RoundCap)
        line_pen.setJoinStyle(Qt.RoundJoin)

        jump_pen = QPen(QColor(130, 130, 130))
        jump_pen.setWidthF(1.0)
        jump_pen.setStyle(Qt.DashLine)

        current_color = 0
        previous_point = None
        stitch_counter = 0

        for stitch, point in zip(stitches, points):
            if stitch.command == "color_change":
                current_color = stitch.color_index
                previous_point = None
                continue

            if stitch.command == "trim":
                previous_point = None
                continue

            if stitch.command == "jump":
                if previous_point is not None:
                    painter.setPen(jump_pen)
                    painter.drawLine(previous_point, point)
                previous_point = point
                continue

            color = self.color_for_index(stitch.color_index if stitch.color_index >= 0 else current_color)
            line_pen.setColor(color)
            painter.setPen(line_pen)
            painter.setBrush(color)

            if previous_point is not None:
                painter.drawLine(previous_point, point)

            radius = 2.5
            painter.drawEllipse(point, radius, radius)

            if self.show_point_numbers:
                stitch_counter += 1
                painter.drawText(point.x() + 4, point.y() - 4, str(stitch_counter))

            previous_point = point
