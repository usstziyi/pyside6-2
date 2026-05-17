# -*- coding: utf-8 -*-
"""
===============================================================================
搜索栏控件 (SearchBar)
===============================================================================

可复用的搜索栏组件，提供实时搜索功能。

特点：
  - 圆角输入框 + 搜索图标
  - 实时搜索（textChanged 信号）
  - 防抖机制（debounce）：避免每次按键都触发搜索
  - 清除按钮：一键清空搜索文本
"""

from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
)
from PySide6.QtGui import QIcon, QPainter, QColor, QPen
from PySide6.QtCore import Qt, Signal, QTimer, QSize


class SearchBar(QWidget):
    """
    搜索栏控件。

    使用示例：
        search_bar = SearchBar()
        search_bar.searchRequested.connect(lambda text: print(f"搜索: {text}"))

    信号：
        searchRequested(str): 搜索文本变化时发出（带防抖）
    """

    # 搜索请求信号（防抖后发出）
    searchRequested = Signal(str)

    def __init__(self, parent=None, placeholder: str = "搜索任务..."):
        """
        初始化搜索栏。

        Args:
            parent: 父控件
            placeholder: 占位提示文本
        """
        super().__init__(parent)

        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)  # 单次触发
        self._debounce_timer.setInterval(300)      # 300ms 防抖延迟
        self._debounce_timer.timeout.connect(self._emit_search)

        self._setup_ui(placeholder)

    def _setup_ui(self, placeholder: str):
        """构建搜索栏 UI。"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── 搜索输入框 ──
        self._line_edit = QLineEdit()
        self._line_edit.setObjectName("searchBox")
        self._line_edit.setPlaceholderText(f"🔍 {placeholder}")
        self._line_edit.setClearButtonEnabled(True)  # 启用内置清除按钮
        # 实时搜索：每次文本变化都启动防抖定时器
        self._line_edit.textChanged.connect(self._on_text_changed)
        # 回车键立即搜索
        self._line_edit.returnPressed.connect(self._emit_search)

        layout.addWidget(self._line_edit)

    def _on_text_changed(self, text: str):
        """
        文本变化处理。

        使用防抖机制：不是每次按键都触发搜索，
        而是在用户停止输入 300ms 后才触发。
        这避免了频繁的筛选操作。
        """
        self._debounce_timer.start()  # 重启定时器

    def _emit_search(self):
        """发出搜索请求信号。"""
        self._debounce_timer.stop()
        self.searchRequested.emit(self._line_edit.text())

    def text(self) -> str:
        """获取当前搜索文本。"""
        return self._line_edit.text()

    def set_text(self, text: str):
        """设置搜索文本。"""
        self._line_edit.setText(text)

    def clear(self):
        """清空搜索文本。"""
        self._line_edit.clear()

    def set_focus(self):
        """聚焦搜索框。"""
        self._line_edit.setFocus()
        self._line_edit.selectAll()
