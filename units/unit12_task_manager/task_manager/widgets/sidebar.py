# -*- coding: utf-8 -*-
"""
===============================================================================
侧边栏控件 (Sidebar)
===============================================================================

提供任务分类筛选功能的可复用侧边栏组件。

功能：
  - 按状态筛选（全部/待处理/进行中/已完成）
  - 按优先级筛选（全部/高/中/低）
  - 按分类筛选（全部/工作/学习/个人/其他）
  - 使用 QButtonGroup 管理互斥按钮
  - 发出筛选信号，由主窗口处理

设计：
  - 使用可检查的 QPushButton（通过 setCheckable(True)）
  - QButtonGroup 确保同组只有一个选中
  - 选中按钮使用不同样式（通过 QSS checked 伪状态）
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QButtonGroup,
    QFrame,
    QScrollArea,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class Sidebar(QWidget):
    """
    侧边栏筛选控件。

    信号：
        statusFilterChanged(str): 状态筛选变化
        categoryFilterChanged(str): 分类筛选变化
        priorityFilterChanged(str): 优先级筛选变化
    """

    # 筛选变化信号
    statusFilterChanged = Signal(str)
    categoryFilterChanged = Signal(str)
    priorityFilterChanged = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(160)
        self.setMaximumWidth(220)

        self._setup_ui()

    def _setup_ui(self):
        """构建侧边栏 UI。"""
        # 使用滚动区域（内容多时可滚动）
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(4)
        layout.setContentsMargins(12, 12, 12, 12)

        # ── 标题 ──
        title = QLabel("📋 筛选器")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        layout.addSpacing(12)

        # ── 状态筛选 ──
        layout.addWidget(self._create_section("📌 状态", [
            ("全部", "全部"),
            ("⏳ 待处理", "pending"),
            ("🔄 进行中", "in_progress"),
            ("✅ 已完成", "completed"),
        ], self.statusFilterChanged))

        layout.addSpacing(12)

        # ── 优先级筛选 ──
        layout.addWidget(self._create_section("🔥 优先级", [
            ("全部", "全部"),
            ("🔴 高优先级", "高"),
            ("🟡 中优先级", "中"),
            ("🟢 低优先级", "低"),
        ], self.priorityFilterChanged))

        layout.addSpacing(12)

        # ── 分类筛选 ──
        layout.addWidget(self._create_section("📁 分类", [
            ("全部", "全部"),
            ("💼 工作", "工作"),
            ("📖 学习", "学习"),
            ("👤 个人", "个人"),
            ("📦 其他", "其他"),
        ], self.categoryFilterChanged))

        layout.addStretch()

        scroll.setWidget(container)

        # 侧边栏主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _create_section(
        self, title: str, items: list[tuple[str, str]], signal: Signal
    ) -> QWidget:
        """
        创建一个筛选区块。

        Args:
            title: 区块标题
            items: [(显示文本, 筛选值), ...]
            signal: 选择变化时发出的信号

        Returns:
            包含标题和按钮组的 QWidget
        """
        section = QWidget()
        layout = QVBoxLayout(section)
        layout.setSpacing(2)
        layout.setContentsMargins(0, 0, 0, 0)

        # 区块标题
        label = QLabel(title)
        label.setObjectName("subtitleLabel")
        layout.addWidget(label)
        layout.addSpacing(4)

        # 按钮组（互斥选择）
        btn_group = QButtonGroup(section)
        btn_group.setExclusive(True)  # 同组只能选一个

        for i, (text, value) in enumerate(items):
            btn = QPushButton(text)
            btn.setObjectName("sidebarBtn")
            btn.setCheckable(True)  # 可选中
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            # 默认选中第一个（"全部"）
            if i == 0:
                btn.setChecked(True)

            # 用 lambda 捕获 value（使用默认参数避免闭包陷阱）
            btn.clicked.connect(
                lambda checked, v=value, s=signal: self._on_filter_changed(checked, v, s)
            )

            btn_group.addButton(btn)
            layout.addWidget(btn)

        return section

    def _on_filter_changed(self, checked: bool, value: str, signal: Signal):
        """
        筛选按钮点击处理。

        只在选中状态（checked=True）时发出信号，
        避免取消选中时的多余信号。

        Args:
            checked: 是否被选中
            value: 筛选值
            signal: 要发出的信号
        """
        if checked:
            signal.emit(value)

    def reset(self):
        """重置所有筛选为默认值（"全部"）。"""
        # 找到每个区块的第一个按钮并模拟点击
        # 由于按钮组的互斥性，点击第一个会取消其他
        # 这里直接发射"全部"信号
        self.statusFilterChanged.emit("全部")
        self.categoryFilterChanged.emit("全部")
        self.priorityFilterChanged.emit("全部")
