#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
Unit 9: 对话框与主窗口 — 简易文本编辑器
===============================================================================

本文件演示了 PySide6 中 QMainWindow、对话框、消息框等核心组件的用法，
并构建了一个功能完整的简易文本编辑器。

覆盖知识点：
  1. QMainWindow 完整结构（菜单栏、工具栏、状态栏、中央部件、DockWidget）
  2. QMenuBar + QMenu + QAction（带快捷键和图标）
  3. QToolBar（可拖拽、带分隔符）
  4. QStatusBar（临时消息、永久组件）
  5. QDockWidget（可停靠面板）
  6. QDialog（模态/非模态对话框）
  7. QMessageBox（information, warning, critical, question）
  8. QFileDialog（打开/保存文件对话框）
  9. QColorDialog, QFontDialog, QInputDialog
  10. QWizard / QWizardPage（向导式对话框）
  11. QSS 样式表美化

运行方式：
    python main.py

作者：PySide6 QSS 课程
===============================================================================
"""

import sys
import os
from PySide6.QtWidgets import (
    # ── 主窗口与核心部件 ──
    QApplication,
    QMainWindow,
    QTextEdit,
    QDockWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QLabel,
    QPushButton,
    # ── 菜单与工具栏 ──
    QMenuBar,
    QMenu,
    QToolBar,
    QStatusBar,
    # ── 动作 ──
    QAction,
    # ── 对话框 ──
    QDialog,
    QDialogButtonBox,
    QMessageBox,
    QFileDialog,
    QColorDialog,
    QFontDialog,
    QInputDialog,
    QWizard,
    QWizardPage,
    QLineEdit,
    QTextEdit as QTextEditWidget,
    QCheckBox,
    QComboBox,
    QGroupBox,
    QFormLayout,
    # ── 文件信息 ──
    QFileInfo,
    QTextDocumentWriter,
)
from PySide6.QtGui import (
    QIcon,
    QKeySequence,
    QActionGroup,
    QColor,
    QFont,
    QTextCursor,
    QTextDocument,
)
from PySide6.QtCore import (
    Qt,
    QSize,
    QTimer,
    Signal,
    QUrl,
)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义向导对话框 — 演示 QWizard / QWizardPage 的用法                      ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class NewProjectWizard(QWizard):
    """
    新建项目向导对话框。

    QWizard 提供了一种向导式的用户界面，通过多个页面引导用户完成复杂操作。
    每个页面是一个 QWizardPage，包含特定的输入控件。
    向导顶部自动显示 "上一步/下一步/完成/取消" 按钮。
    """

    def __init__(self, parent=None):
        """初始化向导，添加两个页面。"""
        super().__init__(parent)

        # 设置向导标题和窗口大小
        self.setWindowTitle("新建项目向导")
        self.setMinimumSize(500, 400)
        # 设置向导样式：ClassicStyle（经典）、ModernStyle（现代）、MacStyle（macOS）
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)

        # ── 添加页面 ──
        # addPage() 返回页面 ID，可用于条件跳转
        self.addPage(self._create_intro_page())       # 第 1 页：项目基本信息
        self.addPage(self._create_config_page())       # 第 2 页：配置选项

    def _create_intro_page(self) -> QWizardPage:
        """
        创建向导第 1 页：项目基本信息。

        该页面收集项目的名称和保存路径。
        registerField() 将控件值注册到向导的字段系统中，
        后续页面可通过 field("field_name") 获取值。
        """
        page = QWizardPage()
        page.setTitle("项目基本信息")
        page.setSubTitle("请输入新项目的基本信息。")

        # 创建表单布局
        layout = QFormLayout()

        # 项目名称输入框
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如：我的项目")
        layout.addRow("项目名称：", self.name_edit)

        # 项目路径输入框
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("例如：/Users/username/projects")
        self.path_edit.setText(os.path.expanduser("~"))  # 默认用户主目录
        layout.addRow("保存路径：", self.path_edit)

        page.setLayout(layout)

        # ── 注册字段 ──
        # 将控件注册到向导的字段系统，名称以 "*" 结尾表示必填字段
        # registerField(name, widget, property, changedSignal)
        page.registerField("project_name*", self.name_edit)
        page.registerField("project_path*", self.path_edit)

        return page

    def _create_config_page(self) -> QWizardPage:
        """创建向导第 2 页：配置选项。"""
        page = QWizardPage()
        page.setTitle("配置选项")
        page.setSubTitle("请选择项目的初始配置。")

        layout = QVBoxLayout()

        # 项目类型选择
        type_group = QGroupBox("项目类型")
        type_layout = QVBoxLayout()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Python 项目", "C++ 项目", "Web 项目", "其他"])
        type_layout.addWidget(self.type_combo)
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)

        # 额外选项
        self.git_check = QCheckBox("初始化 Git 仓库")
        self.git_check.setChecked(True)  # 默认勾选
        layout.addWidget(self.git_check)

        self.readme_check = QCheckBox("创建 README.md")
        self.readme_check.setChecked(True)
        layout.addWidget(self.readme_check)

        layout.addStretch()
        page.setLayout(layout)

        # 注册字段
        page.registerField("project_type", self.type_combo, "currentText")
        page.registerField("init_git", self.git_check)
        page.registerField("create_readme", self.readme_check)

        return page


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  自定义关于对话框 — 演示 QDialog（模态对话框）的用法                       ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class AboutDialog(QDialog):
    """
    关于对话框 — 自定义模态对话框。

    通过继承 QDialog 创建自定义对话框：
    - 模态对话框（modal）：阻塞父窗口交互，直到对话框关闭
    - 非模态对话框（modeless）：不阻塞父窗口，使用 show() 而非 exec()
    """

    def __init__(self, parent=None):
        """初始化关于对话框。"""
        super().__init__(parent)

        # ── 对话框基本设置 ──
        self.setWindowTitle("关于简易文本编辑器")
        self.setFixedSize(400, 250)  # 固定大小，不允许调整
        # setModal(True) 设置模态（也可在 exec() 前调用）
        # 注：exec() 默认以模态方式运行，show() 默认非模态
        self.setModal(True)

        # ── 布局 ──
        layout = QVBoxLayout()
        layout.setSpacing(12)

        # 应用图标/标题
        title_label = QLabel("📝 简易文本编辑器")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # 版本信息
        version_label = QLabel("版本 1.0.0")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet("color: #666;")
        layout.addWidget(version_label)

        # 描述
        desc_label = QLabel(
            "这是一个基于 PySide6 的简易文本编辑器，\n"
            "演示了 QMainWindow、对话框、QSS 等核心组件的用法。"
        )
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        layout.addStretch()

        # ── 标准按钮组（确定/取消） ──
        # QDialogButtonBox 自动处理按钮信号连接
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(self.accept)   # 点击确定 → accept()
        # reject() 等效于点击关闭按钮
        layout.addWidget(button_box)

        self.setLayout(layout)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  QSS 样式表 — 全局美化                                                      ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

# ── 全局 QSS 样式表 ──
# QSS（Qt Style Sheets）语法类似 CSS，用于定制 Qt 控件外观。
# 支持选择器：#id、.class、Type、Type[property="value"]、伪状态 :hover :pressed 等
APP_STYLE_SHEET = """
/* ===== 全局默认字体 ===== */
* {
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

/* ===== 主窗口背景 ===== */
QMainWindow {
    background-color: #1e1e2e;
}

/* ===== 菜单栏 ===== */
QMenuBar {
    background-color: #2d2d3f;
    color: #cdd6f4;
    border-bottom: 1px solid #45475a;
    padding: 2px 0px;
}

QMenuBar::item {
    padding: 4px 10px;
    background: transparent;
    border-radius: 4px;
    margin: 2px 2px;
}

QMenuBar::item:selected {
    background-color: #45475a;
}

/* ===== 下拉菜单 ===== */
QMenu {
    background-color: #2d2d3f;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 4px 0px;
}

QMenu::item {
    padding: 6px 30px 6px 20px;
    border-radius: 4px;
    margin: 2px 4px;
}

QMenu::item:selected {
    background-color: #45475a;
}

QMenu::separator {
    height: 1px;
    background-color: #45475a;
    margin: 4px 10px;
}

/* ===== 工具栏 ===== */
QToolBar {
    background-color: #313244;
    border-bottom: 1px solid #45475a;
    padding: 2px;
    spacing: 4px;
}

QToolBar::separator {
    width: 2px;
    background-color: #45475a;
    margin: 4px 2px;
}

QToolButton {
    color: #cdd6f4;
    background: transparent;
    border: none;
    border-radius: 4px;
    padding: 4px 8px;
}

QToolButton:hover {
    background-color: #45475a;
}

QToolButton:pressed {
    background-color: #585b70;
}

/* ===== 状态栏 ===== */
QStatusBar {
    background-color: #181825;
    color: #a6adc8;
    border-top: 1px solid #45475a;
    padding: 2px 8px;
    font-size: 12px;
}

/* ===== 文本编辑器 ===== */
QTextEdit {
    background-color: #1e1e2e;
    color: #cdd6f4;
    border: none;
    selection-background-color: #585b70;
    padding: 8px;
    font-family: "JetBrains Mono", "Fira Code", "Menlo", monospace;
    font-size: 14px;
}

/* ===== 停靠面板 ===== */
QDockWidget {
    color: #cdd6f4;
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}

QDockWidget::title {
    background-color: #313244;
    padding: 6px 10px;
    border-bottom: 1px solid #45475a;
    text-align: left;
}

/* ===== 大纲树形控件 ===== */
QTreeWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    border: none;
    alternate-background-color: #181825;
}

QTreeWidget::item {
    padding: 4px 6px;
    border-radius: 3px;
}

QTreeWidget::item:selected {
    background-color: #45475a;
}

QTreeWidget::item:hover {
    background-color: #313244;
}

/* ===== QSplitter 分隔条 ===== */
QSplitter::handle {
    background-color: #45475a;
}

QSplitter::handle:horizontal {
    width: 2px;
}

/* ===== 对话框 ===== */
QDialog {
    background-color: #1e1e2e;
    color: #cdd6f4;
}

QLabel {
    color: #cdd6f4;
}

QLineEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 6px 10px;
    selection-background-color: #585b70;
}

QLineEdit:focus {
    border-color: #89b4fa;
}

QComboBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 6px 10px;
}

QComboBox::drop-down {
    border: none;
    padding-right: 6px;
}

QComboBox QAbstractItemView {
    background-color: #2d2d3f;
    color: #cdd6f4;
    border: 1px solid #45475a;
    selection-background-color: #45475a;
}

QCheckBox {
    color: #cdd6f4;
    spacing: 8px;
}

QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: none;
    border-radius: 4px;
    padding: 6px 16px;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #585b70;
}

QPushButton:pressed {
    background-color: #6c7086;
}

QPushButton:default {
    background-color: #89b4fa;
    color: #1e1e2e;
}

QGroupBox {
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 16px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0px 6px;
}

/* ===== 向导 ===== */
QWizard {
    background-color: #1e1e2e;
}
"""


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  主窗口 — 简易文本编辑器                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class TextEditor(QMainWindow):
    """
    简易文本编辑器主窗口。

    继承 QMainWindow，展示完整的应用程序框架：
    - 菜单栏（QMenuBar）：文件、编辑、格式、帮助
    - 工具栏（QToolBar）：常用操作按钮
    - 状态栏（QStatusBar）：行号、列号、文件路径
    - 中央部件：QTextEdit 文本编辑区
    - 停靠面板（QDockWidget）：右侧大纲视图
    """

    # 定义信号：当文本内容变化时发出（用于更新大纲）
    content_changed = Signal()

    def __init__(self):
        """初始化主窗口，构建完整的界面结构。"""
        super().__init__()

        # ── 窗口基本属性 ──
        self.setWindowTitle("简易文本编辑器 - PySide6 QSS 课程")
        # 设置初始窗口大小
        self.resize(1000, 650)
        # 设置最小窗口大小，防止界面被压缩变形
        self.setMinimumSize(600, 400)

        # ── 当前文件路径（新建文件为 None） ──
        self._current_file: str | None = None
        # 文件是否已修改标志
        self._modified: bool = False

        # ── 构建界面 ──
        self._setup_ui()
        self._setup_menubar()
        self._setup_toolbar()
        self._setup_statusbar()
        self._setup_dock_widget()
        self._setup_connections()

        # ── 应用 QSS 样式 ──
        self.setStyleSheet(APP_STYLE_SHEET)

        # 初始化空文档
        self._on_new_file()

    # ══════════════════════════════════════════════════════════════════════════
    #  界面布局
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_ui(self):
        """设置界面核心组件。"""
        # ── 中央部件：QTextEdit ──
        # QMainWindow 需要 setCentralWidget() 设置中央区域
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("在此输入文本...")
        # 启用撤销/重做
        self.text_edit.setUndoRedoEnabled(True)
        # 设置 Tab 键宽度（4 个空格）
        self.text_edit.setTabStopDistance(40)
        self.setCentralWidget(self.text_edit)

    def _setup_dock_widget(self):
        """
        设置停靠面板（QDockWidget）。

        QDockWidget 提供可拖拽、可悬浮、可停靠的侧边面板。
        常用停靠区域：
        - LeftDockWidgetArea   — 左侧
        - RightDockWidgetArea  — 右侧
        - TopDockWidgetArea    — 顶部
        - BottomDockWidgetArea — 底部
        - AllDockWidgetAreas   — 所有区域
        - NoDockWidgetArea     — 不可停靠（只能悬浮）
        """
        # 创建大纲停靠面板
        self.outline_dock = QDockWidget("📋 文档大纲", self)
        # 设置允许的停靠区域（左或右）
        self.outline_dock.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea
        )
        # 设置可关闭
        self.outline_dock.setFeatures(
            QDockWidget.DockWidgetFeature.DockWidgetMovable |
            QDockWidget.DockWidgetFeature.DockWidgetClosable
        )
        # 设置初始宽度
        self.outline_dock.setMinimumWidth(180)

        # ── 大纲树形控件 ──
        self.outline_tree = QTreeWidget()
        self.outline_tree.setHeaderHidden(True)  # 隐藏表头
        self.outline_tree.setIndentation(20)      # 缩进
        # 设置交替行颜色（配合 QSS alternate-background-color）
        self.outline_tree.setAlternatingRowColors(True)

        # 放入 DockWidget
        self.outline_dock.setWidget(self.outline_tree)

        # 添加到主窗口右侧
        self.addDockWidget(
            Qt.DockWidgetArea.RightDockWidgetArea,
            self.outline_dock
        )

    # ══════════════════════════════════════════════════════════════════════════
    #  菜单栏
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_menubar(self):
        """
        构建菜单栏。

        QMainWindow.menuBar() 返回 QMenuBar。
        通过 addMenu() 添加菜单，addAction() 添加菜单项。
        QAction 是 Qt 中的动作抽象，可同时出现在菜单、工具栏和快捷键中。
        """
        menubar = self.menuBar()

        # ── 文件菜单 ──
        file_menu = menubar.addMenu("文件(&F)")  # &F 定义 Alt+F 快捷键

        # 新建：Ctrl+N
        new_action = QAction("新建(&N)", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)  # 标准快捷键 Ctrl+N
        new_action.setStatusTip("创建新文档")  # 状态栏提示
        new_action.triggered.connect(self._on_new_file)
        file_menu.addAction(new_action)

        # 打开：Ctrl+O
        open_action = QAction("打开(&O)...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)  # Ctrl+O
        open_action.setStatusTip("打开文件")
        open_action.triggered.connect(self._on_open_file)
        file_menu.addAction(open_action)

        # 保存：Ctrl+S
        save_action = QAction("保存(&S)", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)  # Ctrl+S
        save_action.setStatusTip("保存当前文件")
        save_action.triggered.connect(self._on_save_file)
        file_menu.addAction(save_action)

        # 另存为：Ctrl+Shift+S
        save_as_action = QAction("另存为(&A)...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)  # Ctrl+Shift+S
        save_as_action.setStatusTip("另存为新文件")
        save_as_action.triggered.connect(self._on_save_file_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()  # 分隔线

        # 导出为 Markdown（演示 QFileDialog 保存对话框）
        export_action = QAction("导出 Markdown...", self)
        export_action.setStatusTip("导出为 Markdown 文件")
        export_action.triggered.connect(self._on_export_markdown)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        # 退出：Ctrl+Q
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.setStatusTip("退出应用程序")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # ── 编辑菜单 ──
        edit_menu = menubar.addMenu("编辑(&E)")

        # 撤销：Ctrl+Z
        undo_action = QAction("撤销(&U)", self)
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        undo_action.triggered.connect(self.text_edit.undo)
        edit_menu.addAction(undo_action)

        # 重做：Ctrl+Y 或 Ctrl+Shift+Z
        redo_action = QAction("重做(&R)", self)
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        redo_action.triggered.connect(self.text_edit.redo)
        edit_menu.addAction(redo_action)

        edit_menu.addSeparator()

        # 剪切：Ctrl+X
        cut_action = QAction("剪切(&T)", self)
        cut_action.setShortcut(QKeySequence.StandardKey.Cut)
        cut_action.triggered.connect(self.text_edit.cut)
        edit_menu.addAction(cut_action)

        # 复制：Ctrl+C
        copy_action = QAction("复制(&C)", self)
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        copy_action.triggered.connect(self.text_edit.copy)
        edit_menu.addAction(copy_action)

        # 粘贴：Ctrl+V
        paste_action = QAction("粘贴(&P)", self)
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        paste_action.triggered.connect(self.text_edit.paste)
        edit_menu.addAction(paste_action)

        edit_menu.addSeparator()

        # 全选：Ctrl+A
        select_all_action = QAction("全选(&A)", self)
        select_all_action.setShortcut(QKeySequence.StandardKey.SelectAll)
        select_all_action.triggered.connect(self.text_edit.selectAll)
        edit_menu.addAction(select_all_action)

        # ── 格式菜单 ──
        format_menu = menubar.addMenu("格式(&O)")

        # 字体设置 — 使用 QFontDialog
        font_action = QAction("字体(&F)...", self)
        font_action.setShortcut(QKeySequence("Ctrl+D"))
        font_action.setStatusTip("设置文本字体")
        font_action.triggered.connect(self._on_select_font)
        format_menu.addAction(font_action)

        # 颜色设置 — 使用 QColorDialog
        color_action = QAction("文字颜色(&C)...", self)
        color_action.setStatusTip("设置文字颜色")
        color_action.triggered.connect(self._on_select_color)
        format_menu.addAction(color_action)

        format_menu.addSeparator()

        # 插入当前时间 — 使用 QInputDialog 演示
        insert_time_action = QAction("插入内容...", self)
        insert_time_action.setStatusTip("使用输入对话框插入内容")
        insert_time_action.triggered.connect(self._on_insert_content)
        format_menu.addAction(insert_time_action)

        # ── 工具菜单 ──
        tools_menu = menubar.addMenu("工具(&T)")

        # 新建项目向导 — 使用 QWizard
        wizard_action = QAction("新建项目向导...", self)
        wizard_action.setStatusTip("打开新建项目向导对话框")
        wizard_action.triggered.connect(self._on_show_wizard)
        tools_menu.addAction(wizard_action)

        # 字数统计 — 使用 QMessageBox.information
        stats_action = QAction("字数统计", self)
        stats_action.setStatusTip("统计文档字数")
        stats_action.triggered.connect(self._on_word_count)
        tools_menu.addAction(stats_action)

        # ── 帮助菜单 ──
        help_menu = menubar.addMenu("帮助(&H)")

        # 关于 — 使用自定义 QDialog
        about_action = QAction("关于(&A)...", self)
        about_action.triggered.connect(self._on_show_about)
        help_menu.addAction(about_action)

        # 关于 Qt
        about_qt_action = QAction("关于 Qt...", self)
        about_qt_action.triggered.connect(QApplication.instance().aboutQt)
        help_menu.addAction(about_qt_action)

    # ══════════════════════════════════════════════════════════════════════════
    #  工具栏
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_toolbar(self):
        """
        构建工具栏。

        QToolBar 提供快速访问常用功能的按钮组。
        默认可拖拽、可悬浮、可隐藏（右键菜单切换）。
        通过 addAction() 复用已创建的 QAction，或直接添加 QAction。
        """
        # 创建主工具栏
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(True)     # 允许拖拽移动
        toolbar.setFloatable(True)   # 允许悬浮
        toolbar.setIconSize(QSize(20, 20))  # 图标尺寸
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        # ── 添加动作（复用菜单中的 QAction，也可直接创建新的） ──
        # 方法 1：直接创建新的 QAction 用于工具栏
        new_btn = QAction("新建", self)
        new_btn.setStatusTip("新建文档")
        new_btn.triggered.connect(self._on_new_file)
        toolbar.addAction(new_btn)

        open_btn = QAction("打开", self)
        open_btn.setStatusTip("打开文件")
        open_btn.triggered.connect(self._on_open_file)
        toolbar.addAction(open_btn)

        save_btn = QAction("保存", self)
        save_btn.setStatusTip("保存文件")
        save_btn.triggered.connect(self._on_save_file)
        toolbar.addAction(save_btn)

        # 分隔符
        toolbar.addSeparator()

        # 方法 2：通过 addAction(text, slot) 快捷创建
        cut_btn = toolbar.addAction("剪切")
        cut_btn.triggered.connect(self.text_edit.cut)

        copy_btn = toolbar.addAction("复制")
        copy_btn.triggered.connect(self.text_edit.copy)

        paste_btn = toolbar.addAction("粘贴")
        paste_btn.triggered.connect(self.text_edit.paste)

        toolbar.addSeparator()

        undo_btn = toolbar.addAction("撤销")
        undo_btn.triggered.connect(self.text_edit.undo)

        redo_btn = toolbar.addAction("重做")
        redo_btn.triggered.connect(self.text_edit.redo)

        # 添加到主窗口
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, toolbar)

    # ══════════════════════════════════════════════════════════════════════════
    #  状态栏
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_statusbar(self):
        """
        构建状态栏。

        QStatusBar 提供三种信息显示方式：
        1. showMessage(text, timeout) — 临时消息（自动消失）
        2. addPermanentWidget()       — 永久组件（右侧，不消失）
        3. addWidget()                — 普通组件（左侧，可被临时消息覆盖）
        """
        statusbar = self.statusBar()

        # ── 左侧：文件路径标签（普通组件，会被临时消息覆盖） ──
        self.file_label = QLabel("未命名文件")
        self.file_label.setStyleSheet("padding: 0 8px;")
        statusbar.addWidget(self.file_label)

        # ── 右侧：永久组件（不会被临时消息覆盖） ──
        # 1. 行列号
        self.cursor_label = QLabel("行: 1  列: 1")
        self.cursor_label.setStyleSheet("padding: 0 8px;")
        statusbar.addPermanentWidget(self.cursor_label)

        # 2. 文件状态
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("padding: 0 8px; color: #a6e3a1;")
        statusbar.addPermanentWidget(self.status_label)

        # 显示初始消息（3 秒后自动消失）
        statusbar.showMessage("欢迎使用简易文本编辑器！", 3000)

    # ══════════════════════════════════════════════════════════════════════════
    #  信号连接
    # ══════════════════════════════════════════════════════════════════════════

    def _setup_connections(self):
        """
        连接信号和槽。

        将界面元素的事件（信号）连接到处理函数（槽）。
        """
        # 文本内容变化 → 更新修改状态
        self.text_edit.textChanged.connect(self._on_text_changed)
        # 光标位置变化 → 更新状态栏行列号
        self.text_edit.cursorPositionChanged.connect(self._on_cursor_changed)
        # 大纲树点击 → 跳转到对应位置（示意）
        self.outline_tree.itemClicked.connect(self._on_outline_clicked)

    # ══════════════════════════════════════════════════════════════════════════
    #  文件操作
    # ══════════════════════════════════════════════════════════════════════════

    def _on_new_file(self):
        """新建文件 — 清空编辑器。"""
        if self._maybe_save():
            self.text_edit.clear()
            self._current_file = None
            self._modified = False
            self._update_window_title()
            self._update_outline()
            self.statusBar().showMessage("已创建新文档", 2000)

    def _on_open_file(self):
        """
        打开文件 — 使用 QFileDialog.getOpenFileName()。

        QFileDialog 提供平台原生的文件选择对话框：
        - getOpenFileName()     — 选择单个文件
        - getOpenFileNames()    — 选择多个文件
        - getSaveFileName()     — 保存文件路径
        - getExistingDirectory()— 选择目录
        """
        if not self._maybe_save():
            return

        # 打开文件对话框
        file_path, _ = QFileDialog.getOpenFileName(
            self,                           # 父窗口
            "打开文件",                      # 对话框标题
            "",                             # 初始目录（空 = 上次目录或用户目录）
            # 文件类型过滤器（格式："描述 (*.ext1 *.ext2);;描述2 (*.ext3)"）
            "文本文件 (*.txt *.md *.py *.html *.css);;所有文件 (*)"
        )

        if file_path:
            self._load_file(file_path)

    def _on_save_file(self):
        """保存文件。如果已有路径则直接保存，否则弹出另存为对话框。"""
        if self._current_file:
            self._save_file(self._current_file)
        else:
            self._on_save_file_as()

    def _on_save_file_as(self):
        """
        另存为 — 使用 QFileDialog.getSaveFileName()。
        如果文件已存在会弹出确认覆盖对话框。
        """
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "另存为",
            self._current_file or "",
            "文本文件 (*.txt);;Markdown (*.md);;Python (*.py);;所有文件 (*)"
        )

        if file_path:
            self._save_file(file_path)

    def _load_file(self, path: str):
        """从指定路径加载文件内容。"""
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.text_edit.setPlainText(content)
            self._current_file = path
            self._modified = False
            self._update_window_title()
            self._update_outline()
            self.statusBar().showMessage(f"已打开: {path}", 3000)
        except Exception as e:
            # ── 使用 QMessageBox.critical 显示错误 ──
            QMessageBox.critical(
                self,
                "打开文件失败",
                f"无法打开文件：\n{path}\n\n错误：{e}"
            )

    def _save_file(self, path: str):
        """保存文件到指定路径。"""
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.text_edit.toPlainText())
            self._current_file = path
            self._modified = False
            self._update_window_title()
            self.statusBar().showMessage(f"已保存: {path}", 3000)
        except Exception as e:
            QMessageBox.critical(self, "保存文件失败", f"错误：{e}")

    def _maybe_save(self) -> bool:
        """
        检查是否有未保存的更改，如有则询问用户。

        使用 QMessageBox.question 显示带有多个按钮的确认对话框。
        返回值：True 继续操作，False 取消操作。
        """
        if not self._modified:
            return True

        # ── QMessageBox.question — 询问对话框 ──
        # 返回值为 StandardButton 枚举
        ret = QMessageBox.question(
            self,
            "未保存的更改",
            "当前文档有未保存的更改。\n是否保存后再继续？",
            # 三个按钮：保存 | 不保存 | 取消
            QMessageBox.StandardButton.Save |
            QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save  # 默认按钮
        )

        if ret == QMessageBox.StandardButton.Save:
            self._on_save_file()
            return True
        elif ret == QMessageBox.StandardButton.Discard:
            return True
        else:  # Cancel
            return False

    def _on_export_markdown(self):
        """导出为 Markdown 文件 — 演示文件保存对话框。"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出 Markdown",
            "",
            "Markdown 文件 (*.md);;所有文件 (*)"
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(self.text_edit.toPlainText())
                QMessageBox.information(
                    self,
                    "导出成功",
                    f"文件已成功导出到：\n{file_path}"
                )
            except Exception as e:
                QMessageBox.critical(self, "导出失败", str(e))

    # ══════════════════════════════════════════════════════════════════════════
    #  格式操作
    # ══════════════════════════════════════════════════════════════════════════

    def _on_select_font(self):
        """
        设置字体 — 使用 QFontDialog。

        QFontDialog.getFont() 返回 (QFont, bool)：
        - True：用户点击了"确定"
        - False：用户点击了"取消"
        """
        ok, font = QFontDialog.getFont(self.text_edit.currentFont(), self)
        if ok:
            # 将选择的字体应用到当前选中文本（或光标位置之后的输入）
            self.text_edit.setCurrentFont(font)

    def _on_select_color(self):
        """
        设置文字颜色 — 使用 QColorDialog。

        QColorDialog.getColor() 返回 QColor：
        - 有效颜色（isValid() == True）：用户选择了颜色
        - 无效颜色（isValid() == False）：用户取消了
        """
        color = QColorDialog.getColor(
            self.text_edit.textColor(),  # 初始颜色（当前文字颜色）
            self,
            "选择文字颜色"
        )
        if color.isValid():
            self.text_edit.setTextColor(color)

    def _on_insert_content(self):
        """
        插入内容 — 使用 QInputDialog。

        QInputDialog 提供多种输入类型：
        - getText()      — 文本输入
        - getInt()       — 整数输入
        - getDouble()    — 浮点数输入
        - getItem()      — 下拉列表选择
        - getMultiLineText() — 多行文本输入
        """
        # 使用 QInputDialog.getItem 选择要插入的内容类型
        items = ["当前日期时间", "分隔线", "自定义文本"]
        item, ok = QInputDialog.getItem(
            self,
            "插入内容",
            "请选择要插入的内容类型：",
            items,
            0,     # 默认选中第 0 项
            False  # 不可编辑（只能从列表中选择）
        )

        if not ok:
            return

        from datetime import datetime

        if item == "当前日期时间":
            text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif item == "分隔线":
            text = "\n" + "─" * 60 + "\n"
        else:
            # 使用 QInputDialog.getText 获取自定义文本
            text, ok = QInputDialog.getText(
                self, "插入自定义文本", "请输入要插入的文本："
            )
            if not ok:
                return

        # 在光标位置插入文本
        cursor = self.text_edit.textCursor()
        cursor.insertText(text)

    # ══════════════════════════════════════════════════════════════════════════
    #  工具操作
    # ══════════════════════════════════════════════════════════════════════════

    def _on_show_wizard(self):
        """
        显示新建项目向导 — 使用 QWizard。

        QWizard.exec() 返回：
        - Accepted (1)：用户点击了"完成"
        - Rejected (0)：用户点击了"取消"
        """
        wizard = NewProjectWizard(self)

        # 以模态方式运行向导
        if wizard.exec() == QWizard.DialogCode.Accepted:
            # 用户完成了向导，收集各页面数据
            # field() 获取在页面中通过 registerField() 注册的字段值
            name = wizard.field("project_name")
            path = wizard.field("project_path")
            ptype = wizard.field("project_type")
            git = wizard.field("init_git")
            readme = wizard.field("create_readme")

            # 使用 QMessageBox.information 显示结果摘要
            summary = (
                f"项目名称：{name}\n"
                f"保存路径：{path}\n"
                f"项目类型：{ptype}\n"
                f"Git 初始化：{'是' if git else '否'}\n"
                f"创建 README：{'是' if readme else '否'}"
            )
            QMessageBox.information(self, "向导完成", f"项目创建成功！\n\n{summary}")

    def _on_word_count(self):
        """
        字数统计 — 使用 QMessageBox.information。

        演示 QMessageBox 四种标准图标：
        - QMessageBox.Icon.Information  — 信息（i 图标）
        - QMessageBox.Icon.Warning      — 警告（⚠ 图标）
        - QMessageBox.Icon.Critical     — 错误（✕ 图标）
        - QMessageBox.Icon.Question     — 询问（? 图标）

        注意：Mac 上不显示自定义图标，使用系统原生对话框。
        """
        text = self.text_edit.toPlainText()
        char_count = len(text)
        # 统计非空行数
        line_count = text.count("\n") + 1 if text else 0
        # 统计中英文单词/字数
        word_count = len(text.split()) if text else 0

        QMessageBox.information(
            self,
            "字数统计",
            f"字符数（含空格）：{char_count}\n"
            f"行数：{line_count}\n"
            f"词数：{word_count}"
        )

    def _on_show_about(self):
        """
        显示关于对话框 — 演示两种对话框模式。

        1. 模态对话框 exec()：阻塞父窗口，用户必须关闭对话框才能继续操作父窗口
        2. 非模态对话框 show()：不阻塞父窗口，两者可同时操作
        """
        dialog = AboutDialog(self)
        dialog.exec()  # 模态方式打开

        # ── 非模态示例（注释掉的代码） ──
        # dialog = AboutDialog(self)
        # dialog.setModal(False)  # 显式设置非模态
        # dialog.show()           # 非模态方式打开，不阻塞
        # # 注意：非模态对话框需要保持引用，否则会被垃圾回收

    # ══════════════════════════════════════════════════════════════════════════
    #  其他操作
    # ══════════════════════════════════════════════════════════════════════════

    def _on_text_changed(self):
        """文本变化时更新修改标志和窗口标题。"""
        if not self._modified:
            self._modified = True
            self._update_window_title()
            # 定时更新大纲（避免每次按键都更新）
            QTimer.singleShot(500, self._update_outline)

    def _on_cursor_changed(self):
        """
        光标位置变化时更新状态栏行列号。

        QTextCursor 包含 blockNumber()（行号，从 0 开始）和
        columnNumber()（列号，从 0 开始）。
        """
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber() + 1   # QTextCursor 行号从 0 开始
        col = cursor.columnNumber() + 1   # 列号从 0 开始
        self.cursor_label.setText(f"行: {line}  列: {col}")

    def _update_window_title(self):
        """更新窗口标题，显示文件名和修改状态。"""
        if self._current_file:
            filename = os.path.basename(self._current_file)
            title = f"{filename}{' *' if self._modified else ''} - 文本编辑器"
        else:
            title = f"未命名{' *' if self._modified else ''} - 文本编辑器"
        self.setWindowTitle(title)

    def _update_outline(self):
        """
        更新文档大纲。

        演示 QDockWidget 与主窗口的协作：
        解析文本内容，提取以 # 开头的行作为大纲条目。
        """
        self.outline_tree.clear()
        text = self.text_edit.toPlainText()

        root = QTreeWidgetItem(self.outline_tree, ["📄 文档结构"])
        for i, line in enumerate(text.split("\n"), 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                # 提取标题文本
                title = stripped.lstrip("#").strip()
                level = len(stripped) - len(stripped.lstrip("#"))
                item = QTreeWidgetItem([f"{'  ' * (level - 1)}{title}"])
                item.setData(0, Qt.ItemDataRole.UserRole, i)  # 存储行号
                root.addChild(item)

        root.setExpanded(True)

    def _on_outline_clicked(self, item: QTreeWidgetItem, column: int):
        """大纲条目点击时跳转到对应行。"""
        line_num = item.data(0, Qt.ItemDataRole.UserRole)
        if line_num:
            # 创建光标并移动到目标行
            cursor = self.text_edit.textCursor()
            # 移动到文档开头
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            # 向下移动 line_num - 1 行
            for _ in range(line_num - 1):
                cursor.movePosition(QTextCursor.MoveOperation.Down)
            self.text_edit.setTextCursor(cursor)
            self.text_edit.setFocus()

    # ══════════════════════════════════════════════════════════════════════════
    #  关闭事件
    # ══════════════════════════════════════════════════════════════════════════

    def closeEvent(self, event):
        """
        重写关闭事件 — 在关闭前检查未保存的更改。

        这是 QMainWindow 生命周期中的关键重写点。
        调用 event.ignore() 阻止关闭，event.accept() 允许关闭。
        """
        if self._maybe_save():
            event.accept()  # 允许关闭
        else:
            event.ignore()  # 阻止关闭


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  程序入口                                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

def main():
    """
    应用程序入口。

    QApplication 是每个 Qt 应用的基础，管理事件循环和全局设置。
    必须在创建任何 QWidget 之前创建 QApplication 实例。
    """
    # 创建 QApplication 实例
    # sys.argv 允许从命令行传递参数（如 -style fusion）
    app = QApplication(sys.argv)

    # 设置应用程序元信息（影响 QSettings、QMessageBox 标题等）
    app.setApplicationName("简易文本编辑器")
    app.setOrganizationName("PySide6-Course")

    # 可选：强制使用 Fusion 样式（跨平台一致外观）
    # app.setStyle("Fusion")

    # 创建并显示主窗口
    editor = TextEditor()
    editor.show()

    # 进入事件循环
    # exec() 会阻塞直到应用程序退出
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
