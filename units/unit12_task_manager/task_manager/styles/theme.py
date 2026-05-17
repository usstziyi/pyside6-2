# -*- coding: utf-8 -*-
"""
===============================================================================
主题模块 — QSS 样式表定义（亮色/暗色主题）
===============================================================================

本模块定义两套完整的 QSS 主题，支持运行时切换。

设计要点：
  1. 使用 CSS 变量风格的组织方式
  2. 覆盖所有用到的控件（QMainWindow, QTableView, QPushButton 等）
  3. 暗色主题参考 Catppuccin Mocha 配色方案
  4. 亮色主题参考 Catppuccin Latte 配色方案
  5. 通过 setStyleSheet() 动态切换，无需重启应用

QSS 语法要点回顾：
  - #objectName   — ID 选择器
  - ClassName     — 类型选择器
  - Class::sub    — 子控件选择器
  - Class:pseudo  — 伪状态选择器
  - Class[prop="val"] — 属性选择器
"""

from PySide6.QtWidgets import QApplication


class Theme:
    """
    主题管理类。

    提供亮色和暗色两套主题的 QSS 样式表，
    以及主题切换方法。
    """

    # 当前主题名称
    LIGHT = "light"
    DARK = "dark"

    @staticmethod
    def get_stylesheet(theme_name: str) -> str:
        """
        获取指定主题的 QSS 样式表。

        Args:
            theme_name: 'light' 或 'dark'

        Returns:
            QSS 样式表字符串
        """
        if theme_name == Theme.LIGHT:
            return LIGHT_THEME
        return DARK_THEME

    @staticmethod
    def apply_theme(app: QApplication, theme_name: str):
        """
        将指定主题应用到整个应用。

        Args:
            app: QApplication 实例
            theme_name: 'light' 或 'dark'
        """
        app.setStyleSheet(Theme.get_stylesheet(theme_name))


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  暗色主题 (Dark Theme) — Catppuccin Mocha 风格                              ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

DARK_THEME = """
/* ================================================================
   暗色主题 — Catppuccin Mocha
   配色：
    - 背景：#1e1e2e (Base)
    - 表面：#313244 (Surface0)
    - 覆盖：#45475a (Surface1)
    - 文字：#cdd6f4 (Text)
    - 次要文字：#a6adc8 (Subtext0)
    - 蓝色：#89b4fa (Blue)
    - 绿色：#a6e3a1 (Green)
    - 红色：#f38ba8 (Red)
    - 黄色：#f9e2af (Yellow)
    - 紫色：#cba6f7 (Mauve)
   ================================================================ */

/* ── 全局默认 ── */
* {
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 13px;
    color: #cdd6f4;
}

/* ── 主窗口 ── */
QMainWindow {
    background-color: #1e1e2e;
}

QMainWindow::separator {
    background-color: #45475a;
    width: 1px;
}

/* ── 菜单栏 ── */
QMenuBar {
    background-color: #181825;
    color: #cdd6f4;
    border-bottom: 1px solid #45475a;
    padding: 2px;
}

QMenuBar::item {
    padding: 4px 10px;
    border-radius: 4px;
    margin: 2px;
}

QMenuBar::item:selected {
    background-color: #45475a;
}

/* ── 下拉菜单 ── */
QMenu {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 4px;
}

QMenu::item {
    padding: 6px 28px 6px 16px;
    border-radius: 4px;
    margin: 2px 4px;
}

QMenu::item:selected { background-color: #45475a; }
QMenu::separator {
    height: 1px;
    background-color: #45475a;
    margin: 4px 8px;
}

/* ── 状态栏 ── */
QStatusBar {
    background-color: #181825;
    color: #a6adc8;
    border-top: 1px solid #45475a;
    padding: 2px 8px;
    font-size: 12px;
}

/* ── 标签 ── */
QLabel {
    color: #cdd6f4;
    background: transparent;
}

QLabel#titleLabel {
    font-size: 16px;
    font-weight: bold;
    color: #cdd6f4;
}

QLabel#subtitleLabel {
    font-size: 12px;
    color: #a6adc8;
}

QLabel#statValue {
    font-size: 24px;
    font-weight: bold;
}

QLabel#statLabel {
    font-size: 11px;
    color: #a6adc8;
}

/* ── 按钮 ── */
QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
    min-width: 80px;
}

QPushButton:hover { background-color: #585b70; }
QPushButton:pressed { background-color: #6c7086; }
QPushButton:disabled {
    background-color: #313244;
    color: #585b70;
}

/* 主操作按钮（蓝色） */
QPushButton#btnPrimary {
    background-color: #89b4fa;
    color: #1e1e2e;
    font-weight: bold;
}
QPushButton#btnPrimary:hover { background-color: #b4d0fb; }

/* 危险操作按钮（红色） */
QPushButton#btnDanger {
    background-color: #f38ba8;
    color: #1e1e2e;
    font-weight: bold;
}
QPushButton#btnDanger:hover { background-color: #f5a8bd; }

/* 成功操作按钮（绿色） */
QPushButton#btnSuccess {
    background-color: #a6e3a1;
    color: #1e1e2e;
    font-weight: bold;
}
QPushButton#btnSuccess:hover { background-color: #b8ebae; }

/* 侧边栏选项按钮 */
QPushButton#sidebarBtn {
    background: transparent;
    border: none;
    border-radius: 6px;
    padding: 10px 12px;
    text-align: left;
    font-size: 13px;
    color: #cdd6f4;
    min-width: 0;
}
QPushButton#sidebarBtn:hover { background-color: #45475a; }
QPushButton#sidebarBtn:checked {
    background-color: #45475a;
    color: #89b4fa;
    font-weight: bold;
}

/* ── 输入框 ── */
QLineEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    selection-background-color: #585b70;
}

QLineEdit:focus {
    border-color: #89b4fa;
}

QLineEdit#searchBox {
    padding: 8px 36px 8px 12px;
    font-size: 14px;
}

/* ── 文本编辑框 ── */
QTextEdit, QPlainTextEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
    selection-background-color: #585b70;
}

QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #89b4fa;
}

/* ── 下拉框 ── */
QComboBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px 12px;
    min-width: 100px;
}

QComboBox:hover { border-color: #585b70; }
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border: none;
    border-left: 1px solid #45475a;
}

QComboBox QAbstractItemView {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    selection-background-color: #45475a;
    padding: 4px;
    outline: none;
}

QComboBox QAbstractItemView::item {
    padding: 6px 12px;
    border-radius: 4px;
}

/* ── 日期编辑 ── */
QDateEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px 12px;
}

QDateEdit:focus { border-color: #89b4fa; }
QDateEdit::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border: none;
    border-left: 1px solid #45475a;
}

QCalendarWidget {
    background-color: #313244;
    color: #cdd6f4;
}

/* ── 表格视图 ── */
QTableView, QTableWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    gridline-color: #313244;
    selection-background-color: #45475a;
    selection-color: #cdd6f4;
    outline: none;
}

QTableView::item, QTableWidget::item {
    padding: 6px 10px;
    border-bottom: 1px solid #313244;
}

QTableView::item:selected, QTableWidget::item:selected {
    background-color: #45475a;
}

QTableView::item:hover, QTableWidget::item:hover {
    background-color: #313244;
}

/* 交替行颜色 */
QTableView { alternate-background-color: #181825; }

/* ── 表头 ── */
QHeaderView::section {
    background-color: #313244;
    color: #cdd6f4;
    padding: 8px 10px;
    border: none;
    border-right: 1px solid #45475a;
    border-bottom: 2px solid #45475a;
    font-weight: bold;
    font-size: 12px;
}

QHeaderView::section:hover {
    background-color: #45475a;
}

/* ── 滚动条 ── */
QScrollBar:vertical {
    background: #1e1e2e;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #45475a;
    min-height: 30px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover { background: #585b70; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
    border: none;
}

QScrollBar:horizontal {
    background: #1e1e2e;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background: #45475a;
    min-width: 30px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover { background: #585b70; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
    border: none;
}

/* ── 分割条 ── */
QSplitter::handle {
    background-color: #45475a;
}

QSplitter::handle:horizontal { width: 1px; }
QSplitter::handle:vertical { height: 1px; }

/* ── 分组框 ── */
QGroupBox {
    color: #89b4fa;
    border: 1px solid #45475a;
    border-radius: 8px;
    margin-top: 14px;
    padding: 14px 10px 10px 10px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0px 6px;
}

/* ── 进度条 ── */
QProgressBar {
    background-color: #313244;
    border: none;
    border-radius: 4px;
    height: 16px;
    text-align: center;
    font-size: 11px;
}

QProgressBar::chunk {
    background-color: #89b4fa;
    border-radius: 4px;
}

/* ── 工具提示 ── */
QToolTip {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

/* ── 选项卡 ── */
QTabWidget::pane {
    background-color: #1e1e2e;
    border: 1px solid #45475a;
    border-radius: 6px;
}

QTabBar::tab {
    background-color: #313244;
    color: #a6adc8;
    padding: 8px 16px;
    border: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #1e1e2e;
    color: #89b4fa;
    font-weight: bold;
}

QTabBar::tab:hover { color: #cdd6f4; }

/* ── 复选框 ── */
QCheckBox {
    color: #cdd6f4;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #45475a;
    border-radius: 4px;
    background-color: #313244;
}

QCheckBox::indicator:checked {
    background-color: #89b4fa;
    border-color: #89b4fa;
}

QCheckBox::indicator:hover { border-color: #585b70; }

/* ── 单选框 ── */
QRadioButton {
    color: #cdd6f4;
    spacing: 8px;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #45475a;
    border-radius: 9px;
    background-color: #313244;
}

QRadioButton::indicator:checked {
    background-color: #89b4fa;
    border-color: #89b4fa;
}

/* ── 对话框 ── */
QDialog {
    background-color: #1e1e2e;
}

/* ── 微调控件 ── */
QSpinBox, QDoubleSpinBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 8px;
}

QSpinBox:focus { border-color: #89b4fa; }
"""


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  亮色主题 (Light Theme) — Catppuccin Latte 风格                             ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

LIGHT_THEME = """
/* ================================================================
   亮色主题 — Catppuccin Latte
   ================================================================ */

* {
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 13px;
    color: #4c4f69;
}

QMainWindow { background-color: #eff1f5; }
QMainWindow::separator { background-color: #ccd0da; width: 1px; }

QMenuBar {
    background-color: #e6e9ef;
    color: #4c4f69;
    border-bottom: 1px solid #ccd0da;
    padding: 2px;
}
QMenuBar::item { padding: 4px 10px; border-radius: 4px; margin: 2px; }
QMenuBar::item:selected { background-color: #ccd0da; }

QMenu {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 4px;
}
QMenu::item { padding: 6px 28px 6px 16px; border-radius: 4px; margin: 2px 4px; }
QMenu::item:selected { background-color: #ccd0da; }
QMenu::separator { height: 1px; background-color: #ccd0da; margin: 4px 8px; }

QStatusBar {
    background-color: #e6e9ef;
    color: #6c6f85;
    border-top: 1px solid #ccd0da;
    padding: 2px 8px;
    font-size: 12px;
}

QLabel { color: #4c4f69; background: transparent; }
QLabel#titleLabel { font-size: 16px; font-weight: bold; }
QLabel#subtitleLabel { font-size: 12px; color: #6c6f85; }
QLabel#statValue { font-size: 24px; font-weight: bold; }
QLabel#statLabel { font-size: 11px; color: #6c6f85; }

QPushButton {
    background-color: #ccd0da;
    color: #4c4f69;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    min-width: 80px;
}
QPushButton:hover { background-color: #bcc0cc; }
QPushButton:pressed { background-color: #acb0be; }
QPushButton:disabled { background-color: #e6e9ef; color: #bcc0cc; }

QPushButton#btnPrimary { background-color: #1e66f5; color: #eff1f5; font-weight: bold; }
QPushButton#btnPrimary:hover { background-color: #3a7afa; }
QPushButton#btnDanger { background-color: #d20f39; color: #eff1f5; font-weight: bold; }
QPushButton#btnDanger:hover { background-color: #e64553; }
QPushButton#btnSuccess { background-color: #40a02b; color: #eff1f5; font-weight: bold; }
QPushButton#btnSuccess:hover { background-color: #59b340; }

QPushButton#sidebarBtn {
    background: transparent;
    border: none;
    border-radius: 6px;
    padding: 10px 12px;
    text-align: left;
    color: #4c4f69;
    min-width: 0;
}
QPushButton#sidebarBtn:hover { background-color: #ccd0da; }
QPushButton#sidebarBtn:checked {
    background-color: #ccd0da;
    color: #1e66f5;
    font-weight: bold;
}

QLineEdit {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 8px 12px;
    selection-background-color: #ccd0da;
}
QLineEdit:focus { border-color: #1e66f5; }
QLineEdit#searchBox { padding: 8px 36px 8px 12px; font-size: 14px; }

QTextEdit, QPlainTextEdit {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 8px;
    selection-background-color: #ccd0da;
}
QTextEdit:focus, QPlainTextEdit:focus { border-color: #1e66f5; }

QComboBox {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 8px 12px;
    min-width: 100px;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border: none;
    border-left: 1px solid #ccd0da;
}
QComboBox QAbstractItemView {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 4px;
    selection-background-color: #ccd0da;
    padding: 4px;
    outline: none;
}
QComboBox QAbstractItemView::item { padding: 6px 12px; border-radius: 4px; }

QDateEdit {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 8px 12px;
}
QDateEdit:focus { border-color: #1e66f5; }
QDateEdit::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border: none;
    border-left: 1px solid #ccd0da;
}

QTableView, QTableWidget {
    background-color: #eff1f5;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    gridline-color: #ccd0da;
    selection-background-color: #ccd0da;
    selection-color: #4c4f69;
    outline: none;
}
QTableView::item, QTableWidget::item { padding: 6px 10px; border-bottom: 1px solid #ccd0da; }
QTableView::item:selected, QTableWidget::item:selected { background-color: #ccd0da; }
QTableView::item:hover, QTableWidget::item:hover { background-color: #e6e9ef; }
QTableView { alternate-background-color: #e6e9ef; }

QHeaderView::section {
    background-color: #e6e9ef;
    color: #4c4f69;
    padding: 8px 10px;
    border: none;
    border-right: 1px solid #ccd0da;
    border-bottom: 2px solid #ccd0da;
    font-weight: bold;
    font-size: 12px;
}
QHeaderView::section:hover { background-color: #ccd0da; }

QScrollBar:vertical { background: #eff1f5; width: 10px; border-radius: 5px; }
QScrollBar::handle:vertical { background: #ccd0da; min-height: 30px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #bcc0cc; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: #eff1f5; height: 10px; border-radius: 5px; }
QScrollBar::handle:horizontal { background: #ccd0da; min-width: 30px; border-radius: 5px; }
QScrollBar::handle:horizontal:hover { background: #bcc0cc; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QSplitter::handle { background-color: #ccd0da; }
QSplitter::handle:horizontal { width: 1px; }
QSplitter::handle:vertical { height: 1px; }

QGroupBox {
    color: #1e66f5;
    border: 1px solid #ccd0da;
    border-radius: 8px;
    margin-top: 14px;
    padding: 14px 10px 10px 10px;
    font-weight: bold;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0px 6px; }

QProgressBar {
    background-color: #e6e9ef;
    border: none;
    border-radius: 4px;
    height: 16px;
    text-align: center;
    font-size: 11px;
}
QProgressBar::chunk { background-color: #1e66f5; border-radius: 4px; }

QToolTip {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

QTabWidget::pane { background-color: #eff1f5; border: 1px solid #ccd0da; border-radius: 6px; }
QTabBar::tab {
    background-color: #e6e9ef;
    color: #6c6f85;
    padding: 8px 16px;
    border: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}
QTabBar::tab:selected { background-color: #eff1f5; color: #1e66f5; font-weight: bold; }
QTabBar::tab:hover { color: #4c4f69; }

QCheckBox { color: #4c4f69; spacing: 8px; }
QCheckBox::indicator {
    width: 18px; height: 18px;
    border: 2px solid #ccd0da; border-radius: 4px;
    background-color: #e6e9ef;
}
QCheckBox::indicator:checked { background-color: #1e66f5; border-color: #1e66f5; }
QCheckBox::indicator:hover { border-color: #bcc0cc; }

QRadioButton { color: #4c4f69; spacing: 8px; }
QRadioButton::indicator {
    width: 18px; height: 18px;
    border: 2px solid #ccd0da; border-radius: 9px;
    background-color: #e6e9ef;
}
QRadioButton::indicator:checked { background-color: #1e66f5; border-color: #1e66f5; }

QDialog { background-color: #eff1f5; }

QSpinBox, QDoubleSpinBox {
    background-color: #e6e9ef;
    color: #4c4f69;
    border: 1px solid #ccd0da;
    border-radius: 6px;
    padding: 6px 8px;
}
QSpinBox:focus { border-color: #1e66f5; }
"""
