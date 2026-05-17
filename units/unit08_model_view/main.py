#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 08: Model/View 框架
=========================
本文件演示 PySide6 的 MVC(Model/View/Controller) 架构核心：

  核心概念:
    Model  (数据模型) → 存储数据，通知 View 更新
    View   (视图)     → 显示数据，响应用户交互
    Delegate(委托)    → 自定义编辑和渲染

  Model 类型:
    - QStringListModel      列表字符串模型
    - QStandardItemModel    通用树/表模型
    - QFileSystemModel       文件系统模型
    - 自定义 QAbstractTableModel

  View 类型:
    - QListView     列表视图
    - QTableView    表格视图 (类似 Excel)
    - QTreeView     树形视图
    - QColumnView   列视图

  角色 (Qt.ItemDataRole):
    - DisplayRole        显示文本
    - DecorationRole     装饰图标
    - ToolTipRole        工具提示
    - EditRole           编辑数据
    - TextAlignmentRole  文本对齐
    - BackgroundRole     背景色
    - ForegroundRole     前景色
    - UserRole           自定义数据
    - FontRole           字体

  高级特性:
    - QSortFilterProxyModel  排序/过滤代理
    - QDataWidgetMapper       数据→控件映射

  综合项目: 学生成绩管理系统
    - 自定义 TableModel 存储学生数据
    - QTableView 表格展示
    - 添加/删除/编辑行
    - QSortFilterProxyModel 按成绩过滤
    - QDataWidgetMapper 详情面板

运行: python3 unit08_model_view/main.py
依赖: PySide6
"""

import sys
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QListView, QTableView, QTreeView,
    QGroupBox, QTabWidget, QSplitter, QHeaderView, QScrollArea,
    QFrame, QFormLayout, QSpinBox, QDoubleSpinBox, QComboBox,
    QMessageBox, QInputDialog, QDialog, QDialogButtonBox, QStatusBar,
    QAbstractItemView
)
from PySide6.QtCore import (
    Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel,
    QStringListModel, QStandardItemModel, QFileSystemModel, QDir
)
from PySide6.QtGui import QColor, QFont, QIcon


# =============================================================================
# 知识点 1: QListView + QStringListModel
# =============================================================================

class ListModelDemo(QGroupBox):
    """
    QListView (视图) + QStringListModel (模型) 基础用法。

    三步流程:
      1. 创建 Model 并填充数据
      2. 创建 View
      3. view.setModel(model)

    Model/View 架构的核心优势:
      - 数据与显示分离，同一份数据可多种方式展示
      - Model 数据变更自动通知所有关联 View 更新
      - 支持排序、过滤等代理操作
    """

    def __init__(self, parent=None):
        super().__init__("📋 QListView + QStringListModel — 列表模型基础", parent)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)

        # ── 左侧: QListView ──
        self.list_view = QListView()
        self.list_view.setStyleSheet("""
            QListView {
                border: 1px solid #DDD;
                border-radius: 6px;
                font-size: 14px;
                padding: 4px;
            }
            QListView::item {
                padding: 6px 10px;
                border-radius: 3px;
            }
            QListView::item:selected {
                background-color: #007BFF;
                color: white;
            }
        """)
        layout.addWidget(self.list_view, 2)

        # ── 右侧: 操作按钮 ──
        btn_panel = QWidget()
        btn_layout = QVBoxLayout(btn_panel)

        btn_layout.addWidget(QLabel("操作:"))
        btn_layout.addWidget(self._make_btn("➕ 添加", self._add_item))
        btn_layout.addWidget(self._make_btn("➖ 删除", self._remove_item))
        btn_layout.addWidget(self._make_btn("🔄 排序", self._sort_items))
        btn_layout.addWidget(self._make_btn("🔄 重置", self._reset_items))
        btn_layout.addStretch()

        layout.addWidget(btn_panel)

        # 初始化 Model
        self.model = QStringListModel()
        self.model.setStringList([
            "Python", "JavaScript", "TypeScript", "Go", "Rust",
            "Java", "C++", "C#", "Swift", "Kotlin"
        ])
        self.list_view.setModel(self.model)

        # 监听选中变化
        self.list_view.selectionModel().currentChanged.connect(self._on_selection)

    def _make_btn(self, text, handler):
        btn = QPushButton(text)
        btn.clicked.connect(handler)
        btn.setStyleSheet("""
            QPushButton {
                background: #007BFF; color: white; border: none;
                border-radius: 4px; padding: 6px 12px; font-size: 12px;
            }
            QPushButton:hover { background: #0056B3; }
        """)
        return btn

    def _add_item(self):
        """向 Model 插入新数据，View 自动更新。"""
        strings = self.model.stringList()
        strings.append(f"新语言 {len(strings)+1}")
        self.model.setStringList(strings)

    def _remove_item(self):
        """从 Model 删除当前选中项。"""
        index = self.list_view.currentIndex()
        if index.isValid():
            strings = self.model.stringList()
            del strings[index.row()]
            self.model.setStringList(strings)

    def _sort_items(self):
        """排序 Model 数据。"""
        strings = sorted(self.model.stringList())
        self.model.setStringList(strings)

    def _reset_items(self):
        self.model.setStringList([
            "Python", "JavaScript", "TypeScript", "Go", "Rust",
            "Java", "C++", "C#", "Swift", "Kotlin"
        ])

    def _on_selection(self, current, _previous):
        if current.isValid():
            data = self.model.data(current, Qt.ItemDataRole.DisplayRole)
            print(f"[ListView] 选中: {data}")


# =============================================================================
# 知识点 2: QTableView + QStandardItemModel
# =============================================================================

class TableModelDemo(QGroupBox):
    """
    QTableView (表格视图) + QStandardItemModel (通用模型)。

    QStandardItemModel 是最灵活的通用模型，支持:
      - 多行多列的表格数据
      - 树形结构 (父子关系)
      - 每个单元格独立的图标、字体、对齐等属性
      - 通过 setData() 设置不同角色数据
    """

    def __init__(self, parent=None):
        super().__init__("📊 QTableView + QStandardItemModel — 表格模型", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 创建 QTableView
        self.table_view = QTableView()
        self.table_view.setStyleSheet("""
            QTableView {
                border: 1px solid #DDD;
                border-radius: 6px;
                gridline-color: #F0F0F0;
                alternate-background-color: #F8FAFC;
                selection-background-color: #D2E3FC;
                font-size: 13px;
            }
            QTableView::item {
                padding: 6px 10px;
            }
            QTableView::item:selected {
                background-color: #007BFF;
                color: white;
            }
            QHeaderView::section {
                background: #F0F0F0;
                padding: 8px;
                font-weight: bold;
                border: none;
                border-bottom: 2px solid #DDD;
            }
        """)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # 创建 QStandardItemModel
        self.model = QStandardItemModel()
        self.model.setHorizontalHeaderLabels(["姓名", "年龄", "城市", "职业"])

        # 添加数据行
        data = [
            ["张三", "28", "北京", "软件工程师"],
            ["李四", "32", "上海", "产品经理"],
            ["王五", "25", "深圳", "UI 设计师"],
            ["赵六", "35", "杭州", "架构师"],
            ["孙七", "29", "广州", "数据分析师"],
        ]
        for row_data in data:
            items = []
            for i, value in enumerate(row_data):
                from PySide6.QtGui import QStandardItem
                item = QStandardItem(value)
                item.setTextAlignment(Qt.AlignCenter)

                # 演示: 为年龄列设置工具提示和背景色
                if i == 1:
                    item.setData(f"{value}岁", Qt.ItemDataRole.ToolTipRole)
                    age = int(value)
                    if age < 30:
                        item.setData(QColor("#D4EDDA"), Qt.ItemDataRole.BackgroundRole)
                items.append(item)
            self.model.appendRow(items)

        # 关联 Model ↔ View
        self.table_view.setModel(self.model)

        layout.addWidget(self.table_view)

        # 操作按钮
        btn_layout = QHBoxLayout()
        for text, handler in [
            ("➕ 添加行", self._add_row),
            ("➖ 删除选中行", self._remove_row),
            ("📊 统计", self._show_stats),
        ]:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background: #007BFF; color: white; border: none;
                    border-radius: 4px; padding: 6px 14px; font-size: 12px;
                }
                QPushButton:hover { background: #0056B3; }
            """)
            btn.clicked.connect(handler)
            btn_layout.addWidget(btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def _add_row(self):
        from PySide6.QtGui import QStandardItem
        row = [
            QStandardItem(f"新用户{self.model.rowCount()+1}"),
            QStandardItem("25"),
            QStandardItem("未知"),
            QStandardItem("待定"),
        ]
        for item in row:
            item.setTextAlignment(Qt.AlignCenter)
        self.model.appendRow(row)

    def _remove_row(self):
        selected = self.table_view.currentIndex()
        if selected.isValid():
            self.model.removeRow(selected.row())

    def _show_stats(self):
        total = self.model.rowCount()
        ages = []
        for r in range(total):
            item = self.model.item(r, 1)
            if item:
                try:
                    ages.append(int(item.text()))
                except ValueError:
                    pass
        avg = sum(ages) / len(ages) if ages else 0
        QMessageBox.information(
            self, "统计",
            f"总人数: {total}\n"
            f"平均年龄: {avg:.1f} 岁\n"
            f"年龄范围: {min(ages)}~{max(ages)} 岁" if ages else f"总人数: {total}"
        )


# =============================================================================
# 知识点 3: 自定义 QAbstractTableModel
# =============================================================================

class EmployeeModel(QAbstractTableModel):
    """
    自定义数据模型示例。

    继承 QAbstractTableModel 需实现:
      - rowCount(parent)     → 返回行数
      - columnCount(parent)  → 返回列数
      - data(index, role)    → 返回指定角色数据
      - headerData(section, orientation, role) → 返回表头数据

    可选实现:
      - flags(index)         → 返回项目标志 (可编辑、可选中等)
      - setData(index, value, role) → 修改数据
      - insertRows / removeRows       → 增删行
    """

    HEADERS = ["ID", "姓名", "部门", "薪资(万)"]

    def __init__(self, parent=None):
        super().__init__(parent)
        # 内部数据存储: 列表的列表
        self._data = [
            [1, "张三", "技术部", 35.0],
            [2, "李四", "产品部", 28.0],
            [3, "王五", "设计部", 22.0],
            [4, "赵六", "市场部", 30.0],
            [5, "孙七", "财务部", 25.0],
            [6, "周八", "技术部", 40.0],
        ]

    def rowCount(self, parent=QModelIndex()):
        """返回数据行数 (必须实现)。"""
        return len(self._data)

    def columnCount(self, parent=QModelIndex()):
        """返回数据列数 (必须实现)。"""
        return len(self.HEADERS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        """
        返回指定索引和角色对应的数据 (必须实现)。

        角色 (Qt.ItemDataRole) 说明:
          - DisplayRole      显示的文本字符串
          - DecorationRole   装饰图标 (QPixmap/QIcon)
          - EditRole         编辑时使用的数据
          - ToolTipRole      工具提示文本
          - TextAlignmentRole 文本对齐方式
          - BackgroundRole   背景色 (QColor/QBrush)
          - ForegroundRole   前景色 (文字颜色)
          - FontRole         字体
          - UserRole         自定义数据 (从 UserRole 开始)
        """
        if not index.isValid():
            return None

        row, col = index.row(), index.column()
        value = self._data[row][col]

        if role == Qt.ItemDataRole.DisplayRole:
            # 薪资列格式化显示
            if col == 3:
                return f"¥{value:.1f}万"
            return str(value)

        elif role == Qt.ItemDataRole.TextAlignmentRole:
            # 居中对齐
            return Qt.AlignCenter

        elif role == Qt.ItemDataRole.ToolTipRole:
            # 所有单元格显示提示
            return f"{self.HEADERS[col]}: {self._data[row][col]}"

        elif role == Qt.ItemDataRole.BackgroundRole:
            # 高薪员工加绿色背景
            if col == 3 and self._data[row][col] >= 30:
                return QColor("#D4EDDA")

        elif role == Qt.ItemDataRole.ForegroundRole:
            # 高薪员工深绿色文字
            if col == 3 and self._data[row][col] >= 30:
                return QColor("#155724")

        elif role == Qt.ItemDataRole.FontRole:
            # ID 列加粗
            if col == 0:
                font = QFont()
                font.setBold(True)
                return font

        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        """返回表头数据 (必须实现)。"""
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self.HEADERS[section]
            else:
                return str(section + 1)  # 行号
        return None

    def flags(self, index):
        """
        返回项目标志 (可选实现)。
        Qt.ItemFlag.ItemIsEditable 使单元格可编辑。
        """
        default_flags = super().flags(index)
        if index.column() in (1, 2, 3):  # 姓名、部门、薪资可编辑
            return default_flags | Qt.ItemFlag.ItemIsEditable
        return default_flags

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        """
        编辑数据时的回调 (可选实现)。
        当用户双击编辑单元格后，此方法被调用。
        """
        if role == Qt.ItemDataRole.EditRole and index.isValid():
            row, col = index.row(), index.column()
            try:
                # 薪资列转换为浮点数
                if col == 3:
                    self._data[row][col] = float(value)
                elif col == 0:
                    self._data[row][col] = int(value)
                else:
                    self._data[row][col] = str(value)
                # 发出 dataChanged 信号通知 View 更新
                self.dataChanged.emit(index, index, [role])
                return True
            except (ValueError, TypeError):
                pass
        return False

    def insertRow(self, row, parent=QModelIndex()):
        """
        插入新行。
        调用 beginInsertRows / endInsertRows 通知 View。
        """
        self.beginInsertRows(parent, row, row)
        new_id = len(self._data) + 1
        self._data.insert(row, [new_id, "新员工", "待分配", 0.0])
        self.endInsertRows()
        return True

    def removeRow(self, row, parent=QModelIndex()):
        """删除指定行。"""
        if 0 <= row < len(self._data):
            self.beginRemoveRows(parent, row, row)
            del self._data[row]
            self.endRemoveRows()
            return True
        return False


class CustomModelDemo(QGroupBox):
    """演示自定义 QAbstractTableModel。"""

    def __init__(self, parent=None):
        super().__init__("🔧 自定义 QAbstractTableModel + 数据角色", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 文本说明各角色
        info = QLabel(
            "本演示通过自定义 TableModel 展示各数据角色:\n"
            "  • DisplayRole (显示文本)    • DecorationRole (图标)\n"
            "  • ToolTipRole (工具提示)     • BackgroundRole (背景色)\n"
            "  • ForegroundRole (前景色)   • FontRole (字体)\n"
            "  • TextAlignmentRole (对齐)   • EditRole (编辑数据)\n"
            "  • UserRole (自定义数据)"
        )
        info.setStyleSheet("font-size: 12px; color: #666; padding: 8px; background: #F8F9FA; border-radius: 4px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        self.model = EmployeeModel()

        self.table_view = QTableView()
        self.table_view.setModel(self.model)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_view.setStyleSheet("""
            QTableView {
                border: 1px solid #DDD;
                border-radius: 6px;
                gridline-color: #F0F0F0;
                font-size: 13px;
            }
            QHeaderView::section {
                background: #F0F0F0;
                padding: 8px;
                font-weight: bold;
                border: none;
                border-bottom: 2px solid #DDD;
            }
            QTableView::item:selected {
                background-color: #007BFF;
                color: white;
            }
        """)
        layout.addWidget(self.table_view)

        btn_layout = QHBoxLayout()
        for text, handler in [
            ("➕ 添加行", self._add_row),
            ("➖ 删除选中行", self._remove_row),
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            btn.setStyleSheet(
                "QPushButton { background: #007BFF; color: white; border: none; "
                "border-radius: 4px; padding: 6px 14px; font-size: 12px; }"
                "QPushButton:hover { background: #0056B3; }"
            )
            btn_layout.addWidget(btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def _add_row(self):
        self.model.insertRow(self.model.rowCount())

    def _remove_row(self):
        idx = self.table_view.currentIndex()
        if idx.isValid():
            self.model.removeRow(idx.row())


# =============================================================================
# 知识点 4: QTreeView + QFileSystemModel
# =============================================================================

class FileSystemDemo(QGroupBox):
    """
    QTreeView + QFileSystemModel 文件系统浏览。

    QFileSystemModel 是 PySide6 内置的文件系统模型，自动处理:
      - 文件和目录结构
      - 文件图标、类型信息
      - 文件大小、修改时间
      - 文件属性显示 (多列)
    """

    def __init__(self, parent=None):
        super().__init__("🌳 QTreeView + QFileSystemModel — 文件系统浏览", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 创建 QFileSystemModel
        self.model = QFileSystemModel()
        self.model.setRootPath(QDir.rootPath())
        # 设置过滤器，只显示目录和文件
        self.model.setFilter(
            QDir.Filter.AllDirs | QDir.Filter.Files | QDir.Filter.NoDotAndDotDot
        )

        # 创建 QTreeView
        self.tree = QTreeView()
        self.tree.setModel(self.model)
        # 设置根索引为用户主目录
        root_idx = self.model.index(str(Path.home()))
        self.tree.setRootIndex(root_idx)
        # 只显示名称列，隐藏大小/类型等列
        for col in range(1, self.model.columnCount()):
            self.tree.hideColumn(col)
        self.tree.setHeaderHidden(True)

        self.tree.setStyleSheet("""
            QTreeView {
                border: 1px solid #DDD;
                border-radius: 6px;
                font-size: 13px;
            }
            QTreeView::item {
                padding: 4px 6px;
            }
            QTreeView::item:selected {
                background-color: #007BFF;
                color: white;
            }
            QTreeView::branch {
                background: transparent;
            }
        """)

        layout.addWidget(self.tree)

        # 当前路径显示
        self.path_label = QLabel(f"📍 根路径: {Path.home()}")
        self.path_label.setStyleSheet("font-size: 12px; color: #666; margin-top: 4px;")
        layout.addWidget(self.path_label)

        # 选中文件时显示路径
        self.tree.selectionModel().currentChanged.connect(self._on_selection)

    def _on_selection(self, current, _previous):
        file_path = self.model.filePath(current)
        self.path_label.setText(f"📍 {file_path}")


# =============================================================================
# 知识点 5: QSortFilterProxyModel
# =============================================================================

class FilterDemo(QGroupBox):
    """
    QSortFilterProxyModel 代理过滤/排序演示。

    代理模式 (Proxy Pattern):
      View → ProxyModel (过滤/排序) → SourceModel (原始数据)

    优点:
      - 不修改原始 Model，只对 View 可见数据进行过滤
      - 可设置过滤规则 (正则表达式、自定义 filterAcceptsRow)
      - 支持多列排序
      - 可级联多个代理
    """

    def __init__(self, parent=None):
        super().__init__("🔍 QSortFilterProxyModel — 数据过滤与排序", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # ── 过滤输入框 ──
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("过滤:"))
        self.filter_edit = QLineEdit()
        self.filter_edit.setPlaceholderText("输入关键词过滤...")
        self.filter_edit.setStyleSheet(
            "border: 2px solid #CCC; border-radius: 6px; padding: 8px; font-size: 13px;"
        )
        filter_layout.addWidget(self.filter_edit)

        filter_layout.addWidget(QLabel("列:"))
        self.column_combo = QComboBox()
        self.column_combo.addItems(["全部列", "姓名", "部门", "薪资"])
        self.column_combo.setStyleSheet(
            "border: 2px solid #CCC; border-radius: 6px; padding: 6px; font-size: 13px;"
        )
        filter_layout.addWidget(self.column_combo)
        layout.addLayout(filter_layout)

        # ── 代理模型 ──
        # 1. 数据源 Model
        self.source_model = EmployeeModel()

        # 2. 代理 Model：连接在 View 和 Source Model 之间
        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(self.source_model)
        self.proxy_model.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        # 设置过滤关键列 (默认过滤所有列)
        self.proxy_model.setFilterKeyColumn(-1)

        # ── TableView 绑定代理 ──
        self.table_view = QTableView()
        self.table_view.setModel(self.proxy_model)  # ← 注意: 设置的是代理模型!
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSortingEnabled(True)  # 启用点击表头排序
        self.table_view.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_view.setStyleSheet("""
            QTableView {
                border: 1px solid #DDD;
                border-radius: 6px;
                gridline-color: #F0F0F0;
                font-size: 13px;
            }
            QHeaderView::section {
                background: #F0F0F0;
                padding: 8px;
                font-weight: bold;
                border: none;
                border-bottom: 2px solid #DDD;
            }
            QTableView::item:selected {
                background-color: #007BFF;
                color: white;
            }
        """)
        layout.addWidget(self.table_view)

        # ── 信号连接 ──
        self.filter_edit.textChanged.connect(self._apply_filter)
        self.column_combo.currentIndexChanged.connect(self._apply_filter)

    def _apply_filter(self):
        """根据输入和选定列更新过滤。"""
        text = self.filter_edit.text()
        col = self.column_combo.currentIndex()

        # 列映射: "全部列"=0(不映射), "姓名"=1, "部门"=2, "薪资"=3
        col_map = {0: -1, 1: 1, 2: 2, 3: 3}
        filter_col = col_map.get(col, -1)

        self.proxy_model.setFilterKeyColumn(filter_col)
        self.proxy_model.setFilterFixedString(text)

        # 更新状态
        row_count = self.proxy_model.rowCount()
        total = self.source_model.rowCount()
        self.table_view.setToolTip(
            f"过滤结果: {row_count}/{total} 行" if text else f"共 {total} 行"
        )


# =============================================================================
# 知识点 6: QDataWidgetMapper
# =============================================================================

class MapperDemo(QGroupBox):
    """
    QDataWidgetMapper — 数据到控件的映射。

    将 Model 的一行数据映射到一组 Widget (QLineEdit, QSpinBox 等):
      - 自动双向同步: Widget 编辑 → Model 数据更新
      - 支持导航: 上一条/下一条
      - 适合表单编辑 (如详情面板)

    关键方法:
      - setModel(model)
      - addMapping(widget, column)    将 widget 映射到 model 的第 column 列
      - toFirst() / toPrevious() / toNext() / toLast()
      - submit()  — 提交当前编辑到 Model
    """

    def __init__(self, parent=None):
        super().__init__("🔗 QDataWidgetMapper — 数据→控件映射", parent)
        from PySide6.QtWidgets import QDataWidgetMapper
        self.mapper = QDataWidgetMapper()

        # 共享 EmployeeModel 实例
        self.model = EmployeeModel()

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 表单
        form = QFormLayout()
        self.edit_name = QLineEdit()
        self.edit_dept = QLineEdit()
        self.edit_salary = QDoubleSpinBox()
        self.edit_salary.setRange(0, 999)
        self.edit_salary.setSuffix(" 万")

        for w in [self.edit_name, self.edit_dept, self.edit_salary]:
            w.setStyleSheet(
                "border: 2px solid #CCC; border-radius: 4px; padding: 6px; font-size: 13px;"
            )

        form.addRow("姓名:", self.edit_name)
        form.addRow("部门:", self.edit_dept)
        form.addRow("薪资:", self.edit_salary)
        layout.addLayout(form)

        # 建立映射
        self.mapper.setModel(self.model)
        self.mapper.addMapping(self.edit_name, 1)     # 第1列 → 姓名
        self.mapper.addMapping(self.edit_dept, 2)     # 第2列 → 部门
        self.mapper.addMapping(self.edit_salary, 3)   # 第3列 → 薪资
        self.mapper.toFirst()  # 映射到第一行

        # 导航按钮
        nav_layout = QHBoxLayout()
        for text, slot in [
            ("⏮ 第一条", self.mapper.toFirst),
            ("◀ 上一条", self.mapper.toPrevious),
            ("▶ 下一条", self.mapper.toNext),
            ("⏭ 最后", self.mapper.toLast),
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            btn.setStyleSheet(
                "QPushButton { background: #6C757D; color: white; border: none; "
                "border-radius: 4px; padding: 6px 10px; font-size: 12px; }"
                "QPushButton:hover { background: #5A6268; }"
            )
            nav_layout.addWidget(btn)

        # 提交按钮
        btn_submit = QPushButton("💾 提交修改")
        btn_submit.clicked.connect(self.mapper.submit)
        btn_submit.setStyleSheet(
            "QPushButton { background: #28A745; color: white; border: none; "
            "border-radius: 4px; padding: 6px 10px; font-size: 12px; }"
            "QPushButton:hover { background: #1E7E34; }"
        )
        nav_layout.addWidget(btn_submit)

        nav_layout.addStretch()
        layout.addLayout(nav_layout)

        # 当前行指示
        self.row_label = QLabel()
        self.row_label.setStyleSheet("font-size: 12px; color: #666;")
        layout.addWidget(self.row_label)

        # 监听 mapper 导航变化
        self.mapper.currentIndexChanged.connect(self._update_index)

    def _update_index(self, index):
        self.row_label.setText(f"当前行: {index + 1} / {self.model.rowCount()}")


# =============================================================================
# 综合项目: 学生成绩管理系统
# =============================================================================

class StudentModel(QAbstractTableModel):
    """
    学生成绩管理系统的自定义数据模型。

    存储字段:
      - 学号 (ID)
      - 姓名 (Name)
      - 语文 (Chinese)
      - 数学 (Math)
      - 英语 (English)
      - 总分 (Total, 自动计算)
      - 平均分 (Average, 自动计算)
    """

    HEADERS = ["学号", "姓名", "语文", "数学", "英语", "总分", "平均分"]

    def __init__(self, parent=None):
        super().__init__(parent)
        # 学生数据: [[id, name, chinese, math, english], ...]
        self._data = [
            ["2024001", "张小明", 85, 92, 78],
            ["2024002", "李小红", 90, 88, 95],
            ["2024003", "王大伟", 72, 65, 80],
            ["2024004", "赵小芳", 95, 90, 93],
            ["2024005", "孙小强", 68, 75, 70],
            ["2024006", "周小丽", 88, 82, 91],
            ["2024007", "吴小杰", 78, 85, 80],
            ["2024008", "郑小雅", 92, 95, 96],
            ["2024009", "钱小勇", 60, 58, 65],
            ["2024010", "陈小慧", 86, 88, 84],
        ]

    def rowCount(self, parent=QModelIndex()):
        return len(self._data)

    def columnCount(self, parent=QModelIndex()):
        return len(self.HEADERS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        row, col = index.row(), index.column()
        rec = self._data[row]  # [id, name, chinese, math, english]

        # 计算总分和平均分
        scores = [rec[2], rec[3], rec[4]]
        total = sum(scores)
        avg = total / 3.0

        if role == Qt.ItemDataRole.DisplayRole:
            if col == 0:
                return rec[0]  # 学号
            elif col == 1:
                return rec[1]  # 姓名
            elif col in (2, 3, 4):
                return str(rec[col])  # 单科成绩
            elif col == 5:
                return str(total)  # 总分
            elif col == 6:
                return f"{avg:.1f}"  # 平均分

        elif role == Qt.ItemDataRole.TextAlignmentRole:
            return Qt.AlignCenter

        elif role == Qt.ItemDataRole.ToolTipRole:
            name = rec[1]
            details = (
                f"学生: {name}\n"
                f"语文: {rec[2]} | 数学: {rec[3]} | 英语: {rec[4]}\n"
                f"总分: {total} | 平均分: {avg:.1f}"
            )
            return details

        elif role == Qt.ItemDataRole.BackgroundRole:
            # 不及格科目 (单科 < 60) 标红
            if col in (2, 3, 4) and rec[col] < 60:
                return QColor("#F8D7DA")
            # 总分列根据高低着色
            if col == 5:
                if total >= 270:
                    return QColor("#D4EDDA")  # 优秀: 绿色
                elif total >= 210:
                    return QColor("#FFF3CD")  # 中等: 黄色
                else:
                    return QColor("#F8D7DA")  # 较差: 红色

        elif role == Qt.ItemDataRole.ForegroundRole:
            if col in (2, 3, 4) and rec[col] < 60:
                return QColor("#721C24")  # 不及格深红色
            if col == 5 and total >= 270:
                return QColor("#155724")

        elif role == Qt.ItemDataRole.FontRole:
            # 学号和姓名列加粗
            if col in (0, 1):
                font = QFont()
                font.setBold(True)
                return font

        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self.HEADERS[section]
            else:
                return str(section + 1)
        return None

    def flags(self, index):
        """让成绩列可编辑。"""
        default = super().flags(index)
        if index.column() in (2, 3, 4):  # 语文、数学、英语可编辑
            return default | Qt.ItemFlag.ItemIsEditable
        return default

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        """修改成绩后自动更新总分/平均分。"""
        if role == Qt.ItemDataRole.EditRole and index.isValid():
            row, col = index.row(), index.column()
            if col in (2, 3, 4):
                try:
                    self._data[row][col] = int(float(value))
                    # 通知 View: 整行数据都变了 (因为总分/平均分依赖单科成绩)
                    top_left = self.index(row, 0)
                    bottom_right = self.index(row, len(self.HEADERS) - 1)
                    self.dataChanged.emit(top_left, bottom_right, [role])
                    return True
                except (ValueError, TypeError):
                    pass
        return False

    def add_student(self, name, chinese, math, english):
        """添加一个新学生。"""
        row = len(self._data)
        self.beginInsertRows(QModelIndex(), row, row)
        new_id = f"2024{row+1:03d}"
        self._data.append([new_id, name, chinese, math, english])
        self.endInsertRows()

    def remove_student(self, row):
        """删除指定行学生。"""
        if 0 <= row < len(self._data):
            self.beginRemoveRows(QModelIndex(), row, row)
            del self._data[row]
            self.endRemoveRows()
            return True
        return False

    def get_student(self, row):
        """获取指定行学生数据 (用于详情展示)。"""
        if 0 <= row < len(self._data):
            return dict(zip(
                ["id", "name", "chinese", "math", "english"],
                self._data[row]
            ))
        return None


class GradeFilterProxy(QSortFilterProxyModel):
    """
    学生成绩过滤器。

    支持按以下条件过滤:
      - 总成绩范围 (最低分~最高分)
      - 单科成绩范围
      - 姓名关键词
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._min_total = 0
        self._max_total = 300
        self._name_filter = ""

    def set_total_range(self, min_val, max_val):
        """设置总成绩过滤范围。"""
        self._min_total = min_val
        self._max_total = max_val
        self.invalidateFilter()

    def set_name_filter(self, text):
        """设置姓名关键词过滤。"""
        self._name_filter = text
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row, source_parent):
        """
        核心过滤方法 — 决定某行是否在视图中可见。

        View 调用此方法检查每一行，返回 True 表示该行可见。
        这里我们自定义过滤逻辑: 按总分范围 + 姓名关键词过滤。
        """
        model = self.sourceModel()
        if not model:
            return True

        # 获取该行的原始数据 (从 sourceModel 通过 UserRole 获取)
        rec = model._data[source_row]
        scores = [rec[2], rec[3], rec[4]]
        total = sum(scores)
        name = rec[1]

        # 总分范围检查
        if total < self._min_total or total > self._max_total:
            return False

        # 姓名关键词检查
        if self._name_filter and self._name_filter.lower() not in name.lower():
            return False

        return True


class AddStudentDialog(QDialog):
    """添加学生对话框。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("添加学生")
        self.setFixedSize(350, 250)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("请输入姓名")
        self.edit_name.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        form.addRow("姓名:", self.edit_name)

        self.spin_chinese = QSpinBox()
        self.spin_chinese.setRange(0, 100)
        self.spin_chinese.setValue(60)
        self.spin_chinese.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        form.addRow("语文:", self.spin_chinese)

        self.spin_math = QSpinBox()
        self.spin_math.setRange(0, 100)
        self.spin_math.setValue(60)
        self.spin_math.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        form.addRow("数学:", self.spin_math)

        self.spin_english = QSpinBox()
        self.spin_english.setRange(0, 100)
        self.spin_english.setValue(60)
        self.spin_english.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        form.addRow("英语:", self.spin_english)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        return (
            self.edit_name.text() or "未命名",
            self.spin_chinese.value(),
            self.spin_math.value(),
            self.spin_english.value(),
        )


class GradeManagementSystem(QGroupBox):
    """
    学生成绩管理系统 — Model/View 综合应用。

    功能:
      - 自定义 TableModel 存储学生数据
      - QTableView 表格展示 (带颜色标记)
      - 添加/删除/编辑学生
      - QSortFilterProxyModel 按成绩过滤
      - 点击行查看详情
      - 统计信息 (平均分、最高分、最低分)
    """

    def __init__(self, parent=None):
        super().__init__("🎓 学生成绩管理系统", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # ── 说明 ──
        info = QLabel(
            "📚 学生成绩管理系统 — Model/View 综合演示\n"
            "  • 自定义 QAbstractTableModel 存储学生数据\n"
            "  • QTableView 展示，颜色标记成绩等级 (绿/黄/红)\n"
            "  • QSortFilterProxyModel 过滤与排序\n"
            "  • 内置添加/删除/编辑功能"
        )
        info.setStyleSheet(
            "font-size: 12px; color: #666; padding: 10px; "
            "background: #F0F7FF; border: 1px solid #B8DAFF; border-radius: 6px;"
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        # ── 工具栏 ──
        toolbar = QHBoxLayout()

        btn_add = QPushButton("➕ 添加学生")
        btn_add.clicked.connect(self._add_student)
        toolbar.addWidget(btn_add)

        btn_del = QPushButton("➖ 删除选中")
        btn_del.clicked.connect(self._remove_student)
        toolbar.addWidget(btn_del)

        btn_stats = QPushButton("📊 统计")
        btn_stats.clicked.connect(self._show_stats)
        toolbar.addWidget(btn_stats)

        toolbar.addStretch()

        # 过滤区域
        toolbar.addWidget(QLabel("姓名:"))
        self.filter_name = QLineEdit()
        self.filter_name.setPlaceholderText("搜索姓名...")
        self.filter_name.setFixedWidth(120)
        self.filter_name.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        toolbar.addWidget(self.filter_name)

        toolbar.addWidget(QLabel("最低分:"))
        self.filter_min = QSpinBox()
        self.filter_min.setRange(0, 300)
        self.filter_min.setValue(0)
        self.filter_min.setFixedWidth(70)
        self.filter_min.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        toolbar.addWidget(self.filter_min)

        toolbar.addWidget(QLabel("最高分:"))
        self.filter_max = QSpinBox()
        self.filter_max.setRange(0, 300)
        self.filter_max.setValue(300)
        self.filter_max.setFixedWidth(70)
        self.filter_max.setStyleSheet("border: 1px solid #CCC; border-radius: 4px; padding: 6px;")
        toolbar.addWidget(self.filter_max)

        # 样式
        for btn in [btn_add, btn_del, btn_stats]:
            btn.setStyleSheet("""
                QPushButton {
                    background: #007BFF; color: white; border: none;
                    border-radius: 4px; padding: 6px 14px; font-size: 12px;
                }
                QPushButton:hover { background: #0056B3; }
            """)

        layout.addLayout(toolbar)

        # ── 主内容: TableView ──
        self.source_model = StudentModel()
        self.proxy_model = GradeFilterProxy()
        self.proxy_model.setSourceModel(self.source_model)

        self.table_view = QTableView()
        self.table_view.setModel(self.proxy_model)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSortingEnabled(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked |
            QAbstractItemView.EditTrigger.SelectedClicked
        )
        self.table_view.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_view.verticalHeader().setVisible(True)

        self.table_view.setStyleSheet("""
            QTableView {
                border: 1px solid #DDD;
                border-radius: 6px;
                gridline-color: #F0F0F0;
                font-size: 13px;
            }
            QTableView::item {
                padding: 6px;
            }
            QTableView::item:selected {
                background-color: #007BFF;
                color: white;
            }
            QHeaderView::section {
                background: #F0F0F0;
                padding: 8px;
                font-weight: bold;
                border: none;
                border-bottom: 2px solid #DDD;
            }
        """)
        layout.addWidget(self.table_view, 1)

        # ── 详情面板 ──
        detail_frame = QFrame()
        detail_frame.setStyleSheet(
            "background: #F8F9FA; border: 1px solid #DDD; border-radius: 6px; padding: 10px;"
        )
        detail_layout = QHBoxLayout(detail_frame)

        self.detail_label = QLabel("👆 点击表格中的行查看学生详情")
        self.detail_label.setStyleSheet("font-size: 13px; color: #666;")
        detail_layout.addWidget(self.detail_label)
        detail_layout.addStretch()

        self.detail_scores = QLabel()
        self.detail_scores.setStyleSheet("font-size: 12px; color: #555;")
        detail_layout.addWidget(self.detail_scores)

        layout.addWidget(detail_frame)

        # ── 信号 ──
        self.table_view.selectionModel().currentChanged.connect(self._on_row_selected)
        self.filter_name.textChanged.connect(self._apply_filters)
        self.filter_min.valueChanged.connect(self._apply_filters)
        self.filter_max.valueChanged.connect(self._apply_filters)

    def _apply_filters(self):
        """应用过滤条件。"""
        self.proxy_model.set_total_range(
            self.filter_min.value(),
            self.filter_max.value()
        )
        self.proxy_model.set_name_filter(self.filter_name.text())

    def _on_row_selected(self, current, _previous):
        """行选中时显示详情。"""
        if not current.isValid():
            return

        # 从 proxy model 映射到 source model 的行索引
        source_idx = self.proxy_model.mapToSource(current)
        student = self.source_model.get_student(source_idx.row())
        if student:
            scores = [student["chinese"], student["math"], student["english"]]
            total = sum(scores)
            avg = total / 3.0
            grade = "🌟 优秀" if avg >= 90 else ("👍 良好" if avg >= 75 else ("📝 及格" if avg >= 60 else "⚠️ 不及格"))

            self.detail_label.setText(
                f"📋 {student['id']} — {student['name']} | {grade}"
            )
            self.detail_scores.setText(
                f"语文: {student['chinese']} | "
                f"数学: {student['math']} | "
                f"英语: {student['english']} | "
                f"总分: {total} | 平均: {avg:.1f}"
            )

    def _add_student(self):
        """打开添加学生对话框。"""
        dialog = AddStudentDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, ch, ma, en = dialog.get_data()
            self.source_model.add_student(name, ch, ma, en)

    def _remove_student(self):
        """删除选中的学生。"""
        current = self.table_view.currentIndex()
        if current.isValid():
            source_idx = self.proxy_model.mapToSource(current)
            name = self.source_model._data[source_idx.row()][1]
            reply = QMessageBox.question(
                self, "确认删除",
                f"确定要删除学生「{name}」吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.source_model.remove_student(source_idx.row())
                self.detail_label.setText("👆 点击表格中的行查看学生详情")
                self.detail_scores.clear()

    def _show_stats(self):
        """显示统计信息。"""
        data = self.source_model._data
        if not data:
            QMessageBox.information(self, "统计", "暂无数据")
            return

        all_scores = []
        totals = []
        for rec in data:
            s = [rec[2], rec[3], rec[4]]
            all_scores.extend(s)
            totals.append(sum(s))

        stats_text = (
            f"📊 成绩统计\n\n"
            f"学生总数: {len(data)}\n"
            f"总分平均: {sum(totals)/len(totals):.1f}\n"
            f"总分最高: {max(totals)}\n"
            f"总分最低: {min(totals)}\n"
            f"全科平均: {sum(all_scores)/len(all_scores):.1f}\n"
            f"\n各科平均:\n"
            f"  语文: {sum(r[2] for r in data)/len(data):.1f}\n"
            f"  数学: {sum(r[3] for r in data)/len(data):.1f}\n"
            f"  英语: {sum(r[4] for r in data)/len(data):.1f}"
        )
        QMessageBox.information(self, "成绩统计", stats_text)


# =============================================================================
# 主窗口
# =============================================================================

class MainWindow(QMainWindow):
    """
    Unit 08 主窗口: Model/View 框架综合演示。

    QTabWidget 组织:
      Tab 0: QListView + QStringListModel
      Tab 1: QTableView + QStandardItemModel
      Tab 2: 自定义 QAbstractTableModel + 数据角色
      Tab 3: QTreeView + QFileSystemModel
      Tab 4: QSortFilterProxyModel (过滤代理)
      Tab 5: QDataWidgetMapper (数据映射)
      Tab 6: 综合项目 — 学生成绩管理系统
    """

    MAIN_QSS = """
        QMainWindow { background-color: #F5F6FA; }
        QTabWidget::pane {
            border: 1px solid #DDD;
            background: white;
            border-radius: 8px;
            padding: 12px;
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
        QGroupBox {
            font-weight: bold;
            color: #333;
            border: 1px solid #DDD;
            border-radius: 8px;
            margin-top: 12px;
            padding-top: 20px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 15px;
            padding: 0 8px;
        }
        QScrollArea { border: none; background: transparent; }
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 08: Model/View 框架")
        self.resize(1000, 750)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.MAIN_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        tabs = QTabWidget()

        tabs.addTab(self._wrap_scroll(ListModelDemo()), "📋 StringList")
        tabs.addTab(self._wrap_scroll(TableModelDemo()), "📊 StandardItem")
        tabs.addTab(self._wrap_scroll(CustomModelDemo()), "🔧 自定义 Model")
        tabs.addTab(self._wrap_scroll(FileSystemDemo()), "🌳 FileSystem")
        tabs.addTab(self._wrap_scroll(FilterDemo()), "🔍 FilterProxy")
        tabs.addTab(self._wrap_scroll(MapperDemo()), "🔗 Mapper")
        tabs.addTab(GradeManagementSystem(), "🎓 成绩管理")

        main_layout.addWidget(tabs)

        status = QLabel(
            "💡 提示: Model/View 框架是 PySide6 的核心架构。"
            "「成绩管理」Tab 是完整的学生成绩管理系统综合应用。"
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
