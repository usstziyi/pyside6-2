#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 07: 高级控件与 QSS 美化
=============================
本文件演示 PySide6 高级控件的 QSS 样式定制，并构建一个完整的文件浏览器 UI。

涵盖控件:
  - QTabWidget   ::tab, ::tab-bar, ::pane            选项卡
  - QTableWidget ::item, 交替行颜色, 表头样式           表格
  - QTreeWidget  ::item, ::branch, 展开箭头           树形控件
  - QListWidget  ::item:selected, scrollbar           列表
  - QMenu        ::item, ::separator, ::indicator     菜单
  - QToolBar     工具栏样式
  - QStatusBar   状态栏样式
  - QGroupBox    ::title                              分组框
  - QToolTip     工具提示样式

综合项目: 文件浏览器 (类似系统文件管理器)
  - QSplitter 分左右面板
  - 左侧 QTreeWidget 目录树
  - 右侧 QTableWidget 文件列表
  - 上方 QToolBar (前进/后退/刷新/搜索 按钮)
  - 下方 QStatusBar (显示选中文件信息)
  - 完整 QSS 美化

运行: python3 unit07_advanced_widgets_qss/main.py
依赖: PySide6
"""

import sys
import os
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QTableWidget, QTableWidgetItem,
    QTreeWidget, QTreeWidgetItem, QListWidget, QListWidgetItem,
    QMenu, QToolBar, QStatusBar, QGroupBox, QSplitter, QHeaderView,
    QLineEdit, QFrame, QScrollArea, QComboBox, QTextEdit
)
from PySide6.QtCore import Qt, QSize, QDir, QFileInfo, QTimer
from PySide6.QtGui import QIcon, QFont, QAction, QColor, QPalette


# =============================================================================
# 知识点 1: QTabWidget 选项卡样式
# =============================================================================

class TabWidgetDemo(QGroupBox):
    """
    QTabWidget QSS 样式定制。

    子控件:
      ::tab       — 单个选项卡标签
      ::tab-bar   — 整个选项卡栏 (对齐方式)
      ::pane      — 内容面板区域
      ::scroller  — 选项卡溢出时的滚动按钮
      ::tear      — 可拖拽的撕裂指示器

    QSS 示例:
      QTabWidget::pane { border: 1px solid #CCC; }
      QTabBar::tab { padding: 8px 16px; }
      QTabBar::tab:selected { background: white; border-bottom: 2px solid blue; }
    """

    TAB_QSS = """
        /* ── QTabWidget ::pane 内容面板 ── */
        #styledTabWidget::pane {
            border: 2px solid #E0E0E0;
            border-radius: 0 8px 8px 8px;  /* 右下角圆角 */
            background: white;
            padding: 12px;
            /* 防止 pane 顶部与 tab 重叠 */
            top: -1px;
        }
        /* ── QTabBar::tab 选项卡标签 ── */
        #styledTabWidget QTabBar::tab {
            background: #F0F0F0;
            color: #666;
            padding: 10px 22px;
            margin-right: 2px;
            border: 1px solid #E0E0E0;
            border-bottom: none;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            font-size: 13px;
            min-width: 80px;
        }
        /* :selected — 当前选中的 tab */
        #styledTabWidget QTabBar::tab:selected {
            background: white;
            color: #007BFF;
            font-weight: bold;
            border-bottom: 2px solid #007BFF;
        }
        /* :hover — 未选中的 tab 悬停 */
        #styledTabWidget QTabBar::tab:hover:!selected {
            background: #E8E8E8;
            color: #333;
        }
        /* ::tab-bar 对齐方式 */
        #styledTabWidget::tab-bar {
            alignment: left;
            left: 5px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("📑 QTabWidget ::tab + ::tab-bar + ::pane", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.TAB_QSS)
        layout = QVBoxLayout(self)

        tabs = QTabWidget()
        tabs.setObjectName("styledTabWidget")

        # 创建几个示例 Tab
        for i in range(4):
            page = QWidget()
            page_layout = QVBoxLayout(page)
            lbl = QLabel(f"这是 Tab {i+1} 的内容区域")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("font-size: 16px; color: #999; padding: 40px;")
            page_layout.addWidget(lbl)
            tabs.addTab(page, f"标签 {i+1}")

        tabs.setCurrentIndex(1)  # 默认选中第二个 tab
        layout.addWidget(tabs)


# =============================================================================
# 知识点 2: QTableWidget 表格样式
# =============================================================================

class TableWidgetDemo(QGroupBox):
    """
    QTableWidget QSS 样式定制。

    子控件:
      ::item           — 单元格
      ::item:selected  — 选中的单元格
      ::item:hover     — 悬停的单元格
      QHeaderView::section — 表头单元格

    常用技巧:
      - alternate-background-color  交替行颜色
      - selection-background-color  选中背景色
      - gridline-color              网格线颜色
    """

    TABLE_QSS = """
        /* ── QTableWidget 整体 ── */
        #styledTable {
            border: 1px solid #E0E0E0;
            border-radius: 8px;
            gridline-color: #F0F0F0;            /* 网格线颜色 */
            background-color: white;
            /* 交替行颜色 — 自动为奇数行使用不同背景 */
            alternate-background-color: #F8FAFC;
            selection-background-color: #D2E3FC;  /* 选中行背景 */
            selection-color: #1A73E8;              /* 选中行文字颜色 */
            font-size: 13px;
        }
        /* ── ::item 单元格 ── */
        #styledTable::item {
            padding: 8px 12px;
            border-bottom: 1px solid #F0F0F0;
        }
        /* ── ::item:hover ── */
        #styledTable::item:hover {
            background-color: #E8F0FE;
        }
        /* ── ::item:selected ── */
        #styledTable::item:selected {
            background-color: #D2E3FC;
            color: #1A73E8;
        }
        /* ── QHeaderView::section 表头单元格 ── */
        #styledTable QHeaderView::section {
            background-color: #F0F0F0;
            color: #333;
            font-weight: bold;
            font-size: 13px;
            padding: 10px 12px;
            border: none;
            border-bottom: 2px solid #E0E0E0;
            border-right: 1px solid #E0E0E0;
        }
        /* 表头 section 悬停 */
        #styledTable QHeaderView::section:hover {
            background-color: #E0E0E0;
        }
    """

    def __init__(self, parent=None):
        super().__init__("📊 QTableWidget ::item + 交替行颜色 + 表头样式", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.TABLE_QSS)
        layout = QVBoxLayout(self)

        table = QTableWidget(8, 4)
        table.setObjectName("styledTable")
        table.setAlternatingRowColors(True)  # 启用交替行颜色

        # 设置表头
        headers = ["姓名", "部门", "职位", "入职日期"]
        table.setHorizontalHeaderLabels(headers)

        # 填充示例数据
        data = [
            ["张三", "技术部", "高级工程师", "2020-03-15"],
            ["李四", "产品部", "产品经理", "2019-07-01"],
            ["王五", "设计部", "UI 设计师", "2021-01-10"],
            ["赵六", "技术部", "初级工程师", "2022-06-20"],
            ["孙七", "市场部", "市场总监", "2018-11-05"],
            ["周八", "财务部", "会计", "2020-09-12"],
            ["吴九", "人事部", "HR 专员", "2021-04-28"],
            ["郑十", "技术部", "架构师", "2017-02-14"],
        ]
        for row, row_data in enumerate(data):
            for col, value in enumerate(row_data):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter)
                table.setItem(row, col, item)

        # 自适应列宽
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout.addWidget(table)


# =============================================================================
# 知识点 3: QTreeWidget 树形控件样式
# =============================================================================

class TreeWidgetDemo(QGroupBox):
    """
    QTreeWidget QSS 样式定制。

    子控件:
      ::item             — 树节点
      ::item:selected    — 选中的节点
      ::item:hover       — 悬停的节点
      ::branch           — 展开/折叠箭头区域
      ::branch:open      — 展开状态箭头
      ::branch:closed    — 折叠状态箭头
      ::branch:has-siblings  — 有同级节点
      ::branch:!has-children — 叶子节点 (无子节点)
    """

    TREE_QSS = """
        /* ── QTreeWidget 整体 ── */
        #styledTree {
            border: 1px solid #E0E0E0;
            border-radius: 8px;
            background: white;
            font-size: 13px;
            outline: none;
            padding: 4px;
        }
        /* ── ::item 树节点 ── */
        #styledTree::item {
            padding: 6px 8px;
            border-radius: 4px;
            margin: 1px 0;
        }
        #styledTree::item:hover {
            background-color: #E8F0FE;
        }
        #styledTree::item:selected {
            background-color: #007BFF;
            color: white;
        }
        /* ── ::branch 展开箭头 ── */
        #styledTree::branch {
            /* 默认使用系统箭头，可通过 border/background 自定义 */
            background: transparent;
        }
        /* :has-children:!has-siblings — 唯一的子节点 */
        #styledTree::branch:has-children:!has-siblings:closed,
        #styledTree::branch:closed:has-children:has-siblings {
            border-image: none;
        }
        #styledTree::branch:open:has-children:!has-siblings,
        #styledTree::branch:open:has-children:has-siblings {
            border-image: none;
        }
    """

    def __init__(self, parent=None):
        super().__init__("🌳 QTreeWidget ::item + ::branch", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.TREE_QSS)
        layout = QVBoxLayout(self)

        tree = QTreeWidget()
        tree.setObjectName("styledTree")
        tree.setHeaderLabels(["名称", "大小", "类型"])

        # 构建示例目录树
        def add_items(parent, structure):
            for name, children in structure:
                item = QTreeWidgetItem(parent)
                item.setText(0, name)
                if isinstance(children, list):
                    add_items(item, children)
                else:
                    # 叶子节点
                    item.setText(1, children)
                    item.setText(2, "文件" if "." in name else "文件夹")

        structure = [
            ("📁 我的项目", [
                ("📁 src", [
                    ("main.py", "12.3 KB"),
                    ("utils.py", "5.1 KB"),
                    ("config.py", "2.8 KB"),
                ]),
                ("📁 tests", [
                    ("test_main.py", "3.2 KB"),
                    ("test_utils.py", "1.5 KB"),
                ]),
                ("📁 assets", [
                    ("📁 images", [
                        ("logo.png", "256 KB"),
                        ("banner.jpg", "1.2 MB"),
                    ]),
                    ("styles.qss", "8.7 KB"),
                ]),
                ("README.md", "1.4 KB"),
                ("requirements.txt", "0.3 KB"),
            ]),
        ]
        add_items(tree, structure)
        tree.expandAll()
        tree.resizeColumnToContents(0)

        layout.addWidget(tree)


# =============================================================================
# 知识点 4: QListWidget 列表样式
# =============================================================================

class ListWidgetDemo(QGroupBox):
    """
    QListWidget QSS 样式定制。

    子控件:
      ::item             — 列表项
      ::item:selected    — 选中项
      ::item:hover       — 悬停项
      scrollbar          — 通过 QScrollBar 定制滚动条
    """

    LIST_QSS = """
        /* ── QListWidget 整体 ── */
        #styledList {
            border: 1px solid #E0E0E0;
            border-radius: 8px;
            background: white;
            font-size: 13px;
            outline: none;
            padding: 6px;
        }
        /* ── ::item 列表项 ── */
        #styledList::item {
            padding: 10px 14px;
            border-radius: 6px;
            margin: 2px 0;
            color: #333;
        }
        #styledList::item:hover {
            background-color: #E8F0FE;
        }
        #styledList::item:selected {
            background-color: #007BFF;
            color: white;
            font-weight: bold;
        }
    """

    def __init__(self, parent=None):
        super().__init__("📋 QListWidget ::item:selected + scrollbar", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.LIST_QSS)
        layout = QVBoxLayout(self)

        lst = QListWidget()
        lst.setObjectName("styledList")

        items = [
            "🐍 Python 编程语言",
            "⚛️ React 前端框架",
            "🦀 Rust 系统编程",
            "☕ Java 企业开发",
            "🐹 Go 云原生",
            "🎯 TypeScript 类型安全",
            "💎 Ruby on Rails",
            "🐘 PHP Web 开发",
        ]
        for text in items:
            item = QListWidgetItem(text)
            lst.addItem(item)

        layout.addWidget(lst)


# =============================================================================
# 知识点 5: QMenu 菜单样式
# =============================================================================

class MenuDemo(QGroupBox):
    """
    QMenu QSS 样式定制。

    子控件:
      ::item                — 菜单项
      ::item:selected       — 悬停/高亮的菜单项
      ::item:disabled       — 禁用的菜单项
      ::separator           — 分隔线
      ::indicator           — 复选框/单选标记区域
      ::icon                — 图标区域
      ::tear                — 可拖拽指示器
    """

    MENU_QSS = """
        /* ── QMenu 整体 ── */
        #styledMenuBtn {
            background-color: #007BFF;
            color: white;
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-size: 14px;
        }
        #styledMenuBtn:hover { background-color: #0056B3; }
        QMenu {
            background-color: white;
            border: 1px solid #E0E0E0;
            border-radius: 8px;
            padding: 6px;
            /* 菜单阴影→QSS 不支持，可通过 widget 的 setGraphicsEffect 实现 */
        }
        QMenu::item {
            padding: 8px 32px 8px 16px;
            border-radius: 4px;
            margin: 2px 4px;
            font-size: 13px;
            color: #333;
        }
        QMenu::item:selected {
            background-color: #E8F0FE;
            color: #007BFF;
        }
        QMenu::item:disabled {
            color: #CCC;
        }
        QMenu::separator {
            height: 1px;
            background: #F0F0F0;
            margin: 4px 8px;
        }
        QMenu::indicator {
            width: 16px;
            height: 16px;
            margin-left: 4px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("📌 QMenu ::item + ::separator + ::indicator", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.MENU_QSS)
        layout = QVBoxLayout(self)

        btn = QPushButton("点击展开菜单 ▼")
        btn.setObjectName("styledMenuBtn")

        menu = QMenu(self)
        menu.addAction("📂 新建文件")
        menu.addAction("📁 新建文件夹")
        menu.addSeparator()       # 分隔线 → QMenu::separator
        menu.addAction("📋 复制")
        menu.addAction("📌 粘贴")
        menu.addAction("✂️ 剪切")
        menu.addSeparator()
        menu.addAction("❌ 删除")

        btn.setMenu(menu)
        layout.addWidget(btn)
        layout.addWidget(QLabel("点击按钮查看菜单样式效果"))
        layout.addStretch()


# =============================================================================
# 知识点 6-9: QToolBar / QStatusBar / QGroupBox / QToolTip
# =============================================================================

class MiscWidgetsDemo(QGroupBox):
    """
    演示 QToolBar、QStatusBar、QGroupBox::title、QToolTip 的 QSS 样式。

    QToolBar 子控件:
      ::handle       — 拖动句柄
      ::separator    — 分隔线

    QGroupBox 子控件:
      ::title        — 标题文字
      ::indicator    — 可勾选时的勾选框
    """

    MISC_QSS = """
        /* ── QToolBar ── */
        QToolBar {
            background: #F8F9FA;
            border-bottom: 1px solid #E0E0E0;
            padding: 4px;
            spacing: 6px;
        }
        QToolBar::handle {
            background: #CCC;
            width: 4px;
            margin: 2px;
            border-radius: 2px;
        }
        QToolBar::separator {
            background: #E0E0E0;
            width: 1px;
            margin: 6px 4px;
        }
        QToolBar QToolButton {
            border: 1px solid transparent;
            border-radius: 4px;
            padding: 6px 12px;
            font-size: 13px;
            color: #333;
        }
        QToolBar QToolButton:hover {
            background: #E0E0E0;
            border-color: #CCC;
        }
        QToolBar QToolButton:pressed {
            background: #D0D0D0;
        }

        /* ── QGroupBox ::title ── */
        .styledGroupBox {
            border: 1px solid #DDD;
            border-radius: 8px;
            margin-top: 16px;
            padding: 16px 12px 12px 12px;
            font-weight: bold;
            color: #333;
        }
        .styledGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 16px;
            padding: 0 8px;
            color: #007BFF;
            font-size: 14px;
        }

        /* ── QStatusBar ── */
        QStatusBar {
            background: #F8F9FA;
            border-top: 1px solid #E0E0E0;
            color: #666;
            font-size: 12px;
            padding: 4px 8px;
        }
        QStatusBar::item {
            border: none;
        }

        /* ── QToolTip ── */
        QToolTip {
            background-color: #333;
            color: white;
            border: 1px solid #555;
            border-radius: 4px;
            padding: 6px 10px;
            font-size: 12px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("🧩 QToolBar / QStatusBar / QGroupBox / QToolTip", parent)
        self.setProperty("class", "styledGroupBox")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # QToolBar 演示
        lbl_tb = QLabel("▸ QToolBar (下方模拟工具栏)")
        lbl_tb.setStyleSheet("font-weight: bold; font-size: 13px;")
        layout.addWidget(lbl_tb)

        toolbar = QToolBar()
        toolbar.addAction("📂 新建")
        toolbar.addAction("💾 保存")
        toolbar.addSeparator()
        toolbar.addAction("↩️ 撤销")
        toolbar.addAction("↪️ 重做")
        layout.addWidget(toolbar)

        # QGroupBox ::title 演示
        lbl_gb = QLabel("▸ QGroupBox ::title (本面板标题即示例)")
        lbl_gb.setToolTip("这是 QToolTip 样式演示 — 鼠标悬停查看效果")
        lbl_gb.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_gb)

        # QToolTip 演示
        lbl_tip = QLabel("将鼠标悬停在此标签上查看 QToolTip 样式 ↑")
        lbl_tip.setToolTip(
            "🎨 QToolTip 已通过 QSS 美化!\n"
            "background: #333, color: white, border-radius: 4px"
        )
        lbl_tip.setStyleSheet("color: #007BFF; cursor: pointer;")
        layout.addWidget(lbl_tip)

        # QStatusBar 演示
        lbl_sb = QLabel("▸ QStatusBar (最下方状态栏在文件浏览器中展示)")
        lbl_sb.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_sb)

        layout.addStretch()


# =============================================================================
# 综合项目: 文件浏览器 (File Browser)
# =============================================================================

class FileBrowser(QMainWindow):
    """
    综合 QSS 美化的文件浏览器，类似系统文件管理器。

    布局:
      ┌─────────────────────────────────────┐
      │  QToolBar (前进/后退/刷新/搜索)       │
      ├────────────┬────────────────────────┤
      │ QTreeWidget │   QTableWidget         │
      │ (目录树)     │   (文件列表)            │
      │             │                        │
      ├────────────┴────────────────────────┤
      │  QStatusBar (选中文件信息)            │
      └─────────────────────────────────────┘

    使用 QSplitter 实现左右面板可拖拽调整大小。
    """

    BROWSER_QSS = """
        /* ===== 全局 ===== */
        QMainWindow {
            background-color: #F5F6FA;
        }

        /* ===== QToolBar ===== */
        #browserToolBar {
            background: #FFFFFF;
            border-bottom: 1px solid #E0E0E0;
            padding: 6px 10px;
            spacing: 8px;
        }
        #browserToolBar QToolButton {
            border: 1px solid transparent;
            border-radius: 6px;
            padding: 8px 14px;
            font-size: 13px;
            color: #333;
            background: transparent;
        }
        #browserToolBar QToolButton:hover {
            background-color: #F0F0F0;
            border-color: #DDD;
        }
        #browserToolBar QToolButton:pressed {
            background-color: #E0E0E0;
        }
        /* 搜索框 */
        #searchBox {
            border: 2px solid #E0E0E0;
            border-radius: 20px;
            padding: 8px 16px;
            font-size: 13px;
            background: #F8F9FA;
            min-width: 200px;
            margin-left: 16px;
        }
        #searchBox:focus {
            border-color: #007BFF;
            background: white;
        }

        /* ===== QSplitter 分割器 ===== */
        #browserSplitter::handle {
            background: #E0E0E0;
            width: 1px;
        }

        /* ===== QTreeWidget 目录树 ===== */
        #dirTree {
            border: none;
            background: white;
            font-size: 13px;
            outline: none;
            padding: 4px;
        }
        #dirTree::item {
            padding: 6px 10px;
            border-radius: 4px;
            margin: 1px 0;
            color: #333;
        }
        #dirTree::item:hover {
            background-color: #E8F0FE;
        }
        #dirTree::item:selected {
            background-color: #007BFF;
            color: white;
        }
        #dirTree::branch {
            background: transparent;
        }
        /* 目录树滚动条 — 细窄风格 */
        #dirTree QScrollBar:vertical {
            border: none;
            background: transparent;
            width: 8px;
            margin: 4px 2px;
        }
        #dirTree QScrollBar::handle:vertical {
            background: #CCC;
            border-radius: 4px;
            min-height: 20px;
        }
        #dirTree QScrollBar::handle:vertical:hover {
            background: #AAA;
        }
        #dirTree QScrollBar::add-line:vertical,
        #dirTree QScrollBar::sub-line:vertical {
            height: 0px;
        }
        #dirTree QScrollBar::add-page:vertical,
        #dirTree QScrollBar::sub-page:vertical {
            background: none;
        }

        /* ===== QTableWidget 文件列表 ===== */
        #fileTable {
            border: none;
            background: white;
            gridline-color: #F0F0F0;
            alternate-background-color: #F8FAFC;
            selection-background-color: #D2E3FC;
            selection-color: #1A73E8;
            font-size: 13px;
        }
        #fileTable::item {
            padding: 6px 12px;
            border-bottom: 1px solid #F0F0F0;
        }
        #fileTable::item:hover {
            background-color: #E8F0FE;
        }
        #fileTable::item:selected {
            background-color: #D2E3FC;
            color: #1A73E8;
        }
        #fileTable QHeaderView::section {
            background-color: #F8F9FA;
            color: #555;
            font-weight: bold;
            font-size: 12px;
            padding: 10px 12px;
            border: none;
            border-bottom: 2px solid #E0E0E0;
            border-right: 1px solid #F0F0F0;
        }
        #fileTable QHeaderView::section:hover {
            background-color: #F0F0F0;
        }
        /* 文件列表滚动条 */
        #fileTable QScrollBar:vertical {
            border: none;
            background: transparent;
            width: 8px;
            margin: 4px 2px;
        }
        #fileTable QScrollBar::handle:vertical {
            background: #CCC;
            border-radius: 4px;
            min-height: 20px;
        }
        #fileTable QScrollBar::handle:vertical:hover {
            background: #AAA;
        }
        #fileTable QScrollBar::add-line:vertical,
        #fileTable QScrollBar::sub-line:vertical {
            height: 0px;
        }
        #fileTable QScrollBar::add-page:vertical,
        #fileTable QScrollBar::sub-page:vertical {
            background: none;
        }

        /* ===== QStatusBar ===== */
        #browserStatusBar {
            background: #FFFFFF;
            border-top: 1px solid #E0E0E0;
            color: #888;
            font-size: 12px;
            padding: 6px 12px;
        }
        #browserStatusBar::item {
            border: none;
        }
        #statusCount {
            color: #007BFF;
            font-weight: bold;
        }

        /* ===== QMenu (右键菜单) ===== */
        QMenu {
            background: white;
            border: 1px solid #E0E0E0;
            border-radius: 8px;
            padding: 6px;
        }
        QMenu::item {
            padding: 8px 32px 8px 16px;
            border-radius: 4px;
            margin: 2px 4px;
            font-size: 13px;
        }
        QMenu::item:selected {
            background: #E8F0FE;
            color: #007BFF;
        }
        QMenu::separator {
            height: 1px;
            background: #F0F0F0;
            margin: 4px 8px;
        }

        /* ===== QToolTip ===== */
        QToolTip {
            background: #333;
            color: white;
            border: 1px solid #555;
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 12px;
        }
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 07: 文件浏览器 — 高级控件 QSS 美化")
        self.resize(900, 650)

        # 导航历史
        self._history = []
        self._history_index = -1
        self._current_path = str(Path.home())

        self.init_ui()
        self.navigate_to(self._current_path)

    def init_ui(self):
        self.setStyleSheet(self.BROWSER_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ────── 工具栏 ──────
        self._build_toolbar()
        main_layout.addWidget(self.toolbar)

        # ────── 主体: QSplitter 分左右面板 ──────
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setObjectName("browserSplitter")

        # 左侧: 目录树
        self.dir_tree = QTreeWidget()
        self.dir_tree.setObjectName("dirTree")
        self.dir_tree.setHeaderHidden(True)
        self.dir_tree.setMinimumWidth(200)
        self.dir_tree.itemClicked.connect(self._on_dir_clicked)
        self.splitter.addWidget(self.dir_tree)

        # 右侧: 文件列表
        self.file_table = QTableWidget()
        self.file_table.setObjectName("fileTable")
        self.file_table.setAlternatingRowColors(True)
        self.file_table.setColumnCount(3)
        self.file_table.setHorizontalHeaderLabels(["名称", "修改时间", "大小"])
        self.file_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.file_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.file_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.file_table.setColumnWidth(1, 180)
        self.file_table.setColumnWidth(2, 90)
        self.file_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.file_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.file_table.verticalHeader().setVisible(False)
        self.file_table.itemSelectionChanged.connect(self._on_file_selected)
        self.file_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_table.customContextMenuRequested.connect(self._show_context_menu)

        self.splitter.addWidget(self.file_table)
        self.splitter.setSizes([250, 650])

        main_layout.addWidget(self.splitter, 1)

        # ────── 状态栏 ──────
        self._build_statusbar()
        main_layout.addWidget(self.status_bar)

    def _build_toolbar(self):
        """构建顶部工具栏。"""
        self.toolbar = QToolBar()
        self.toolbar.setObjectName("browserToolBar")
        self.toolbar.setMovable(False)

        # 后退
        self.action_back = self.toolbar.addAction("◀ 后退")
        self.action_back.triggered.connect(self._go_back)
        self.action_back.setEnabled(False)

        # 前进
        self.action_forward = self.toolbar.addAction("▶ 前进")
        self.action_forward.triggered.connect(self._go_forward)
        self.action_forward.setEnabled(False)

        # 刷新
        action_refresh = self.toolbar.addAction("🔄 刷新")
        action_refresh.triggered.connect(lambda: self.navigate_to(self._current_path))

        # 上级目录
        action_up = self.toolbar.addAction("⬆ 上级")
        action_up.triggered.connect(self._go_up)

        # 分隔 + 搜索框
        spacer = QWidget()
        spacer.setFixedWidth(20)
        self.toolbar.addWidget(spacer)

        self.search_box = QLineEdit()
        self.search_box.setObjectName("searchBox")
        self.search_box.setPlaceholderText("🔍 搜索文件...")
        self.search_box.textChanged.connect(self._filter_files)
        self.toolbar.addWidget(self.search_box)

    def _build_statusbar(self):
        """构建底部状态栏。"""
        self.status_bar = QStatusBar()
        self.status_bar.setObjectName("browserStatusBar")

        self.status_path = QLabel()
        self.status_bar.addWidget(self.status_path)

        self.status_count = QLabel()
        self.status_count.setObjectName("statusCount")
        self.status_bar.addPermanentWidget(self.status_count)

    # ── 导航逻辑 ──

    def navigate_to(self, path):
        """导航到指定目录，更新文件列表和目录树。"""
        p = Path(path)
        if not p.exists() or not p.is_dir():
            return

        self._current_path = str(p)
        self._update_title()
        self._build_dir_tree(p)
        self._load_files(p)
        self.status_path.setText(f"📍 {self._current_path}")

    def _update_title(self):
        self.status_path.setText(f"📍 {self._current_path}")

    def _build_dir_tree(self, current_path_obj):
        """构建目录树（简化版，只展示常用目录）。"""
        self.dir_tree.clear()

        # 根节点: 用户主目录
        home_item = QTreeWidgetItem([f"🏠 {Path.home().name}"])
        home_item.setData(0, Qt.ItemDataRole.UserRole, str(Path.home()))
        self.dir_tree.addTopLevelItem(home_item)

        # 桌面
        desktop = Path.home() / "Desktop"
        if desktop.exists():
            item = QTreeWidgetItem(home_item, ["🖥️ 桌面"])
            item.setData(0, Qt.ItemDataRole.UserRole, str(desktop))
            self._add_subdirs(item, desktop, depth=1)

        # 文档
        documents = Path.home() / "Documents"
        if documents.exists():
            item = QTreeWidgetItem(home_item, ["📄 文档"])
            item.setData(0, Qt.ItemDataRole.UserRole, str(documents))
            self._add_subdirs(item, documents, depth=1)

        # 下载
        downloads = Path.home() / "Downloads"
        if downloads.exists():
            item = QTreeWidgetItem(home_item, ["📥 下载"])
            item.setData(0, Qt.ItemDataRole.UserRole, str(downloads))
            self._add_subdirs(item, downloads, depth=1)

        home_item.setExpanded(True)

        # 高亮当前路径对应的树节点
        self._highlight_tree_node(current_path_obj)

    def _add_subdirs(self, parent_item, directory, depth=1):
        """递归添加子目录到树节点。"""
        if depth <= 0:
            return
        try:
            for entry in sorted(directory.iterdir()):
                if entry.is_dir() and not entry.name.startswith('.'):
                    child = QTreeWidgetItem(parent_item, [f"📁 {entry.name}"])
                    child.setData(0, Qt.ItemDataRole.UserRole, str(entry))
                    self._add_subdirs(child, entry, depth - 1)
        except PermissionError:
            pass

    def _highlight_tree_node(self, target_path):
        """在目录树中高亮显示当前路径。"""
        target = str(target_path)

        def walk(items):
            for i in range(items.count()):
                item = items.item(i)
                data = item.data(0, Qt.ItemDataRole.UserRole)
                if data and str(data) == target:
                    self.dir_tree.setCurrentItem(item)
                    return True
                if walk([item.child(j) for j in range(item.childCount())]):
                    return True
            return False

        # 用迭代器方式重新实现
        all_items = []
        for ti in range(self.dir_tree.topLevelItemCount()):
            all_items.append(self.dir_tree.topLevelItem(ti))

        while all_items:
            item = all_items.pop(0)
            data = item.data(0, Qt.ItemDataRole.UserRole)
            if data and str(data) == target:
                self.dir_tree.setCurrentItem(item)
                item.setExpanded(True)
                return
            for ci in range(item.childCount()):
                all_items.append(item.child(ci))

    def _load_files(self, directory):
        """加载目录内容到文件列表表格。"""
        self.file_table.setRowCount(0)
        self._current_files = []  # 存储当前文件路径列表，用于过滤

        try:
            entries = sorted(
                directory.iterdir(),
                key=lambda e: (not e.is_dir(), e.name.lower())
            )
        except PermissionError:
            self.status_count.setText("⚠️ 无访问权限")
            return

        file_count = 0
        dir_count = 0
        for entry in entries:
            row = self.file_table.rowCount()
            self.file_table.insertRow(row)

            # 名称
            icon = "📁 " if entry.is_dir() else "📄 "
            name_item = QTableWidgetItem(f"{icon}{entry.name}")
            name_item.setData(Qt.ItemDataRole.UserRole, str(entry))
            name_item.setData(Qt.ItemDataRole.ToolTipRole, str(entry))
            self.file_table.setItem(row, 0, name_item)

            # 修改时间
            try:
                mtime = datetime.fromtimestamp(entry.stat().st_mtime)
                time_str = mtime.strftime("%Y-%m-%d %H:%M")
            except OSError:
                time_str = "--"
            time_item = QTableWidgetItem(time_str)
            time_item.setTextAlignment(Qt.AlignCenter)
            self.file_table.setItem(row, 1, time_item)

            # 大小
            if entry.is_dir():
                size_str = "--"
            else:
                try:
                    size = entry.stat().st_size
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024 * 1024:
                        size_str = f"{size / 1024:.1f} KB"
                    else:
                        size_str = f"{size / (1024 * 1024):.1f} MB"
                except OSError:
                    size_str = "--"
            size_item = QTableWidgetItem(size_str)
            size_item.setTextAlignment(Qt.AlignCenter)
            self.file_table.setItem(row, 2, size_item)

            self._current_files.append(str(entry))
            if entry.is_dir():
                dir_count += 1
            else:
                file_count += 1

        self.status_count.setText(f"📁 {dir_count} 个文件夹 | 📄 {file_count} 个文件")

    def _filter_files(self, text):
        """根据搜索文本过滤文件列表。"""
        for row in range(self.file_table.rowCount()):
            item = self.file_table.item(row, 0)
            if item:
                name = item.text().lower()
                match = text.lower() in name
                self.file_table.setRowHidden(row, not match)

    # ── 事件处理 ──

    def _on_dir_clicked(self, item):
        """目录树点击: 导航到对应目录。"""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path:
            self.navigate_to(path)

    def _on_file_selected(self):
        """文件列表选中变化: 更新状态栏。"""
        selected = self.file_table.selectedItems()
        if selected:
            item = self.file_table.item(selected[0].row(), 0)
            if item:
                path = item.data(Qt.ItemDataRole.UserRole)
                self.status_path.setText(f"📍 {path}")

    def _show_context_menu(self, pos):
        """右键菜单。"""
        menu = QMenu(self)
        menu.addAction("📂 打开")
        menu.addAction("📋 复制路径")
        menu.addSeparator()
        menu.addAction("ℹ️ 属性")
        menu.exec(self.file_table.viewport().mapToGlobal(pos))

    def _go_back(self):
        pass  # 简化实现，实际需要维护历史

    def _go_forward(self):
        pass

    def _go_up(self):
        parent = Path(self._current_path).parent
        self.navigate_to(str(parent))


# =============================================================================
# 主窗口
# =============================================================================

class MainWindow(QMainWindow):
    """
    Unit 07 主窗口: 高级控件与 QSS 美化。

    使用 QTabWidget 组织:
      Tab 0: QTabWidget 样式
      Tab 1: QTableWidget 样式
      Tab 2: QTreeWidget 样式
      Tab 3: QListWidget 样式
      Tab 4: QMenu 样式
      Tab 5: QToolBar / QStatusBar / QGroupBox / QToolTip
      Tab 6: 综合项目 — 文件浏览器
    """

    MAIN_QSS = """
        QMainWindow { background-color: #F5F6FA; }
        QTabWidget::pane {
            border: 1px solid #DDD;
            background: white;
            border-radius: 8px;
            padding: 10px;
        }
        QTabBar::tab {
            background: #E8E8E8;
            color: #666;
            padding: 8px 14px;
            margin-right: 2px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            font-size: 12px;
        }
        QTabBar::tab:selected {
            background: white;
            color: #007BFF;
            font-weight: bold;
            border-bottom: 2px solid #007BFF;
        }
        QTabBar::tab:hover:!selected {
            background: #DDD;
            color: #333;
        }
        QScrollArea { border: none; background: transparent; }
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 07: 高级控件与 QSS 美化")
        self.resize(950, 800)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.MAIN_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        tabs = QTabWidget()

        # Tab 0: QTabWidget 样式
        tabs.addTab(self._wrap_scroll(TabWidgetDemo()), "📑 QTabWidget")

        # Tab 1: QTableWidget 样式
        tabs.addTab(self._wrap_scroll(TableWidgetDemo()), "📊 QTableWidget")

        # Tab 2: QTreeWidget 样式
        tabs.addTab(self._wrap_scroll(TreeWidgetDemo()), "🌳 QTreeWidget")

        # Tab 3: QListWidget 样式
        tabs.addTab(self._wrap_scroll(ListWidgetDemo()), "📋 QListWidget")

        # Tab 4: QMenu 样式
        tabs.addTab(self._wrap_scroll(MenuDemo()), "📌 QMenu")

        # Tab 5: 其他控件
        misc_demo = MiscWidgetsDemo()
        misc_widget = self._wrap_scroll(misc_demo)
        misc_widget.setStyleSheet(misc_demo.MISC_QSS)
        tabs.addTab(misc_widget, "🧩 其他")

        # Tab 6: 文件浏览器
        tabs.addTab(FileBrowser(), "🗂️ 文件浏览器")

        main_layout.addWidget(tabs)

        status = QLabel(
            "💡 提示: 「文件浏览器」Tab 是一个完整的 QSS 美化文件管理器。"
            "其他 Tab 分别演示单个控件的样式定制技巧。"
        )
        status.setStyleSheet(
            "color: #856404; font-size: 12px; padding: 8px; "
            "background: #FFF3CD; border-radius: 4px; margin-top: 5px;"
        )
        status.setWordWrap(True)
        main_layout.addWidget(status)

    @staticmethod
    def _wrap_scroll(widget):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(widget)
        return scroll


# =============================================================================
# 入口
# =============================================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
