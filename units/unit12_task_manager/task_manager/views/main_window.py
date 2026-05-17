# -*- coding: utf-8 -*-
"""
===============================================================================
主窗口 (TaskManagerWindow)
===============================================================================

任务管理器的主窗口，整合所有子模块。

窗口布局：
    ┌─────────────────────────────────────────────────┐
    │  菜单栏 (文件/视图/帮助)                          │
    ├──────────┬───────────────────┬──────────────────┤
    │          │                   │                  │
    │  侧边栏   │    任务列表        │    任务详情       │
    │ (筛选器)  │   (QTableView)    │   (DetailView)   │
    │          │                   │                  │
    │          ├───────────────────┤                  │
    │          │   统计面板         │                  │
    ├──────────┴───────────────────┴──────────────────┤
    │  状态栏                                           │
    └─────────────────────────────────────────────────┘

键盘快捷键：
  - Ctrl+N : 新建任务
  - Ctrl+F : 聚焦搜索框
  - Delete : 删除选中任务
  - Ctrl+E : 导出 CSV
  - Ctrl+T : 切换主题

功能流程：
  1. 应用启动 → 连接数据库 → 加载任务列表
  2. 用户操作 → CRUD → 数据库更新 → 刷新模型 → 视图自动更新
  3. 筛选/搜索 → QSortFilterProxyModel 过滤 → 视图显示过滤结果
  4. 主题切换 → 重新设置 QSS → 立即生效
"""

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QMenuBar,
    QMenu,
    QStatusBar,
    QMessageBox,
    QFileDialog,
    QLabel,
    QPushButton,
    QToolBar,
    QSizePolicy,
)
from PySide6.QtGui import QAction, QKeySequence, QFont
from PySide6.QtCore import Qt, Signal, QTimer
from typing import Optional

from task_manager.models.database import Database, TaskData
from task_manager.models.task_model import TaskModel, TaskFilterProxyModel
from task_manager.views.task_list_view import TaskListView
from task_manager.views.task_detail_view import TaskDetailView
from task_manager.views.task_dialog import TaskDialog
from task_manager.widgets.sidebar import Sidebar
from task_manager.widgets.search_bar import SearchBar
from task_manager.widgets.statistics_panel import StatisticsPanel
from task_manager.styles.theme import Theme


class TaskManagerWindow(QMainWindow):
    """
    任务管理器主窗口。

    整合所有子组件，协调数据流和用户交互。
    """

    def __init__(self):
        super().__init__()

        # ── 窗口基本属性 ──
        self.setWindowTitle("任务管理器 — PySide6")
        self.resize(1100, 700)
        self.setMinimumSize(800, 500)

        # ── 初始化核心组件 ──
        self._db = Database()                          # 数据库
        self._task_model = TaskModel(self)             # 数据模型
        self._current_theme = Theme.DARK               # 当前主题

        # ── 构建界面 ──
        self._setup_menu_bar()
        self._setup_toolbar()
        self._setup_central_widget()
        self._setup_status_bar()
        self._setup_shortcuts()
        self._setup_connections()

        # ── 应用主题 ──
        Theme.apply_theme(QApplication.instance(), self._current_theme)

        # ── 加载数据 ──
        self._load_tasks()
        self._update_statistics()

        # 状态栏初始消息
        self.statusBar().showMessage("就绪", 3000)

    # ══════════════════════════════════════════════════════════════════════════
    #  菜单栏
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_menu_bar(self):
        """构建菜单栏。"""
        menubar = self.menuBar()

        # ── 文件菜单 ──
        file_menu = menubar.addMenu("文件(&F)")

        new_action = QAction("新建任务(&N)", self)
        new_action.setShortcut(QKeySequence("Ctrl+N"))
        new_action.setStatusTip("创建新任务")
        new_action.triggered.connect(self._on_add_task)
        file_menu.addAction(new_action)

        file_menu.addSeparator()

        # 导出 CSV
        export_action = QAction("导出 CSV(&E)...", self)
        export_action.setShortcut(QKeySequence("Ctrl+E"))
        export_action.setStatusTip("导出所有任务为 CSV 文件")
        export_action.triggered.connect(self._on_export_csv)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # ── 视图菜单 ──
        view_menu = menubar.addMenu("视图(&V)")

        refresh_action = QAction("刷新(&R)", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self._on_refresh)
        view_menu.addAction(refresh_action)

        view_menu.addSeparator()

        # 主题切换
        theme_action = QAction("切换主题(&T)", self)
        theme_action.setShortcut(QKeySequence("Ctrl+T"))
        theme_action.setStatusTip("在亮色和暗色主题间切换")
        theme_action.triggered.connect(self._on_toggle_theme)
        view_menu.addAction(theme_action)

        # ── 帮助菜单 ──
        help_menu = menubar.addMenu("帮助(&H)")

        about_action = QAction("关于(&A)...", self)
        about_action.triggered.connect(self._on_about)
        help_menu.addAction(about_action)

    # ══════════════════════════════════════════════════════════════════════════
    #  工具栏
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_toolbar(self):
        """构建工具栏。"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)

        # 新建任务按钮
        add_action = QAction("➕ 新建任务", self)
        add_action.triggered.connect(self._on_add_task)
        toolbar.addAction(add_action)

        toolbar.addSeparator()

        # 搜索栏
        self._search_bar = SearchBar(placeholder="搜索任务标题或描述...")
        toolbar.addWidget(self._search_bar)

        self.addToolBar(toolbar)

    # ══════════════════════════════════════════════════════════════════════════
    #  中央部件
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_central_widget(self):
        """构建中央部件（三栏布局 + 底部统计面板）。"""
        central = QWidget()
        self.setCentralWidget(central)

        # 主垂直布局
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── 水平分割器：左侧边栏 | 任务列表 | 详情面板 ──
        h_splitter = QSplitter(Qt.Orientation.Horizontal)

        # 左侧边栏
        self._sidebar = Sidebar()
        h_splitter.addWidget(self._sidebar)

        # 中间：任务列表
        self._task_list = TaskListView()
        self._task_list.set_task_model(self._task_model)
        h_splitter.addWidget(self._task_list)

        # 右侧：任务详情
        self._detail_view = TaskDetailView()
        h_splitter.addWidget(self._detail_view)

        # 设置初始比例（左:中:右 = 1:3:2）
        h_splitter.setStretchFactor(0, 1)
        h_splitter.setStretchFactor(1, 3)
        h_splitter.setStretchFactor(2, 2)

        main_layout.addWidget(h_splitter, stretch=3)

        # ── 底部：统计面板 ──
        self._stats_panel = StatisticsPanel()
        self._stats_panel.setMinimumHeight(180)
        self._stats_panel.setMaximumHeight(220)
        main_layout.addWidget(self._stats_panel)

    # ══════════════════════════════════════════════════════════════════════════
    #  状态栏
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_status_bar(self):
        """构建状态栏（显示任务统计摘要）。"""
        statusbar = self.statusBar()

        self._status_count_label = QLabel("任务: 0")
        statusbar.addPermanentWidget(self._status_count_label)

        self._status_theme_label = QLabel("🌙 暗色")
        statusbar.addPermanentWidget(self._status_theme_label)

    # ══════════════════════════════════════════════════════════════════════════
    #  键盘快捷键
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_shortcuts(self):
        """注册额外的键盘快捷键（菜单已处理的除外）。"""
        # Ctrl+F — 聚焦搜索框
        search_shortcut = QAction(self)
        search_shortcut.setShortcut(QKeySequence("Ctrl+F"))
        search_shortcut.triggered.connect(self._search_bar.set_focus)
        self.addAction(search_shortcut)

    # ══════════════════════════════════════════════════════════════════════════
    #  信号连接
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_connections(self):
        """连接所有子组件的信号。"""
        # ── 侧边栏筛选 ──
        self._sidebar.statusFilterChanged.connect(
            self._task_list.proxy_model().set_status_filter
        )
        self._sidebar.categoryFilterChanged.connect(
            self._task_list.proxy_model().set_category_filter
        )
        self._sidebar.priorityFilterChanged.connect(
            self._task_list.proxy_model().set_priority_filter
        )

        # 筛选变化后更新统计（统计显示当前筛选结果）
        self._sidebar.statusFilterChanged.connect(lambda _: self._update_statistics())
        self._sidebar.categoryFilterChanged.connect(lambda _: self._update_statistics())
        self._sidebar.priorityFilterChanged.connect(lambda _: self._update_statistics())

        # ── 搜索栏 ──
        self._search_bar.searchRequested.connect(
            self._task_list.proxy_model().set_search_text
        )

        # ── 任务列表选择 ──
        self._task_list.taskSelected.connect(self._detail_view.show_task)

        # ── 任务列表双击 ──
        self._task_list.taskDoubleClicked.connect(self._on_edit_task)

        # ── 任务列表右键菜单 ──
        self._task_list.taskEditRequested.connect(self._on_edit_task)
        self._task_list.taskDeleteRequested.connect(self._on_delete_task)
        self._task_list.taskMarkCompleted.connect(self._on_toggle_complete)

        # ── 详情面板按钮 ──
        self._detail_view.editRequested.connect(self._on_edit_task)
        self._detail_view.deleteRequested.connect(self._on_delete_task)
        self._detail_view.markCompleted.connect(self._on_toggle_complete)

    # ══════════════════════════════════════════════════════════════════════════
    #  数据操作
    # ══════════════════════════════════════════════════════════════════════════

    def _load_tasks(self):
        """从数据库加载所有任务并更新模型。"""
        tasks = self._db.get_all_tasks()
        self._task_model.set_tasks(tasks)
        self._update_status_bar()

    def _refresh_model(self):
        """刷新数据模型（数据库 → 模型 → 视图）。"""
        tasks = self._db.get_all_tasks()
        self._task_model.set_tasks(tasks)
        self._update_status_bar()
        self._update_statistics()

    def _on_add_task(self):
        """
        添加新任务。

        流程：
        1. 打开 TaskDialog（添加模式）
        2. 用户填写表单
        3. 验证通过后写入数据库
        4. 刷新模型
        """
        dialog = TaskDialog(self)  # 不传 task → 添加模式
        if dialog.exec() == TaskDialog.DialogCode.Accepted:
            task_data = dialog.get_task_data()
            self._db.add_task(task_data)
            self._refresh_model()
            self.statusBar().showMessage(f"✅ 已创建任务: {task_data.title}", 3000)

    def _on_edit_task(self, task: TaskData):
        """
        编辑已有任务。

        Args:
            task: 要编辑的任务数据
        """
        dialog = TaskDialog(self, task=task)  # 传 task → 编辑模式
        if dialog.exec() == TaskDialog.DialogCode.Accepted:
            updated_data = dialog.get_task_data()
            self._db.update_task(updated_data)
            self._refresh_model()
            self.statusBar().showMessage(f"✅ 已更新任务: {updated_data.title}", 3000)

    def _on_delete_task(self, task_id: int):
        """
        删除任务（带确认）。

        使用 QMessageBox.question 确认操作，
        防止误删。

        Args:
            task_id: 要删除的任务 ID
        """
        task = self._db.get_task(task_id)
        if not task:
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除任务「{task.title}」吗？\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._db.delete_task(task_id)
            self._refresh_model()
            # 清空详情面板
            self._detail_view.show_task(None)
            self.statusBar().showMessage(f"🗑️ 已删除任务: {task.title}", 3000)

    def _on_toggle_complete(self, task_id: int):
        """
        切换任务完成状态。

        完成 → 取消完成，反之亦然。

        Args:
            task_id: 任务 ID
        """
        task = self._db.get_task(task_id)
        if not task:
            return

        if task.status == "completed":
            task.status = "pending"
        else:
            task.status = "completed"

        self._db.update_task(task)
        self._refresh_model()

        # 更新详情面板（如果当前正在查看此任务）
        current = self._detail_view._current_task
        if current and current.id == task_id:
            self._detail_view.show_task(task)

        status_text = "取消完成" if task.status == "pending" else "标记完成"
        self.statusBar().showMessage(f"✅ {status_text}: {task.title}", 3000)

    # ══════════════════════════════════════════════════════════════════════════
    #  导出功能
    # ══════════════════════════════════════════════════════════════════════════

    def _on_export_csv(self):
        """导出任务为 CSV 文件。"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出 CSV",
            f"tasks_{QDate.currentDate().toString('yyyyMMdd')}.csv",
            "CSV 文件 (*.csv);;所有文件 (*)"
        )

        if not file_path:
            return

        try:
            count = self._db.export_to_csv(file_path)
            QMessageBox.information(
                self,
                "导出成功",
                f"已成功导出 {count} 个任务到：\n{file_path}"
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "导出失败",
                f"导出 CSV 时出错：\n{str(e)}"
            )

    # ══════════════════════════════════════════════════════════════════════════
    #  主题切换
    # ══════════════════════════════════════════════════════════════════════════

    def _on_toggle_theme(self):
        """
        切换亮色/暗色主题。

        直接重新设置 QSS 样式表，所有控件立即生效。
        无需重启应用。
        """
        if self._current_theme == Theme.DARK:
            self._current_theme = Theme.LIGHT
            self._status_theme_label.setText("☀️ 亮色")
        else:
            self._current_theme = Theme.DARK
            self._status_theme_label.setText("🌙 暗色")

        Theme.apply_theme(QApplication.instance(), self._current_theme)
        self.statusBar().showMessage(
            f"🎨 已切换到{'亮色' if self._current_theme == Theme.LIGHT else '暗色'}主题", 2000
        )

    # ══════════════════════════════════════════════════════════════════════════
    #  其他操作
    # ══════════════════════════════════════════════════════════════════════════

    def _on_refresh(self):
        """手动刷新任务列表。"""
        self._refresh_model()
        self.statusBar().showMessage("🔄 已刷新", 2000)

    def _on_about(self):
        """显示关于对话框。"""
        QMessageBox.about(
            self,
            "关于任务管理器",
            "<h2>📋 任务管理器 v1.0</h2>"
            "<p>基于 PySide6 的桌面任务管理应用</p>"
            "<p>功能：</p>"
            "<ul>"
            "<li>任务 CRUD（增删改查）</li>"
            "<li>分类筛选与搜索</li>"
            "<li>统计图表</li>"
            "<li>亮色/暗色主题</li>"
            "<li>CSV 导出</li>"
            "<li>SQLite 数据持久化</li>"
            "</ul>"
            "<p><i>PySide6 QSS 课程 — Unit 12 实战项目</i></p>"
        )

    def _update_status_bar(self):
        """更新状态栏的任务计数。"""
        total = self._task_model.rowCount()
        self._status_count_label.setText(f"任务: {total}")

    def _update_statistics(self):
        """更新统计面板。"""
        stats = self._db.get_statistics()
        self._stats_panel.update_stats(stats)

    # ══════════════════════════════════════════════════════════════════════════
    #  关闭事件
    # ══════════════════════════════════════════════════════════════════════════

    def closeEvent(self, event):
        """
        窗口关闭事件。

        关闭数据库连接确保数据完整性。
        """
        self._db.close()
        event.accept()


# 必要的导入（在文件末尾以支持循环引用检查）
from PySide6.QtCore import QDate
from PySide6.QtWidgets import QApplication
