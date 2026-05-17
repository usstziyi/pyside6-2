# -*- coding: utf-8 -*-
"""
===============================================================================
统计面板控件 (StatisticsPanel)
===============================================================================

使用 QPainter 绘制统计图表的可复用面板组件。

显示内容：
  1. 总任务数
  2. 状态分布（待处理/进行中/已完成）— 水平条形图
  3. 完成率 — 圆形进度
  4. 优先级分布 — 饼图（简化）

设计：
  - 通过 QPainter 绘制所有图表（无需第三方库）
  - 响应式布局：随面板大小自动调整
  - 数据通过 update_stats(stats_dict) 方法更新
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QFontMetrics,
    QLinearGradient,
)
from PySide6.QtCore import Qt, QRectF
from typing import Optional


class StatisticsPanel(QWidget):
    """
    统计面板控件。

    使用 QPainter 自绘所有图表，无外部依赖。
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)

        # ── 统计数据 ──
        self._stats = {
            "total": 0,
            "pending": 0,
            "in_progress": 0,
            "completed": 0,
            "completion_rate": 0.0,
            "priority_high": 0,
            "priority_medium": 0,
            "priority_low": 0,
            "by_category": {},
        }

        # ── 颜色常量 ──
        self.COLOR_PENDING = QColor("#f9e2af")       # 待处理：黄色
        self.COLOR_PROGRESS = QColor("#89b4fa")      # 进行中：蓝色
        self.COLOR_COMPLETED = QColor("#a6e3a1")     # 已完成：绿色
        self.COLOR_HIGH = QColor("#f38ba8")           # 高优先级：红色
        self.COLOR_MEDIUM = QColor("#f9e2af")         # 中优先级：黄色
        self.COLOR_LOW = QColor("#a6adc8")            # 低优先级：灰色
        self.COLOR_BG = QColor("#313244")             # 图表背景
        self.COLOR_TEXT = QColor("#cdd6f4")           # 文字

    def update_stats(self, stats: dict):
        """
        更新统计数据并触发重绘。

        Args:
            stats: get_statistics() 返回的统计字典
        """
        self._stats = stats
        self.update()  # 触发 paintEvent

    def paintEvent(self, event):
        """重写绘制事件 — 绘制所有图表。"""
        if self._stats["total"] == 0:
            return self._paint_empty(event)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        margin = 12

        # ── 布局划分 ──
        # 左半部分：数值卡片 + 状态条形图
        # 右半部分：完成率圆环 + 优先级饼图
        left_w = int(w * 0.55)
        right_w = w - left_w

        # ── 左半部分 ──
        self._paint_summary_cards(painter, margin, margin, left_w - margin, 60)
        self._paint_status_bars(
            painter, margin, 80, left_w - 2 * margin, h - 100
        )

        # ── 右半部分 ──
        right_x = left_w + margin
        self._paint_completion_ring(painter, right_x, margin, right_w - 2 * margin, h - margin - 60)
        self._paint_priority_pie(
            painter, right_x, h - 70, right_w - 2 * margin, 60
        )

        painter.end()

    def _paint_empty(self, event):
        """绘制空状态提示。"""
        painter = QPainter(self)
        painter.setPen(QColor("#a6adc8"))
        font = QFont()
        font.setPointSize(14)
        painter.setFont(font)
        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignCenter,
            "📊 暂无任务数据\n添加任务后显示统计"
        )
        painter.end()

    def _paint_summary_cards(self, painter: QPainter, x: int, y: int, w: int, h: int):
        """
        绘制数值摘要卡片。

        横向排列三个卡片：待处理 / 进行中 / 已完成。
        """
        painter.save()

        card_w = (w - 16) / 3
        data = [
            ("⏳ 待处理", self._stats["pending"], self.COLOR_PENDING),
            ("🔄 进行中", self._stats["in_progress"], self.COLOR_PROGRESS),
            ("✅ 已完成", self._stats["completed"], self.COLOR_COMPLETED),
        ]

        for i, (label, value, color) in enumerate(data):
            card_x = x + i * (card_w + 8)

            # 卡片背景
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(color.red(), color.green(), color.blue(), 30))
            painter.drawRoundedRect(QRectF(card_x, y, card_w, h), 8, 8)

            # 数值
            font = QFont()
            font.setPointSize(20)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(color)
            painter.drawText(
                QRectF(card_x, y + 4, card_w, 28),
                Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
                str(value)
            )

            # 标签
            font.setPointSize(10)
            font.setBold(False)
            painter.setFont(font)
            painter.setPen(QColor("#a6adc8"))
            painter.drawText(
                QRectF(card_x, y + 38, card_w, 16),
                Qt.AlignmentFlag.AlignHCenter,
                label
            )

        painter.restore()

    def _paint_status_bars(self, painter: QPainter, x: int, y: int, w: int, h: int):
        """绘制状态分布水平条形图。"""
        painter.save()

        bar_h = 28
        spacing = 12

        items = [
            ("待处理", self._stats["pending"], self.COLOR_PENDING),
            ("进行中", self._stats["in_progress"], self.COLOR_PROGRESS),
            ("已完成", self._stats["completed"], self.COLOR_COMPLETED),
        ]
        total = self._stats["total"]

        for i, (label, value, color) in enumerate(items):
            bar_y = y + i * (bar_h + spacing)

            # 标签
            font = QFont()
            font.setPointSize(10)
            painter.setFont(font)
            fm = QFontMetrics(font)
            text_w = fm.horizontalAdvance(label) + 8
            painter.setPen(QColor("#a6adc8"))
            painter.drawText(QRectF(x, bar_y, text_w, bar_h),
                            Qt.AlignmentFlag.AlignVCenter, label)

            # 条形背景
            bg_rect = QRectF(x + 60, bar_y + 4, w - 70, bar_h - 8)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self.COLOR_BG)
            painter.drawRoundedRect(bg_rect, 4, 4)

            # 条形前景
            ratio = value / total if total > 0 else 0
            fg_rect = QRectF(x + 60, bar_y + 4, (w - 70) * ratio, bar_h - 8)

            # 渐变填充
            gradient = QLinearGradient(fg_rect.topLeft(), fg_rect.topRight())
            gradient.setColorAt(0.0, color.lighter(120))
            gradient.setColorAt(1.0, color)
            painter.setBrush(gradient)
            painter.drawRoundedRect(fg_rect, 4, 4)

            # 数值
            painter.setPen(QColor("#cdd6f4"))
            font.setBold(True)
            painter.setFont(font)
            val_text = f"{value} ({ratio*100:.0f}%)"
            painter.drawText(QRectF(x + 65, bar_y, w - 75, bar_h),
                            Qt.AlignmentFlag.AlignVCenter, val_text)

        painter.restore()

    def _paint_completion_ring(self, painter: QPainter, x: int, y: int, w: int, h: int):
        """绘制完成率环形图。"""
        painter.save()

        ring_size = min(w, h) - 20
        ring_x = x + (w - ring_size) / 2
        ring_y = y + (h - ring_size) / 2
        rect = QRectF(ring_x, ring_y, ring_size, ring_size)

        line_w = max(6, ring_size / 12)

        # 背景环
        pen = QPen(self.COLOR_BG, line_w, Qt.PenStyle.SolidLine)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(rect, 0, 360 * 16)

        # 完成弧
        rate = self._stats["completion_rate"]
        if rate > 0:
            pen.setColor(self.COLOR_COMPLETED)
            painter.setPen(pen)
            span = int(-rate / 100 * 360 * 16)
            painter.drawArc(rect, 90 * 16, span)

        # 中心文字
        font = QFont()
        font.setPointSize(max(10, int(ring_size / 6)))
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#cdd6f4"))

        text_rect = QRectF(x, y + ring_size * 0.3, w, ring_size * 0.3)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, f"{rate}%")

        # 标签
        font.setPointSize(max(8, int(ring_size / 12)))
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor("#a6adc8"))

        label_rect = QRectF(x, y + ring_size * 0.55, w, ring_size * 0.2)
        painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, "完成率")

        painter.restore()

    def _paint_priority_pie(self, painter: QPainter, x: int, y: int, w: int, h: int):
        """绘制优先级分布简化饼图。"""
        painter.save()

        items = [
            ("高", self._stats["priority_high"], self.COLOR_HIGH),
            ("中", self._stats["priority_medium"], self.COLOR_MEDIUM),
            ("低", self._stats["priority_low"], self.COLOR_LOW),
        ]
        total = sum(item[1] for item in items)

        legend_x = x
        item_w = w / 3

        for i, (label, value, color) in enumerate(items):
            ix = legend_x + i * item_w

            # 色块
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(QRectF(ix, y + 4, 12, 12), 3, 3)

            # 文字
            font = QFont()
            font.setPointSize(10)
            painter.setFont(font)
            painter.setPen(QColor("#a6adc8"))
            ratio = value / total * 100 if total > 0 else 0
            text = f"{label}优先级 {value} ({ratio:.0f}%)"
            painter.drawText(QRectF(ix + 18, y, item_w - 22, h),
                           Qt.AlignmentFlag.AlignVCenter, text)

        painter.restore()
