# -*- coding: utf-8 -*-
"""
===============================================================================
任务详情面板 (TaskDetailView)
===============================================================================

显示选中任务的完整信息的面板控件。

功能：
  - 显示任务标题、描述、优先级、状态、分类、截止日期
  - 时间戳（创建时间、更新时间）
  - 编辑和删除操作按钮
  - 无选中任务时显示占位提示

设计：
  - 使用 QLabel 静态展示（非编辑模式）
  - 彩色标签区分优先级和状态
  - 响应式：内容自适应面板宽度
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QFrame,
    QScrollArea,
    QSizePolicy,
)
from PySide6.QtGui import QFont, QColor
from PySide6.QtCore import Qt, Signal
from typing import Optional

from task_manager.models.database import TaskData


class TaskDetailView(QWidget):
    """
    任务详情面板。

    信号：
        editRequested(TaskData): 请求编辑任务
        deleteRequested(int): 请求删除任务
        markCompleted(int): 请求标记完成
    """

    editRequested = Signal(object)      # TaskData
    deleteRequested = Signal(int)       # task_id
    markCompleted = Signal(int)         # task_id

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(220)

        self._current_task: Optional[TaskData] = None

        self._setup_ui()

    def _setup_ui(self):
        """构建详情面板 UI。"""
        # 使用滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(10)
        layout.setContentsMargins(12, 12, 12, 12)

        # ── 标题 ──
        self._title_label = QLabel("📋 任务详情")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setObjectName("titleLabel")
        layout.addWidget(self._title_label)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #45475a; max-height: 1px;")
        layout.addWidget(line)

        # ── 任务标题 ──
        self._task_title = QLabel("选择任务查看详情")
        task_font = QFont()
        task_font.setPointSize(16)
        task_font.setBold(True)
        self._task_title.setFont(task_font)
        self._task_title.setWordWrap(True)
        self._task_title.setObjectName("titleLabel")
        layout.addWidget(self._task_title)

        # ── 描述 ──
        desc_label = QLabel("描述：")
        desc_label.setObjectName("subtitleLabel")
        layout.addWidget(desc_label)

        self._description = QLabel("")
        self._description.setWordWrap(True)
        self._description.setStyleSheet("padding: 8px;")
        self._description.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self._description)

        # ── 优先级 ──
        self._priority_label = QLabel("")
        layout.addWidget(self._priority_label)

        # ── 状态 ──
        self._status_label = QLabel("")
        layout.addWidget(self._status_label)

        # ── 分类 ──
        self._category_label = QLabel("")
        layout.addWidget(self._category_label)

        # ── 截止日期 ──
        self._due_date_label = QLabel("")
        layout.addWidget(self._due_date_label)

        # ── 时间戳 ──
        self._created_label = QLabel("")
        self._created_label.setObjectName("subtitleLabel")
        layout.addWidget(self._created_label)

        self._updated_label = QLabel("")
        self._updated_label.setObjectName("subtitleLabel")
        layout.addWidget(self._updated_label)

        layout.addSpacing(12)

        # ── 操作按钮 ──
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(6)

        self._btn_edit = QPushButton("✏️ 编辑任务")
        self._btn_edit.clicked.connect(self._on_edit_clicked)
        btn_layout.addWidget(self._btn_edit)

        self._btn_complete = QPushButton("✅ 标记完成")
        self._btn_complete.setObjectName("btnSuccess")
        self._btn_complete.clicked.connect(self._on_complete_clicked)
        btn_layout.addWidget(self._btn_complete)

        self._btn_delete = QPushButton("🗑️ 删除任务")
        self._btn_delete.setObjectName("btnDanger")
        self._btn_delete.clicked.connect(self._on_delete_clicked)
        btn_layout.addWidget(self._btn_delete)

        layout.addLayout(btn_layout)
        layout.addStretch()

        scroll.setWidget(container)

        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

        # 初始状态：隐藏详情，显示占位
        self._show_placeholder()

    def show_task(self, task: Optional[TaskData]):
        """
        显示指定任务的详情。

        Args:
            task: 任务数据，None 表示清空
        """
        self._current_task = task

        if task is None:
            self._show_placeholder()
            return

        # ── 更新标题 ──
        self._task_title.setText(task.title)

        # ── 更新描述 ──
        desc = task.description or "（无描述）"
        self._description.setText(desc)
        if not task.description:
            self._description.setStyleSheet("color: #6c7086; padding: 8px;")
        else:
            self._description.setStyleSheet("color: #cdd6f4; padding: 8px;")

        # ── 更新优先级（带颜色） ──
        priority_colors = {
            1: "#f38ba8",  # 高：红色
            2: "#f9e2af",  # 中：黄色
            3: "#a6adc8",  # 低：灰色
        }
        color = priority_colors.get(task.priority, "#a6adc8")
        self._priority_label.setText(
            f'优先级：<span style="color:{color};font-weight:bold;">● {task.priority_text}</span>'
        )

        # ── 更新状态（带颜色） ──
        status_colors = {
            "pending": "#f9e2af",
            "in_progress": "#89b4fa",
            "completed": "#a6e3a1",
        }
        color = status_colors.get(task.status, "#a6adc8")
        self._status_label.setText(
            f'状态：<span style="color:{color};font-weight:bold;">{task.status_text}</span>'
        )

        # ── 更新分类 ──
        self._category_label.setText(f"分类：{task.category}")

        # ── 更新截止日期 ──
        due = task.due_date if task.due_date else "未设置"
        self._due_date_label.setText(f"截止日期：{due}")

        # ── 更新时间戳 ──
        self._created_label.setText(f"创建时间：{task.created_at}")
        self._updated_label.setText(f"更新时间：{task.updated_at}")

        # ── 更新按钮状态 ──
        if task.status == "completed":
            self._btn_complete.setText("↩️ 取消完成")
            self._btn_complete.setObjectName("btnPrimary")
        else:
            self._btn_complete.setText("✅ 标记完成")
            self._btn_complete.setObjectName("btnSuccess")

        # 重新应用样式（因为修改了 objectName）
        self._btn_complete.style().unpolish(self._btn_complete)
        self._btn_complete.style().polish(self._btn_complete)

        # 显示操作按钮
        self._btn_edit.setVisible(True)
        self._btn_complete.setVisible(True)
        self._btn_delete.setVisible(True)

    def _show_placeholder(self):
        """显示空状态占位。"""
        self._current_task = None
        self._task_title.setText("📋 任务详情")
        self._description.setText("选择左侧任务查看详细信息")
        self._description.setStyleSheet("color: #6c7086; padding: 8px; font-size: 14px;")
        self._priority_label.setText("")
        self._status_label.setText("")
        self._category_label.setText("")
        self._due_date_label.setText("")
        self._created_label.setText("")
        self._updated_label.setText("")

        # 隐藏操作按钮
        self._btn_edit.setVisible(False)
        self._btn_complete.setVisible(False)
        self._btn_delete.setVisible(False)

    # ══════════════════════════════════════════════════════════════════════════
    #  按钮事件
    # ══════════════════════════════════════════════════════════════════════════

    def _on_edit_clicked(self):
        """编辑按钮点击。"""
        if self._current_task:
            self.editRequested.emit(self._current_task)

    def _on_complete_clicked(self):
        """标记完成按钮点击。"""
        if self._current_task:
            self.markCompleted.emit(self._current_task.id)

    def _on_delete_clicked(self):
        """删除按钮点击。"""
        if self._current_task:
            self.deleteRequested.emit(self._current_task.id)
