#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
Unit 10: 绘图与自定义控件 — 仪表盘示例
===============================================================================

本文件演示了 PySide6 中 QPainter 绘图系统和自定义控件的高级用法，
并构建了一个交互式仪表盘界面。

覆盖知识点：
  1. QPainter 基础（画线、矩形、椭圆、圆弧、多边形、文本）
  2. 画笔 QPen（颜色、宽度、样式、端点、连接）
  3. 画刷 QBrush（颜色、渐变、纹理）
  4. 渐变 QLinearGradient, QRadialGradient, QConicalGradient
  5. 坐标变换（translate, rotate, scale, shear）
  6. 抗锯齿与渲染提示（RenderHint）
  7. paintEvent 重写
  8. 自定义控件（带 QSS 属性支持）：
     - 圆形进度指示器 (CircularProgressBar)
     - LED 指示灯 (LedIndicator)
     - 开关按钮 / Toggle Switch (ToggleSwitch)
     - 评级星星控件 (StarRating)
  9. 使用 Q_PROPERTY 让自定义属性支持 QSS
  10. 构建仪表盘：速度表盘、进度环、LED 指示灯、开关控制

运行方式：
    python main.py

作者：PySide6 QSS 课程
===============================================================================
"""

import sys
import math
from enum import Enum
from typing import Optional

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QSlider,
    QSpinBox,
    QDial,
    QPushButton,
    QCheckBox,
    QSizePolicy,
)
from PySide6.QtGui import (
    QPainter,
    QPen,
    QBrush,
    QColor,
    QFont,
    QFontMetrics,
    QLinearGradient,
    QRadialGradient,
    QConicalGradient,
    QPolygonF,
    QPainterPath,
    QTransform,
    QPixmap,
    QPaintEvent,
    QMouseEvent,
    QResizeEvent,
)
from PySide6.QtCore import (
    Qt,
    QTimer,
    QPointF,
    QRectF,
    QSize,
    QEasingCurve,
    QPropertyAnimation,
    Property,
    Signal,
    QRect,
    QLineF,
)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  QSS 样式表 — 仪表盘主题                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

DASHBOARD_STYLE = """
/* ── 全局 ── */
* {
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #1a1a2e;
}

/* ── 分组框 ── */
QGroupBox {
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    margin-top: 16px;
    padding: 16px 12px 12px 12px;
    font-size: 14px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0px 8px;
    color: #89b4fa;
}

/* ── 标签 ── */
QLabel {
    color: #a6adc8;
}

/* ── 滑块 ── */
QSlider::groove:horizontal {
    background: #313244;
    height: 6px;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #89b4fa;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}

QSlider::sub-page:horizontal {
    background: #89b4fa;
    border-radius: 3px;
}

/* ── 数值输入框 ── */
QSpinBox {
    background: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px 8px;
}

QSpinBox:focus {
    border-color: #89b4fa;
}

/* ── 拨盘 ── */
QDial {
    background: transparent;
}

/* ── 按钮 ── */
QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: none;
    border-radius: 4px;
    padding: 6px 16px;
}

QPushButton:hover {
    background-color: #585b70;
}

QPushButton:pressed {
    background-color: #6c7086;
}

/* ── 复选框 ── */
QCheckBox {
    color: #cdd6f4;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px solid #45475a;
    border-radius: 3px;
    background: #313244;
}

QCheckBox::indicator:checked {
    background: #89b4fa;
    border-color: #89b4fa;
}
"""


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义控件 1: 圆形进度指示器 (CircularProgressBar)                         ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class CircularProgressBar(QWidget):
    """
    圆形进度指示器。

    使用 QPainter 绘制弧形（arc）实现的进度环。
    通过 Q_PROPERTY 暴露 value、color 等属性，使其可通过 QSS 设置。

    Q_PROPERTY 宏让自定义属性支持：
    - 属性动画（QPropertyAnimation）
    - 样式表（QSS）
    - 属性编辑器（Qt Designer）
    """

    # ── Q_PROPERTY 声明 ──
    # Q_PROPERTY(type name READ getter WRITE setter NOTIFY signal)
    # 注意：类变量注解和 Property() 配合使用
    valueChanged = Signal(int)      # 值变化信号

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        # ── 内部属性 ──
        self._value: int = 0           # 当前值 (0-100)
        self._minimum: int = 0         # 最小值
        self._maximum: int = 100       # 最大值
        self._color: QColor = QColor("#89b4fa")   # 进度条颜色
        self._bg_color: QColor = QColor("#313244")# 背景环颜色
        self._text_color: QColor = QColor("#cdd6f4")  # 文字颜色
        self._line_width: int = 8      # 环宽度
        self._show_text: bool = True   # 是否显示百分比文字

        # 设置最小尺寸
        self.setMinimumSize(80, 80)

        # 属性动画（平滑过渡）
        self._animation = QPropertyAnimation(self, b"_animated_value")
        self._animation.setDuration(600)  # 动画时长 600ms
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animated_value: float = 0.0

    # ═══════════════════════════════════════════════════════════════════
    #  属性定义（getter / setter）
    # ═══════════════════════════════════════════════════════════════════

    def get_value(self) -> int:
        """获取当前值。"""
        return self._value

    def set_value(self, value: int):
        """
        设置当前值（带动画过渡）。

        使用 QPropertyAnimation 让数值平滑过渡，
        而非直接赋值，视觉效果更流畅。
        """
        value = max(self._minimum, min(self._maximum, value))
        if value != self._value:
            self._value = value
            # 启动动画：从当前动画值过渡到目标值
            self._animation.stop()
            self._animation.setStartValue(self._animated_value)
            self._animation.setEndValue(float(value))
            self._animation.start()
            self.valueChanged.emit(value)

    def get_animated_value(self) -> float:
        return self._animated_value

    def set_animated_value(self, val: float):
        """动画中间值（由 QPropertyAnimation 驱动）。"""
        self._animated_value = val
        self.update()  # 触发重绘

    def get_color(self) -> QColor:
        return self._color

    def set_color(self, color: QColor):
        """设置进度环颜色（支持 QSS 设置）。"""
        self._color = color
        self.update()

    def get_line_width(self) -> int:
        return self._line_width

    def set_line_width(self, width: int):
        self._line_width = width
        self.update()

    def get_show_text(self) -> bool:
        return self._show_text

    def set_show_text(self, show: bool):
        self._show_text = show
        self.update()

    # ── 声明为 Qt Property（使 QSS 可访问） ──
    # Property(type, fget, fset, ...) 等同于 C++ 中的 Q_PROPERTY
    animated_value = Property(float, get_animated_value, set_animated_value)

    # ═══════════════════════════════════════════════════════════════════
    #  绘制
    # ═══════════════════════════════════════════════════════════════════

    def paintEvent(self, event: QPaintEvent):
        """
        重写 paintEvent 进行自定义绘制。

        QPainter 绘图流程：
        1. 创建 QPainter 实例（传入绘图设备）
        2. 设置画笔 QPen（轮廓）
        3. 设置画刷 QBrush（填充）
        4. 调用绘制函数
        5. 销毁 QPainter（自动，由上下文管理器处理）

        关键概念：
        - 抗锯齿 (Antialiasing)：平滑边缘
        - 坐标系统：左上角为 (0, 0)，x 向右，y 向下
        """
        painter = QPainter(self)

        # ── 渲染提示 ──
        # RenderHint.Antialiasing — 抗锯齿，让线条和文字边缘平滑
        # RenderHint.TextAntialiasing — 文字抗锯齿
        # RenderHint.SmoothPixmapTransform — 图像缩放平滑
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 计算绘制区域
        width = self.width()
        height = self.height()
        side = min(width, height)
        # 留出线宽一半的边距，防止圆弧被裁剪
        margin = self._line_width / 2 + 2
        rect = QRectF(margin, margin, side - 2 * margin, side - 2 * margin)

        # ── 第 1 步：绘制背景环 ──
        pen = QPen(self._bg_color, self._line_width, Qt.PenStyle.SolidLine)
        # 设置端点样式：RoundCap（圆角端点）、FlatCap（平头）、SquareCap（方头）
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)  # 不填充
        # drawArc 参数：矩形区域, 起始角度(1/16度), 跨度角度(1/16度)
        # 角度单位是 1/16 度，所以 360° = 360 * 16 = 5760
        painter.drawArc(rect, 0, 360 * 16)

        # ── 第 2 步：绘制进度弧 ──
        # 计算角度：270° 起始（顶部），顺时针绘制
        # span_angle 为负表示逆时针方向
        percentage = self._animated_value / self._maximum
        if percentage > 0:
            pen.setColor(self._color)
            # 创建渐变色画笔
            # gradient = QConicalGradient(rect.center(), 270)  # 锥形渐变
            # gradient.setColorAt(0.0, QColor("#89b4fa"))
            # gradient.setColorAt(0.5, QColor("#cba6f7"))
            # gradient.setColorAt(1.0, QColor("#89b4fa"))
            # pen.setBrush(QBrush(gradient))
            painter.setPen(pen)
            # 角度计算：Qt 中 3 点钟方向为 0°，所以 12 点方向 = 90°
            # 从 90° 开始，逆时针绘制（负角度）
            span = int(-percentage * 360 * 16)
            painter.drawArc(rect, 90 * 16, span)

        # ── 第 3 步：绘制中心文字 ──
        if self._show_text:
            painter.setPen(QPen(self._text_color))
            font = QFont()
            font.setPointSize(max(8, int(side / 6)))
            font.setBold(True)
            painter.setFont(font)
            text = f"{int(self._animated_value)}%"
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)

        painter.end()


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义控件 2: LED 指示灯 (LedIndicator)                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class LedState(Enum):
    """LED 状态枚举。"""
    OFF = "off"
    ON = "on"
    WARNING = "warning"


class LedIndicator(QWidget):
    """
    LED 指示灯控件。

    演示要点：
    - QRadialGradient 径向渐变（中心亮、边缘暗的立体效果）
    - 使用 QPainter.drawEllipse 绘制圆形
    - Q_PROPERTY 暴露 state 属性支持 QSS
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        self._state: LedState = LedState.OFF     # 当前状态
        self._size: int = 20                     # 直径（像素）
        self._label: str = ""                    # 标签文字

        self.setMinimumSize(40, 30)
        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed
        )

    def get_state(self) -> str:
        """获取状态（返回字符串便于 QSS 使用）。"""
        return self._state.value

    def set_state(self, state: str):
        """设置状态（"off" / "on" / "warning"）。"""
        try:
            self._state = LedState(state)
        except ValueError:
            self._state = LedState.OFF
        self.update()

    def get_led_size(self) -> int:
        return self._size

    def set_led_size(self, size: int):
        self._size = size
        self.update()

    def get_label(self) -> str:
        return self._label

    def set_label(self, label: str):
        self._label = label
        self.update()

    def sizeHint(self) -> QSize:
        """建议尺寸。"""
        return QSize(self._size + 40, self._size + 20)

    def paintEvent(self, event: QPaintEvent):
        """绘制 LED 灯（圆形 + 径向渐变立体效果）。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # ── 计算 LED 位置 ──
        led_rect = QRectF(
            (self.width() - self._size) / 2,
            4,
            self._size,
            self._size
        )

        # ── 根据状态选择颜色 ──
        color_map = {
            LedState.OFF: QColor("#45475a"),     # 灰色
            LedState.ON: QColor("#a6e3a1"),      # 绿色
            LedState.WARNING: QColor("#fab387"), # 橙色
        }
        base_color = color_map[self._state]

        # ── 径向渐变 (QRadialGradient) ──
        # 从中心到边缘，中心亮、边缘暗 → 产生立体发光效果
        center = led_rect.center()
        radius = self._size / 2
        gradient = QRadialGradient(
            center - QPointF(radius * 0.3, radius * 0.3),  # 高光偏移
            radius,
            center
        )
        # setColorAt(position, color) — position 0.0（中心）~ 1.0（边缘）
        gradient.setColorAt(0.0, base_color.lighter(180))   # 高光
        gradient.setColorAt(0.3, base_color.lighter(130))
        gradient.setColorAt(0.7, base_color)
        gradient.setColorAt(1.0, base_color.darker(200))    # 边缘暗

        # ── 绘制 LED ──
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(led_rect)

        # ── 绘制标签 ──
        if self._label:
            painter.setPen(QColor("#a6adc8"))
            font = QFont()
            font.setPointSize(9)
            painter.setFont(font)
            label_rect = QRectF(0, self._size + 6, self.width(), 16)
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignHCenter, self._label)

        painter.end()

    # 声明 Qt Property
    state = Property(str, get_state, set_state)
    led_size = Property(int, get_led_size, set_led_size)
    label = Property(str, get_label, set_label)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义控件 3: 开关按钮 (ToggleSwitch)                                      ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class ToggleSwitch(QWidget):
    """
    iOS 风格的开关按钮。

    演示要点：
    - 重写 mousePressEvent 处理点击
    - QPropertyAnimation 实现平滑滑动动画
    - 自定义控件可交互
    - QLinearGradient 线性渐变
    """

    toggled = Signal(bool)  # 状态切换信号

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        self._checked: bool = False        # 开关状态
        self._handle_pos: float = 0.0      # 滑块位置（0.0 ~ 1.0）

        self.setFixedSize(52, 28)
        # 光标样式：手型（表示可点击）
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # ── 滑动动画 ──
        self._anim = QPropertyAnimation(self, b"_handle_pos")
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def is_checked(self) -> bool:
        return self._checked

    def set_checked(self, checked: bool):
        """设置开关状态（带动画）。"""
        if checked != self._checked:
            self._checked = checked
            self._anim.stop()
            self._anim.setStartValue(self._handle_pos)
            self._anim.setEndValue(1.0 if checked else 0.0)
            self._anim.start()
            self.toggled.emit(checked)

    def toggle(self):
        """切换状态。"""
        self.set_checked(not self._checked)

    def get_handle_pos(self) -> float:
        return self._handle_pos

    def set_handle_pos(self, pos: float):
        self._handle_pos = pos
        self.update()

    def mousePressEvent(self, event: QMouseEvent):
        """点击切换状态。"""
        self.toggle()
        super().mousePressEvent(event)

    def paintEvent(self, event: QPaintEvent):
        """绘制开关。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        handle_r = h / 2 - 3  # 滑块半径
        travel = w - 2 * handle_r - 6  # 滑块可移动距离

        # ── 绘制背景轨道 ──
        track_rect = QRectF(0, 0, w, h)
        if self._handle_pos > 0.5:
            # 开启状态 — 线性渐变背景
            gradient = QLinearGradient(0, 0, w, 0)
            gradient.setColorAt(0.0, QColor("#89b4fa"))
            gradient.setColorAt(1.0, QColor("#cba6f7"))
            painter.setBrush(QBrush(gradient))
        else:
            # 关闭状态 — 深色背景
            painter.setBrush(QColor("#585b70"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(track_rect, h / 2, h / 2)

        # ── 绘制滑块（圆形按钮） ──
        handle_x = 3 + self._handle_pos * travel
        handle_center = QPointF(handle_x + handle_r, h / 2)

        # 滑块阴影效果
        shadow_color = QColor(0, 0, 0, 40)
        painter.setBrush(shadow_color)
        painter.drawEllipse(
            QPointF(handle_center.x() + 1, handle_center.y() + 1),
            handle_r, handle_r
        )

        # 滑块主体 — 径向渐变
        gradient = QRadialGradient(
            handle_center - QPointF(handle_r * 0.2, handle_r * 0.2),
            handle_r
        )
        gradient.setColorAt(0.0, QColor("#ffffff"))
        gradient.setColorAt(0.8, QColor("#e0e0e0"))
        gradient.setColorAt(1.0, QColor("#c0c0c0"))
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(handle_center, handle_r, handle_r)

        painter.end()

    # Qt Property
    checked = Property(bool, is_checked, set_checked, NOTIFY=toggled)
    handle_pos = Property(float, get_handle_pos, set_handle_pos)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义控件 4: 评级星星控件 (StarRating)                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class StarRating(QWidget):
    """
    星级评分控件。

    演示要点：
    - QPainterPath 绘制多边形（五角星）
    - 使用 QPolygonF 定义星星路径
    - 鼠标交互（悬停高亮、点击评分）
    - 半星绘制（精确评分）
    """

    ratingChanged = Signal(int)  # 评分变化信号
    HOVER_COLOR = QColor("#f9e2af")   # 悬停颜色

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        self._rating: int = 0          # 当前评分 (0 ~ star_count)
        self._star_count: int = 5      # 星星数量
        self._star_size: int = 28      # 星星尺寸（像素）
        self._hover_index: int = -1    # 当前悬停的星星索引
        self._enabled_color: QColor = QColor("#f9e2af")  # 选中颜色（金色）
        self._disabled_color: QColor = QColor("#45475a") # 未选颜色

        self.setMouseTracking(True)  # 启用鼠标追踪（无需按下即可获取位置）
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # 计算控件尺寸
        self.setFixedSize(
            self._star_count * (self._star_size + 4) + 8,
            self._star_size + 8
        )

    def get_rating(self) -> int:
        return self._rating

    def set_rating(self, rating: int):
        """设置评分。"""
        rating = max(0, min(self._star_count, rating))
        if rating != self._rating:
            self._rating = rating
            self.update()

    def _star_from_pos(self, x: int) -> int:
        """根据鼠标 x 坐标计算悬停的星星索引。"""
        idx = x // (self._star_size + 4)
        return max(0, min(self._star_count - 1, idx))

    def mouseMoveEvent(self, event: QMouseEvent):
        """鼠标移动时更新悬停高亮。"""
        self._hover_index = self._star_from_pos(int(event.position().x()))
        self.update()

    def leaveEvent(self, event):
        """鼠标离开时取消高亮。"""
        self._hover_index = -1
        self.update()

    def mousePressEvent(self, event: QMouseEvent):
        """点击设置评分。"""
        idx = self._star_from_pos(int(event.position().x()))
        new_rating = idx + 1
        # 点击同一颗星取消评分
        if new_rating == self._rating:
            new_rating = 0
        self.set_rating(new_rating)
        self.ratingChanged.emit(self._rating)

    def _create_star_path(self, size: float) -> QPainterPath:
        """
        创建五角星路径。

        使用 QPainterPath + QPolygonF 定义五角星形状。
        五角星由外顶点和内顶点交替组成，共 10 个顶点。
        """
        path = QPainterPath()
        outer_radius = size / 2
        inner_radius = outer_radius * 0.382  # 黄金比例内缩

        points = []
        # 五角星的 10 个顶点（5 个外顶点 + 5 个内顶点）
        for i in range(10):
            radius = outer_radius if i % 2 == 0 else inner_radius
            # 角度：从正上方开始，每个顶点 36°（360/10）
            # Qt 中 Y 轴向下，所以需要翻转
            angle_deg = i * 36 - 90
            angle_rad = math.radians(angle_deg)
            x = size / 2 + radius * math.cos(angle_rad)
            y = size / 2 + radius * math.sin(angle_rad)
            points.append(QPointF(x, y))

        # 构建多边形
        path.moveTo(points[0])
        for p in points[1:]:
            path.lineTo(p)
        path.closeSubpath()
        return path

    def paintEvent(self, event: QPaintEvent):
        """绘制星星。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        star_path = self._create_star_path(self._star_size)

        for i in range(self._star_count):
            # 确定当前星星是否应该亮起
            is_active = i < self._rating
            is_hovered = i <= self._hover_index if self._hover_index >= 0 else False

            if is_active:
                color = self._enabled_color
            elif is_hovered and self._hover_index >= 0:
                color = self.HOVER_COLOR.lighter(110)
            else:
                color = self._disabled_color

            # 平移坐标系到当前星星位置
            painter.save()
            x = 4 + i * (self._star_size + 4)
            painter.translate(x, 4)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawPath(star_path)

            painter.restore()

        painter.end()


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义控件 5: 速度表盘 (SpeedometerGauge)                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class SpeedometerGauge(QWidget):
    """
    速度表盘控件。

    演示要点：
    - QPainter 综合运用（圆弧、刻度线、文字、指针）
    - 坐标变换（translate, rotate）
    - QConicalGradient 锥形渐变
    - 精确的角度计算与绘制
    """

    valueChanged = Signal(int)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        self._value: int = 0           # 当前值
        self._minimum: int = 0         # 最小值
        self._maximum: int = 120       # 最大值
        self._start_angle: int = 135   # 起始角度（度，135 = 左下）
        self._end_angle: int = 405     # 结束角度（度，405 = 右下，跨越 270°）
        self._title: str = "速度"       # 表盘标题
        self._unit: str = "km/h"       # 单位

        self.setMinimumSize(200, 200)

    def get_value(self) -> int:
        return self._value

    def set_value(self, value: int):
        value = max(self._minimum, min(self._maximum, value))
        if value != self._value:
            self._value = value
            self.valueChanged.emit(value)
            self.update()

    def _angle_for_value(self, value: float) -> float:
        """
        将值映射到角度。

        将 value 线性映射到 [start_angle, end_angle] 范围。
        """
        total_angle = self._end_angle - self._start_angle
        ratio = (value - self._minimum) / (self._maximum - self._minimum)
        return self._start_angle + ratio * total_angle

    def paintEvent(self, event: QPaintEvent):
        """绘制完整表盘。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        side = min(w, h)

        # ── 坐标变换：将原点移到控件中心 ──
        # QPainter.translate(dx, dy) 平移坐标系
        painter.translate(w / 2, h / 2)

        # ── 计算尺寸 ──
        outer_radius = side / 2 - 10      # 外表盘半径
        inner_radius = outer_radius * 0.75 # 内刻度半径
        tick_radius = outer_radius * 0.88  # 主刻度半径
        minor_tick_radius = outer_radius * 0.92  # 小刻度半径

        # ── 1. 绘制弧形色带（背景弧） ──
        arc_rect = QRectF(-outer_radius, -outer_radius,
                           outer_radius * 2, outer_radius * 2)
        # 锥形渐变 (QConicalGradient)
        # 从中心向外，颜色沿角度变化
        gradient = QConicalGradient(0, 0, -self._start_angle)
        gradient.setColorAt(0.0, QColor("#a6e3a1"))    # 绿色（低速）
        gradient.setColorAt(0.5, QColor("#f9e2af"))    # 黄色（中速）
        gradient.setColorAt(1.0, QColor("#f38ba8"))    # 红色（高速）

        pen = QPen(QBrush(gradient), outer_radius - inner_radius)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        # 绘制弧形色带
        span_angle = (self._end_angle - self._start_angle) * 16
        painter.drawArc(arc_rect, self._start_angle * 16, span_angle)

        # ── 2. 绘制刻度线 ──
        total_span = self._end_angle - self._start_angle
        major_step = 20  # 主刻度间隔
        minor_step = 5   # 小刻度间隔

        for val in range(self._minimum, self._maximum + 1, minor_step):
            angle = self._angle_for_value(val)
            is_major = (val % major_step == 0)

            # 刻度线的起止半径
            r_start = tick_radius if is_major else minor_tick_radius - 4
            r_end = outer_radius - 6

            # 将角度转为弧度计算坐标
            rad = math.radians(angle)
            x1 = r_start * math.cos(rad)
            y1 = r_start * math.sin(rad)
            x2 = r_end * math.cos(rad)
            y2 = r_end * math.sin(rad)

            painter.setPen(QPen(
                QColor("#cdd6f4"),
                2 if is_major else 1
            ))
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            # ── 3. 绘制刻度数字 ──
            if is_major:
                text_r = inner_radius - 10
                tx = text_r * math.cos(rad)
                ty = text_r * math.sin(rad)

                font = QFont()
                font.setPointSize(max(8, int(side / 25)))
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QColor("#cdd6f4"))

                text = str(val)
                # 计算文字矩形用于居中
                fm = QFontMetrics(font)
                text_width = fm.horizontalAdvance(text)
                text_height = fm.height()
                painter.drawText(
                    QRectF(tx - text_width / 2, ty - text_height / 2,
                           text_width, text_height),
                    Qt.AlignmentFlag.AlignCenter,
                    text
                )

        # ── 4. 绘制指针 ──
        pointer_angle = self._angle_for_value(self._value)
        pointer_rad = math.radians(pointer_angle)
        pointer_len = outer_radius - 20

        # 指针使用多边形绘制
        pointer_width = 5
        perp_rad = pointer_rad + math.pi / 2

        p1 = QPointF(
            pointer_len * math.cos(pointer_rad),
            pointer_len * math.sin(pointer_rad)
        )
        p2 = QPointF(
            pointer_width * math.cos(perp_rad),
            pointer_width * math.sin(perp_rad)
        )
        p3 = QPointF(
            -10 * math.cos(pointer_rad) + pointer_width * 0.5 * math.cos(perp_rad),
            -10 * math.sin(pointer_rad) + pointer_width * 0.5 * math.sin(perp_rad)
        )
        p4 = QPointF(
            -10 * math.cos(pointer_rad) - pointer_width * 0.5 * math.cos(perp_rad),
            -10 * math.sin(pointer_rad) - pointer_width * 0.5 * math.sin(perp_rad)
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#f38ba8"))
        painter.drawPolygon([p1, p2, p3, p4])

        # ── 5. 中心圆点 ──
        center_dot_r = 10
        gradient = QRadialGradient(0, 0, center_dot_r)
        gradient.setColorAt(0.0, QColor("#cdd6f4"))
        gradient.setColorAt(1.0, QColor("#585b70"))
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(QPointF(0, 0), center_dot_r, center_dot_r)

        # ── 6. 中心数值显示 ──
        text_y = outer_radius * 0.35
        font = QFont()
        font.setPointSize(max(12, int(side / 8)))
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#cdd6f4"))
        value_text = str(self._value)
        fm = QFontMetrics(font)
        tw = fm.horizontalAdvance(value_text)
        painter.drawText(QRectF(-tw/2, text_y - 20, tw, 40),
                         Qt.AlignmentFlag.AlignCenter, value_text)

        # ── 7. 标题和单位 ──
        small_font = QFont()
        small_font.setPointSize(max(8, int(side / 20)))
        painter.setFont(small_font)
        painter.setPen(QColor("#a6adc8"))

        # 标题（上方）
        painter.drawText(QRectF(-60, -outer_radius * 0.25, 120, 20),
                         Qt.AlignmentFlag.AlignCenter, self._title)

        # 单位（下方）
        painter.drawText(QRectF(-60, text_y + 25, 120, 20),
                         Qt.AlignmentFlag.AlignCenter, self._unit)

        painter.end()

    # Qt Property
    value = Property(int, get_value, set_value, NOTIFY=valueChanged)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  主窗口 — 仪表盘界面                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class DashboardWindow(QMainWindow):
    """
    仪表盘主窗口。

    集成所有自定义控件：
    - 速度表盘 (SpeedometerGauge)
    - 圆形进度指示器 (CircularProgressBar)
    - LED 指示灯 x3 (LedIndicator)
    - 开关按钮 (ToggleSwitch)
    - 星级评分 (StarRating)
    """

    def __init__(self):
        super().__init__()

        self.setWindowTitle("PySide6 仪表盘 — QPainter 绘图与自定义控件")
        self.resize(900, 650)
        self.setMinimumSize(800, 600)

        # 应用 QSS 样式
        self.setStyleSheet(DASHBOARD_STYLE)

        self._setup_ui()
        self._setup_connections()

    def _setup_ui(self):
        """构建仪表盘界面布局。"""
        central = QWidget()
        self.setCentralWidget(central)

        # 主水平布局
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(16, 16, 16, 16)

        # ── 左侧：速度表盘 ──
        left_panel = QVBoxLayout()

        gauge_group = QGroupBox("🚗 速度表盘")
        gauge_layout = QVBoxLayout()
        self.gauge = SpeedometerGauge()
        self.gauge.setMinimumSize(280, 280)
        gauge_layout.addWidget(self.gauge, alignment=Qt.AlignmentFlag.AlignCenter)
        gauge_group.setLayout(gauge_layout)
        left_panel.addWidget(gauge_group)

        # 速度控制滑块
        ctrl_layout = QHBoxLayout()
        ctrl_layout.addWidget(QLabel("速度："))
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(0, 120)
        self.speed_slider.setValue(0)
        ctrl_layout.addWidget(self.speed_slider)

        self.speed_spin = QSpinBox()
        self.speed_spin.setRange(0, 120)
        ctrl_layout.addWidget(self.speed_spin)
        left_panel.addLayout(ctrl_layout)

        main_layout.addLayout(left_panel, 2)

        # ── 右侧面板 ──
        right_panel = QVBoxLayout()
        right_panel.setSpacing(12)

        # ── 进度环组 ──
        progress_group = QGroupBox("📊 进度指示")
        progress_layout = QHBoxLayout()

        # 进度环 1
        p1_layout = QVBoxLayout()
        self.progress1 = CircularProgressBar()
        self.progress1.setMinimumSize(120, 120)
        p1_layout.addWidget(self.progress1, alignment=Qt.AlignmentFlag.AlignCenter)
        p1_layout.addWidget(QLabel("CPU"), alignment=Qt.AlignmentFlag.AlignCenter)
        progress_layout.addLayout(p1_layout)

        # 进度环 2
        p2_layout = QVBoxLayout()
        self.progress2 = CircularProgressBar()
        self.progress2.setMinimumSize(120, 120)
        self.progress2.set_value(50)
        # 设置不同颜色
        self.progress2.set_color(QColor("#a6e3a1"))
        p2_layout.addWidget(self.progress2, alignment=Qt.AlignmentFlag.AlignCenter)
        p2_layout.addWidget(QLabel("内存"), alignment=Qt.AlignmentFlag.AlignCenter)
        progress_layout.addLayout(p2_layout)

        progress_group.setLayout(progress_layout)
        right_panel.addWidget(progress_group)

        # ── LED 指示灯组 ──
        led_group = QGroupBox("💡 状态指示")
        led_layout = QHBoxLayout()
        led_layout.setSpacing(20)

        self.led_power = LedIndicator()
        self.led_power.set_label("电源")
        self.led_power.set_state("on")
        led_layout.addWidget(self.led_power)

        self.led_network = LedIndicator()
        self.led_network.set_label("网络")
        self.led_network.set_state("warning")
        led_layout.addWidget(self.led_network)

        self.led_error = LedIndicator()
        self.led_error.set_label("错误")
        self.led_error.set_state("off")
        led_layout.addWidget(self.led_error)

        led_layout.addStretch()

        # LED 控制按钮
        led_ctrl_layout = QVBoxLayout()
        btn_on = QPushButton("全开")
        btn_on.clicked.connect(lambda: [
            self.led_power.set_state("on"),
            self.led_network.set_state("on"),
            self.led_error.set_state("on")
        ])
        led_ctrl_layout.addWidget(btn_on)

        btn_off = QPushButton("全关")
        btn_off.clicked.connect(lambda: [
            self.led_power.set_state("off"),
            self.led_network.set_state("off"),
            self.led_error.set_state("off")
        ])
        led_ctrl_layout.addWidget(btn_off)
        led_layout.addLayout(led_ctrl_layout)

        led_group.setLayout(led_layout)
        right_panel.addWidget(led_group)

        # ── 开关和评分组 ──
        control_group = QGroupBox("🎛️ 交互控件")
        control_layout = QVBoxLayout()

        # 第一行：开关
        switch_row = QHBoxLayout()
        switch_row.addWidget(QLabel("自动模式："))

        self.switch = ToggleSwitch()
        switch_row.addWidget(self.switch)

        self.switch_label = QLabel("已关闭")
        self.switch_label.setStyleSheet("color: #a6adc8;")
        switch_row.addWidget(self.switch_label)
        switch_row.addStretch()
        control_layout.addLayout(switch_row)

        # 第二行：评分
        rating_row = QHBoxLayout()
        rating_row.addWidget(QLabel("评分："))

        self.stars = StarRating()
        rating_row.addWidget(self.stars)

        self.rating_label = QLabel("0 星")
        self.rating_label.setStyleSheet("color: #f9e2af; font-weight: bold;")
        rating_row.addWidget(self.rating_label)
        rating_row.addStretch()
        control_layout.addLayout(rating_row)

        # 动画控制按钮
        anim_layout = QHBoxLayout()

        anim_btn = QPushButton("🎬 动画演示")
        anim_btn.clicked.connect(self._run_animation_demo)
        anim_layout.addWidget(anim_btn)

        reset_btn = QPushButton("🔄 重置")
        reset_btn.clicked.connect(self._reset_all)
        anim_layout.addWidget(reset_btn)

        control_layout.addLayout(anim_layout)
        control_group.setLayout(control_layout)
        right_panel.addWidget(control_group)

        main_layout.addLayout(right_panel, 3)

    def _setup_connections(self):
        """连接信号与槽。"""
        # 速度滑块 ↔ 表盘
        self.speed_slider.valueChanged.connect(self.gauge.set_value)
        self.speed_slider.valueChanged.connect(self.speed_spin.setValue)
        self.speed_spin.valueChanged.connect(self.speed_slider.setValue)

        # 开关切换
        self.switch.toggled.connect(
            lambda checked: self.switch_label.setText("已开启" if checked else "已关闭")
        )

        # 评分变化
        self.stars.ratingChanged.connect(
            lambda r: self.rating_label.setText(f"{r} 星")
        )

    def _run_animation_demo(self):
        """
        动画演示：模拟数值变化。

        使用 QTimer 定时更新进度环和表盘的值，
        演示 QPropertyAnimation 的平滑过渡效果。
        """
        self._anim_timer = QTimer(self)
        self._anim_step = 0

        def update_values():
            self._anim_step += 1
            # 使用正弦波产生来回变化的数值
            import math
            t = self._anim_step * 0.05
            val1 = int(50 + 40 * math.sin(t))
            val2 = int(50 + 40 * math.sin(t + math.pi / 2))
            speed = int(60 + 50 * math.sin(t * 0.7))

            self.progress1.set_value(val1)
            self.progress2.set_value(val2)
            self.gauge.set_value(speed)
            self.speed_slider.setValue(speed)

            if self._anim_step > 200:
                self._anim_timer.stop()

        self._anim_timer.timeout.connect(update_values)
        self._anim_timer.start(30)  # 30ms 间隔

    def _reset_all(self):
        """重置所有控件到初始状态。"""
        self.gauge.set_value(0)
        self.speed_slider.setValue(0)
        self.progress1.set_value(0)
        self.progress2.set_value(0)
        self.switch.set_checked(False)
        self.stars.set_rating(0)
        self.led_power.set_state("on")
        self.led_network.set_state("warning")
        self.led_error.set_state("off")


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  额外演示：QPainter 基本绘图示例 (BasicPaintDemo)                           ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class BasicPaintDemo(QWidget):
    """
    QPainter 基本绘图示例。

    纯演示用途，展示 QPainter 的核心绘制方法：
    - drawLine / drawRect / drawEllipse / drawArc
    - drawPolygon / drawPolyline
    - drawText / drawPixmap
    - QPen 样式（实线、虚线、点线）
    - QBrush 样式（纯色、渐变、纹理）
    """

    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()

        # ── 1. 绘制直线 (drawLine) ──
        pen = QPen(QColor("#89b4fa"), 2)
        painter.setPen(pen)
        painter.drawLine(20, 20, w - 20, 20)

        # ── 2. 虚线 (Qt.DashLine) ──
        pen.setStyle(Qt.PenStyle.DashLine)
        pen.setWidth(2)
        pen.setColor(QColor("#a6e3a1"))
        painter.setPen(pen)
        painter.drawLine(20, 40, w - 20, 40)

        # ── 3. 点线 (Qt.DotLine) ──
        pen.setStyle(Qt.PenStyle.DotLine)
        pen.setColor(QColor("#f9e2af"))
        painter.setPen(pen)
        painter.drawLine(20, 60, w - 20, 60)

        # ── 4. 矩形 (drawRect) — 带线性渐变填充 ──
        rect = QRectF(20, 80, 150, 80)
        gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
        gradient.setColorAt(0.0, QColor("#89b4fa"))
        gradient.setColorAt(1.0, QColor("#cba6f7"))
        painter.setPen(QPen(QColor("#cdd6f4"), 2))
        painter.setBrush(QBrush(gradient))
        painter.drawRect(rect)

        # ── 5. 圆角矩形 (drawRoundedRect) ──
        rrect = QRectF(190, 80, 150, 80)
        painter.setPen(QPen(QColor("#f38ba8"), 2))
        painter.setBrush(QBrush(QColor("#313244")))
        painter.drawRoundedRect(rrect, 15, 15)  # x_radius, y_radius

        # ── 6. 椭圆 (drawEllipse) ──
        ellipse_rect = QRectF(360, 80, 150, 80)
        radial = QRadialGradient(ellipse_rect.center(), 75)
        radial.setColorAt(0.0, QColor("#f9e2af"))
        radial.setColorAt(1.0, QColor("#f38ba8"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(radial))
        painter.drawEllipse(ellipse_rect)

        # ── 7. 圆弧 (drawArc) ──
        painter.setPen(QPen(QColor("#a6e3a1"), 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(QRectF(530, 80, 100, 100), 30 * 16, 300 * 16)

        # ── 8. 多边形 (drawPolygon) — 三角形 ──
        painter.setPen(QPen(QColor("#cba6f7"), 2))
        painter.setBrush(QColor(203, 166, 247, 80))  # 半透明紫色
        triangle = [
            QPointF(20, 240),
            QPointF(100, 190),
            QPointF(180, 240),
        ]
        painter.drawPolygon(triangle)

        # ── 9. 自定义路径 (QPainterPath) — 曲线 ──
        path = QPainterPath()
        path.moveTo(200, 240)
        # cubicTo — 贝塞尔曲线
        path.cubicTo(230, 180, 300, 300, 350, 220)
        path.cubicTo(400, 140, 450, 260, 500, 220)
        painter.setPen(QPen(QColor("#89b4fa"), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        # ── 10. 文本绘制 — 带旋转 ──
        painter.save()
        painter.translate(650, 200)
        painter.rotate(15)  # 旋转 15 度
        font = QFont()
        font.setPointSize(20)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#cdd6f4"))
        painter.drawText(0, 0, "QPainter 绘图")
        painter.restore()

        # ── 11. 坐标变换演示 — 缩放 + 旋转 ──
        painter.save()
        painter.translate(650, 250)
        for i in range(8):
            painter.rotate(45)  # 每次旋转 45°
            painter.setPen(QPen(QColor(
                int(137 + i * 15),
                int(180 + i * 8),
                int(250 - i * 10)
            ), 2))
            painter.drawLine(0, 20, 0, 50)
        painter.restore()

        painter.end()


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  程序入口                                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

def main():
    """应用程序入口。"""
    app = QApplication(sys.argv)
    app.setApplicationName("PySide6 仪表盘")
    app.setOrganizationName("PySide6-Course")

    window = DashboardWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
