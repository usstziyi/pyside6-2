# -*- coding: utf-8 -*-
"""
===============================================================================
任务列表视图 (TaskListView)
===============================================================================

基于 QTableView 的任务列表，负责显示和交互。

功能：
  - 显示任务表格（通过 QSortFilterProxyModel）
  - 表头点击排序
  - 右键上下文菜单
  - 选择变化通知
  - 双击编辑
  - 键盘快捷键（Delete 删除）

Model/View 架构回顾：
    [TaskModel] → [TaskFilterProxyModel] → [QTableView]
         ↑                                    ↑
    源数据模型                              视图显示
                      ↑
                 排序/筛选代理
"""

from PySide6.QtWidgets import (
    QTableView,
    QHeaderView,
    QMenu,
    QAbstractItemView,
)
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtCore import Qt, Signal, QModelIndex, QSortFilterProxyModel

from task_manager.models.task_model import TaskModel, TaskFilterProxyModel, TaskData


class TaskListView(QTableView):
    """
    任务列表视图。

    信号：
        taskSelected(TaskData): 选中任务变化
        taskDoubleClicked(TaskData): 双击任务
        taskDeleteRequested(int): 请求删除任务（任务 ID）
        taskMarkCompleted(int): 请求标记完成
        taskEditRequested(TaskData): 请求编辑任务
    """

    taskSelected = Signal(object)          # TaskData
    taskDoubleClicked = Signal(object)     # TaskData
    taskDeleteRequested = Signal(int)      # task_id
    taskMarkCompleted = Signal(int)        # task_id
    taskEditRequested = Signal(object)     # TaskData

    def __init__(self, parent=None):
        super().__init__(parent)

        # ── 创建代理模型（排序+筛选） ──
        self._proxy_model = TaskFilterProxyModel(self)
        # 启用排序（点击表头排序）
        self.setSortingEnabled(True)
        # 设置代理模型为视图的模型
        self.setModel(self._proxy_model)

        self._setup_ui()
        self._setup_connections()

    def _setup_ui(self):
        """配置视图外观和行为。"""
        # ── 选择行为 ──
        # SelectRows：整行选择（而非单个单元格）
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        # SingleSelection：只能选一行
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        # ── 编辑触发 ──
        # NoEditTriggers：禁止直接编辑（通过对话框编辑）
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        # ── 交替行颜色 ──
        self.setAlternatingRowColors(True)

        # ── 网格线 ──
        self.setShowGrid(True)

        # ── 垂直表头（行号） ──
        self.verticalHeader().setVisible(False)  # 隐藏行号

        # ── 水平表头 ──
        header = self.horizontalHeader()
        # 列宽可拉伸
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        # 点击排序指示器
        header.setSortIndicatorShown(True)
        # 允许通过拖拽调整列宽
        header.setStretchLastSection(True)  # 最后一列填充剩余空间

        # ── 右键菜单 ──
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        # ── 行高 ──
        self.verticalHeader().setDefaultSectionSize(36)

    def _setup_connections(self):
        """连接信号。"""
        # 选择变化 → 发出 taskSelected 信号
        self.selectionModel().selectionChanged.connect(self._on_selection_changed)
        # 双击 → 发出 taskDoubleClicked 信号
        self.doubleClicked.connect(self._on_double_clicked)
        # 右键菜单
        self.customContextMenuRequested.connect(self._show_context_menu)

    # ══════════════════════════════════════════════════════════════════════════
    #  公共接口
    # ══════════════════════════════════════════════════════════════════════════

    def set_task_model(self, model: TaskModel):
        """
        设置源数据模型。

        将 TaskModel 设置为代理模型的源模型。

        Args:
            model: 任务表格模型
        """
        self._proxy_model.setSourceModel(model)

    def proxy_model(self) -> TaskFilterProxyModel:
        """获取代理模型（用于排序和筛选）。"""
        return self._proxy_model

    def selected_task(self) -> TaskData | None:
        """
        获取当前选中的任务。

        Returns:
            TaskData 或 None（无选中时）
        """
        indexes = self.selectionModel().selectedRows()
        if not indexes:
            return None

        # 通过代理模型映射到源模型的索引
        source_index = self._proxy_model.mapToSource(indexes[0])
        # 从源模型获取 UserRole 数据
        return self._proxy_model.sourceModel().data(
            source_index, Qt.ItemDataRole.UserRole
        )

    def select_first_row(self):
        """选择第一行（数据加载后的默认选择）。"""
        model = self._proxy_model
        if model.rowCount() > 0:
            self.selectRow(0)

    # ══════════════════════════════════════════════════════════════════════════
    #  信号处理
    # ══════════════════════════════════════════════════════════════════════════

    def _on_selection_changed(self):
        """选择变化时发出选中的任务数据。"""
        task = self.selected_task()
        self.taskSelected.emit(task)

    def _on_double_clicked(self, index: QModelIndex):
        """双击任务时发出信号。"""
        task = self.selected_task()
        if task:
            self.taskDoubleClicked.emit(task)

    def _show_context_menu(self, pos):
        """
        显示右键上下文菜单。

        提供操作：
        - 编辑任务
        - 标记完成/取消完成
        - 删除任务
        """
        task = self.selected_task()
        if not task:
            return

        menu = QMenu(self)

        # 编辑
        edit_action = menu.addAction("✏️ 编辑任务")
        edit_action.triggered.connect(lambda: self.taskEditRequested.emit(task))

        menu.addSeparator()

        # 标记完成/取消完成
        if task.status == "completed":
            uncomplete_action = menu.addAction("↩️ 取消完成")
            uncomplete_action.triggered.connect(
                lambda: self.taskMarkCompleted.emit(task.id)
            )
        else:
            complete_action = menu.addAction("✅ 标记完成")
            complete_action.triggered.connect(
                lambda: self.taskMarkCompleted.emit(task.id)
            )

        menu.addSeparator()

        # 删除
        delete_action = menu.addAction("🗑️ 删除任务")
        delete_action.triggered.connect(
            lambda: self.taskDeleteRequested.emit(task.id)
        )

        menu.exec(self.viewport().mapToGlobal(pos))

    # ══════════════════════════════════════════════════════════════════════════
    #  键盘事件（Delete 键删除）
    # ══════════════════════════════════════════════════════════════════════════

    def keyPressEvent(self, event):
        """
        重写键盘事件。

        支持 Delete 键删除选中任务。
        """
        if event.key() == Qt.Key.Key_Delete:
            task = self.selected_task()
            if task:
                self.taskDeleteRequested.emit(task.id)
                return

        super().keyPressEvent(event)
