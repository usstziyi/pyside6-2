# -*- coding: utf-8 -*-
"""
===============================================================================
任务数据模型 — QAbstractTableModel 自定义实现
===============================================================================

QAbstractTableModel 是 Qt Model/View 架构的核心组件。

Model/View 架构：
    ┌──────────┐       ┌──────────┐       ┌──────────┐
    │  Model   │ ────→ │   View   │ ←───→ │ Delegate │
    │ (数据)    │       │ (显示)    │       │ (编辑)    │
    └──────────┘       └──────────┘       └──────────┘
         ↑
    ┌──────────┐
    │   Data   │  (数据库、列表、字典...)
    └──────────┘

工作流程：
    1. Model 从数据源读取数据
    2. View 从 Model 读取数据显示
    3. View 通过 Model 修改数据
    4. Model 通知 View 数据已更新
    5. Delegate 处理单元格的编辑和渲染

这种方法的好处：
    - 数据与视图分离
    - 一份数据可显示在多个视图中
    - 数据变化自动通知视图更新
"""

from typing import Optional, Any
from PySide6.QtCore import (
    Qt,
    QAbstractTableModel,
    QModelIndex,
    Signal,
    QSortFilterProxyModel,
)
from PySide6.QtGui import QColor

from task_manager.models.database import TaskData


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  TaskModel — 自定义表格模型                                                ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class TaskModel(QAbstractTableModel):
    """
    任务表格数据模型。

    继承 QAbstractTableModel，必须实现三个核心方法：
    1. rowCount(parent)   — 返回行数
    2. columnCount(parent)— 返回列数
    3. data(index, role)  — 返回指定位置和角色的数据

    可选重写：
    - headerData()  — 表头数据
    - flags()       — 单元格属性（可编辑/可选择等）
    - setData()     — 数据修改

    信号：
    - taskChanged   — 任务数据变化时发出
    """

    taskChanged = Signal()  # 数据变化信号

    # 列定义：(列名, 属性名, 宽度比例)
    COLUMNS = [
        ("ID", "id", 0.05),
        ("标题", "title", 0.22),
        ("描述", "description", 0.25),
        ("优先级", "priority", 0.1),
        ("状态", "status", 0.1),
        ("分类", "category", 0.1),
        ("截止日期", "due_date", 0.1),
        ("创建时间", "created_at", 0.08),
    ]

    def __init__(self, parent=None):
        """
        初始化模型。

        Args:
            parent: 父对象
        """
        super().__init__(parent)
        self._tasks: list[TaskData] = []  # 内部数据存储

    def set_tasks(self, tasks: list[TaskData]):
        """
        设置模型中的所有任务数据。

        调用 beginResetModel() / endResetModel() 通知视图整体刷新。
        这是通知视图数据变化的正确方式。

        还有其他通知方式：
        - beginInsertRows() / endInsertRows()  — 插入行
        - beginRemoveRows() / endRemoveRows()  — 删除行
        - dataChanged.emit()                   — 数据修改

        Args:
            tasks: 任务数据列表
        """
        self.beginResetModel()  # 通知视图：模型即将重置
        self._tasks = tasks
        self.endResetModel()    # 通知视图：模型已重置，请刷新显示

    def get_task(self, row: int) -> Optional[TaskData]:
        """
        获取指定行的任务数据。

        Args:
            row: 行索引

        Returns:
            TaskData 或 None
        """
        if 0 <= row < len(self._tasks):
            return self._tasks[row]
        return None

    def tasks(self) -> list[TaskData]:
        """获取所有任务数据。"""
        return self._tasks.copy()

    # ══════════════════════════════════════════════════════════════════════════
    #  QAbstractTableModel 核心接口实现
    # ══════════════════════════════════════════════════════════════════════════

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        """
        返回行数。

        parent 参数用于树形模型；表格模型通常忽略。
        当 parent.isValid() 时返回 0（表格没有子节点）。
        """
        if parent.isValid():
            return 0
        return len(self._tasks)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        """返回列数。"""
        return len(self.COLUMNS)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole) -> Any:
        """
        返回指定位置和角色的数据。

        这是 Model/View 架构中最核心的方法。
        View 通过不同 role 请求不同类型的数据：
        - DisplayRole   — 显示的文本
        - ToolTipRole   — 工具提示
        - ForegroundRole— 文字颜色
        - TextAlignmentRole — 对齐方式
        - UserRole      — 原始数据（用于排序和筛选）

        Args:
            index: 模型索引（包含行列信息）
            role: 数据角色

        Returns:
            对应角色的数据，不支持的角色返回 None
        """
        if not index.isValid():
            return None

        row, col = index.row(), index.column()
        if row >= len(self._tasks):
            return None

        task = self._tasks[row]

        # ── DisplayRole：显示的文本 ──
        if role == Qt.ItemDataRole.DisplayRole:
            return self._get_display_text(task, col)

        # ── ToolTipRole：鼠标悬停提示 ──
        if role == Qt.ItemDataRole.ToolTipRole:
            col_name = self.COLUMNS[col][1]
            if col_name == "description":
                return task.description or "无描述"

        # ── ForegroundRole：文字颜色 ──
        if role == Qt.ItemDataRole.ForegroundRole:
            return self._get_foreground_color(task, col)

        # ── TextAlignmentRole：对齐方式 ──
        if role == Qt.ItemDataRole.TextAlignmentRole:
            if col in (0, 3, 4):  # ID、优先级、状态居中
                return Qt.AlignmentFlag.AlignCenter
            return Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter

        # ── UserRole：原始数据（用于排序/筛选/导出） ──
        if role == Qt.ItemDataRole.UserRole:
            return task

        return None

    def headerData(
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole
    ) -> Any:
        """
        返回表头数据。

        Args:
            section: 行号或列号
            orientation: 水平（列头）还是垂直（行头）
            role: 数据角色
        """
        if orientation == Qt.Orientation.Horizontal and \
           role == Qt.ItemDataRole.DisplayRole:
            if 0 <= section < len(self.COLUMNS):
                return self.COLUMNS[section][0]
        return None

    def flags(self, index: QModelIndex) -> Qt.ItemFlag:
        """
        返回单元格的属性标志。

        默认返回可选择 + 启用，禁止编辑（只读模型）。
        如需支持编辑，添加 Qt.ItemFlag.ItemIsEditable。

        Args:
            index: 模型索引

        Returns:
            属性标志组合
        """
        default_flags = (
            Qt.ItemFlag.ItemIsEnabled |
            Qt.ItemFlag.ItemIsSelectable
        )
        return default_flags

    # ══════════════════════════════════════════════════════════════════════════
    #  辅助方法
    # ══════════════════════════════════════════════════════════════════════════

    def _get_display_text(self, task: TaskData, col: int) -> str:
        """根据列号获取显示文本。"""
        col_name = self.COLUMNS[col][1]

        if col_name == "id":
            return str(task.id or "")
        elif col_name == "title":
            return task.title
        elif col_name == "description":
            # 截断过长的描述
            desc = task.description or ""
            return desc[:80] + "..." if len(desc) > 80 else desc
        elif col_name == "priority":
            return task.priority_text
        elif col_name == "status":
            return task.status_text
        elif col_name == "category":
            return task.category
        elif col_name == "due_date":
            return task.due_date
        elif col_name == "created_at":
            return task.created_at

        return ""

    def _get_foreground_color(self, task: TaskData, col: int):
        """根据任务属性返回文字颜色。"""
        col_name = self.COLUMNS[col][1]

        # 优先级列着色
        if col_name == "priority":
            colors = {
                1: QColor("#f38ba8"),  # 高优先级：红色
                2: QColor("#f9e2af"),  # 中优先级：黄色
                3: QColor("#a6adc8"),  # 低优先级：灰色
            }
            return colors.get(task.priority)

        # 状态列着色
        if col_name == "status":
            colors = {
                "pending": QColor("#f9e2af"),       # 待处理：黄色
                "in_progress": QColor("#89b4fa"),   # 进行中：蓝色
                "completed": QColor("#a6e3a1"),     # 已完成：绿色
            }
            return colors.get(task.status)

        # 过期任务标题着色（截止日期已过且未完成）
        if col_name == "title" and task.due_date and task.status != "completed":
            from datetime import date
            try:
                due = date.fromisoformat(task.due_date)
                if due < date.today():
                    return QColor("#f38ba8")  # 过期：红色
            except ValueError:
                pass

        return None  # 使用默认颜色


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  TaskFilterProxyModel — 排序和筛选代理模型                                  ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class TaskFilterProxyModel(QSortFilterProxyModel):
    """
    任务排序/筛选代理模型。

    QSortFilterProxyModel 位于 Model 和 View 之间：
        [TaskModel] → [TaskFilterProxyModel] → [View]

    作用：
    1. 排序：点击表头排序（自动）
    2. 筛选：重写 filterAcceptsRow() 过滤不符合条件的行
    3. 不修改原始数据模型

    使用模式：
        proxy = TaskFilterProxyModel()
        proxy.setSourceModel(task_model)
        table_view.setModel(proxy)  # View 绑定代理模型而非源模型
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        # 筛选条件
        self._status_filter: str = "全部"
        self._category_filter: str = "全部"
        self._priority_filter: str = "全部"
        self._search_text: str = ""

        # 启用动态排序（数据变化时自动重新排序）
        self.setDynamicSortFilter(True)
        # 大小写不敏感排序
        self.setSortCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

    def set_status_filter(self, status: str):
        """
        设置状态筛选条件。

        '全部' 表示不筛选（显示所有状态）。

        Args:
            status: 状态值（'全部', 'pending', 'in_progress', 'completed'）
        """
        self._status_filter = status
        self.invalidateFilter()  # 触发重新筛选

    def set_category_filter(self, category: str):
        """
        设置分类筛选条件。

        Args:
            category: 分类值（'全部', '工作', '学习', '个人', '其他'）
        """
        self._category_filter = category
        self.invalidateFilter()

    def set_priority_filter(self, priority: str):
        """
        设置优先级筛选条件。

        Args:
            priority: 优先级值（'全部', '高', '中', '低'）
        """
        self._priority_filter = priority
        self.invalidateFilter()

    def set_search_text(self, text: str):
        """
        设置搜索文本。

        在标题和描述中模糊匹配（不区分大小写）。

        Args:
            text: 搜索关键词
        """
        self._search_text = text.strip().lower()
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row: int, source_parent: QModelIndex) -> bool:
        """
        重写筛选逻辑。

        对源模型的每一行调用此方法，返回 True 表示保留，False 表示过滤掉。

        筛选逻辑：
        1. 状态筛选：非"全部"时匹配
        2. 分类筛选：非"全部"时匹配
        3. 优先级筛选：非"全部"时匹配
        4. 文本搜索：标题或描述包含关键词
        5. 所有条件同时满足（AND 逻辑）

        Args:
            source_row: 源模型中的行号
            source_parent: 父索引（表格模型忽略）

        Returns:
            True 保留该行，False 过滤该行
        """
        # 获取源模型中的数据
        source_model = self.sourceModel()
        if not source_model:
            return True

        # 从 UserRole 获取原始 TaskData 对象
        index = source_model.index(source_row, 0, source_parent)
        task: TaskData = source_model.data(index, Qt.ItemDataRole.UserRole)

        if not task:
            return True

        # ── 状态筛选 ──
        if self._status_filter != "全部":
            if task.status != self._status_filter:
                return False

        # ── 分类筛选 ──
        if self._category_filter != "全部":
            if task.category != self._category_filter:
                return False

        # ── 优先级筛选 ──
        if self._priority_filter != "全部":
            expected = TaskData.PRIORITY_REVERSE.get(self._priority_filter)
            if task.priority != expected:
                return False

        # ── 文本搜索（标题和描述中模糊匹配） ──
        if self._search_text:
            title_lower = task.title.lower()
            desc_lower = task.description.lower()
            if self._search_text not in title_lower and \
               self._search_text not in desc_lower:
                return False

        return True

    def lessThan(self, left: QModelIndex, right: QModelIndex) -> bool:
        """
        重写排序比较逻辑。

        特殊处理：
        - 优先级列：按数值排序（高=1, 中=2, 低=3）
        - 默认：按 DisplayRole 字符串排序

        Args:
            left: 左比较项
            right: 右比较项

        Returns:
            left < right
        """
        col = left.column()

        # 优先级列按数值排序
        if col == 3:  # 优先级列
            left_task = self.sourceModel().data(
                self.mapToSource(left), Qt.ItemDataRole.UserRole
            )
            right_task = self.sourceModel().data(
                self.mapToSource(right), Qt.ItemDataRole.UserRole
            )
            if left_task and right_task:
                return left_task.priority < right_task.priority

        # 默认按显示文本排序
        left_data = self.sourceModel().data(
            self.mapToSource(left), Qt.ItemDataRole.DisplayRole
        )
        right_data = self.sourceModel().data(
            self.mapToSource(right), Qt.ItemDataRole.DisplayRole
        )
        return str(left_data).lower() < str(right_data).lower()
