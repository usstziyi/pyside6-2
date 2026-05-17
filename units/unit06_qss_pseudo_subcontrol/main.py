#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 06: QSS 伪状态 (Pseudo-States) 与 子控件 (Sub-Controls)
==============================================================
本文件演示 QSS 的两大进阶特性:

  伪状态 (Pseudo-States) — 控件在特定状态下的样式:
    :hover     鼠标悬停
    :pressed   鼠标按下
    :checked   选中状态 (适用于 QCheckBox, QRadioButton, QPushButton 等)
    :disabled  禁用状态
    :focus     获得键盘焦点
    :selected  被选中 (QListWidget/QTableWidget 的 item)
    :indeterminate  半选状态 (QCheckBox)
    :on / :off 开关状态 (QPushButton checkable)
    :read-only 只读 (QLineEdit)

  子控件 (Sub-Controls) — 复杂控件的组成部分:
    QPushButton    无子控件
    QCheckBox      ::indicator
    QRadioButton   ::indicator
    QComboBox      ::drop-down, ::down-arrow
    QSlider        ::groove, ::handle, ::sub-page, ::add-page
    QScrollBar     ::handle, ::add-line, ::sub-line, ::add-page, ::sub-page,
                   ::up-arrow, ::down-arrow, ::left-arrow, ::right-arrow
    QSpinBox       ::up-button, ::down-button
    QProgressBar   ::chunk
    QTabWidget     ::tab, ::tab-bar, ::pane

  + 样式展示器: 左侧列表选控件类型 → 右侧实时预览 QSS 效果
  + 动态主题切换 (亮色 / 暗色)

运行: python3 unit06_qss_pseudo_subcontrol/main.py
依赖: PySide6
"""

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QCheckBox, QRadioButton, QComboBox,
    QSlider, QScrollBar, QSpinBox, QProgressBar, QGroupBox,
    QListWidget, QListWidgetItem, QStackedWidget, QSplitter,
    QFrame, QLineEdit, QButtonGroup, QTextEdit
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont


# =============================================================================
# 知识点 1: 伪状态 (Pseudo-States) 详解
# =============================================================================

class PseudoStateDemo(QGroupBox):
    """
    伪状态选择器语法:
      选择器:伪状态 { property: value; }
      如: QPushButton:hover { background-color: red; }

    多个伪状态可组合:
      QPushButton:hover:pressed { ... }  同时满足 hover 和 pressed
      QPushButton:hover:!pressed { ... } hover 但未 pressed

    常用伪状态:
      :hover     — 鼠标指针在控件上方
      :pressed   — 鼠标按钮在控件上按下
      :checked   — 控件处于选中状态 (checkable 按钮、复选框等)
      :disabled  — 控件被禁用 (setEnabled(False))
      :focus     — 控件拥有键盘输入焦点
      :selected  — Item 被选中
      :on / :off — 开关状态 (例如 checkable QPushButton)
    """

    PSEUDO_STATE_QSS = """
        /* ========== QPushButton 伪状态综合演示 ========== */
        .pseudoBtn {
            background-color: #007BFF;
            color: white;
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-size: 14px;
            min-width: 140px;
        }
        /* :hover — 鼠标悬停时变化 */
        .pseudoBtn:hover {
            background-color: #0056B3;
            /* 轻微的缩放效果在 QSS 中不支持 transform,
               但可以改变 padding 模拟 */
            padding: 11px 22px;
        }
        /* :pressed — 鼠标按下时 */
        .pseudoBtn:pressed {
            background-color: #003D80;
            border: 2px solid #001F40;
        }
        /* :disabled — 控件禁用时 */
        .pseudoBtn:disabled {
            background-color: #CCCCCC;
            color: #888888;
        }
        /* :focus — 键盘焦点 */
        .pseudoBtn:focus {
            outline: 2px solid #FFC107;
            outline-offset: 2px;
        }

        /* ========== :checked 伪状态 (checkable 按钮) ========== */
        .toggleBtn {
            background-color: #E0E0E0;
            color: #333;
            border: 2px solid #CCC;
            border-radius: 20px;
            padding: 8px 16px;
            font-size: 13px;
            min-width: 100px;
        }
        .toggleBtn:checked {
            background-color: #28A745;
            color: white;
            border-color: #1E7E34;
        }
        .toggleBtn:hover { border-color: #999; }

        /* ========== :read-only 伪状态 ========== */
        .readonlyEdit {
            border: 2px solid #DDD;
            border-radius: 4px;
            padding: 8px;
            font-size: 13px;
        }
        .readonlyEdit:read-only {
            background-color: #F5F5F5;
            color: #999;
            border-color: #EEE;
        }

        /* 分组框 */
        .demoFrame {
            background: #FAFAFA;
            border: 1px solid #E0E0E0;
            border-radius: 8px;
            padding: 12px;
            margin: 4px 0;
        }
        .demoTitle {
            font-size: 12px;
            font-weight: bold;
            color: #555;
            margin-bottom: 4px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("🎭 伪状态 (Pseudo-States) 演示", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.PSEUDO_STATE_QSS)
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # ── hover / pressed / disabled / focus ──
        frame1 = QFrame()
        frame1_layout = QVBoxLayout(frame1)

        title1 = QLabel("QPushButton :hover | :pressed | :disabled | :focus")
        title1.setProperty("class", "demoTitle")
        frame1_layout.addWidget(title1)

        btn_row = QHBoxLayout()
        for text in ["悬停我", "点击我", "禁用的"]:
            btn = QPushButton(text)
            btn.setProperty("class", "pseudoBtn")
            btn_row.addWidget(btn)

        # 禁用最后一个按钮
        disabled_btn = btn_row.itemAt(2).widget()
        if disabled_btn:
            disabled_btn.setEnabled(False)

        frame1_layout.addLayout(btn_row)
        layout.addWidget(frame1)

        # ── checked (toggle) ──
        frame2 = QFrame()
        frame2_layout = QVBoxLayout(frame2)

        title2 = QLabel(":checked — checkable 按钮 (点击切换开/关)")
        title2.setProperty("class", "demoTitle")
        frame2_layout.addWidget(title2)

        toggle_row = QHBoxLayout()
        for i, text in enumerate(["粗体", "斜体", "下划线"]):
            btn = QPushButton(text)
            btn.setProperty("class", "toggleBtn")
            btn.setCheckable(True)  # 设置为可切换
            toggle_row.addWidget(btn)
        frame2_layout.addLayout(toggle_row)
        layout.addWidget(frame2)

        # ── read-only ──
        frame3 = QFrame()
        frame3_layout = QVBoxLayout(frame3)

        title3 = QLabel(":read-only — 只读输入框")
        title3.setProperty("class", "demoTitle")
        frame3_layout.addWidget(title3)

        edit_readonly = QLineEdit("这是只读内容，不可编辑")
        edit_readonly.setProperty("class", "readonlyEdit")
        edit_readonly.setReadOnly(True)
        frame3_layout.addWidget(edit_readonly)

        edit_normal = QLineEdit("这是普通输入框，可以编辑")
        edit_normal.setProperty("class", "readonlyEdit")
        frame3_layout.addWidget(edit_normal)

        layout.addWidget(frame3)

        # ── focus 演示 ──
        frame4 = QFrame()
        frame4_layout = QVBoxLayout(frame4)

        title4 = QLabel(":focus — 点击下方输入框获得焦点时边框高亮")
        title4.setProperty("class", "demoTitle")
        frame4_layout.addWidget(title4)

        focus_edit = QLineEdit()
        focus_edit.setPlaceholderText("点击我获得焦点 → 聚焦样式生效")
        focus_edit.setStyleSheet("""
            QLineEdit {
                border: 2px solid #CCC;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #007BFF;
                background-color: #F0F7FF;
            }
        """)
        frame4_layout.addWidget(focus_edit)

        layout.addWidget(frame4)
        layout.addStretch()


# =============================================================================
# 知识点 2: 子控件 (Sub-Controls) 自定义
# =============================================================================

class SubControlDemo(QGroupBox):
    """
    子控件 (Sub-Controls) 是复杂控件的内部组成部分。

    语法:
      选择器::子控件 { property: value; }
      选择器::子控件:伪状态 { property: value; }

    例如:
      QCheckBox::indicator { width: 20px; height: 20px; }  改变复选框图标大小
      QComboBox::drop-down { width: 30px; }                 改变下拉箭头区域宽度
      QSlider::handle { width: 20px; height: 20px; }        改变滑块大小
      QScrollBar::handle { background: #888; }              改变滚动条手柄颜色

    常用子控件列表:
      QCheckBox      ::indicator
      QRadioButton   ::indicator
      QComboBox      ::drop-down, ::down-arrow
      QSlider        ::groove, ::handle, ::sub-page, ::add-page
      QScrollBar     ::handle, ::add-line, ::sub-line, ::add-page, ::sub-page,
                     ::up-arrow, ::down-arrow
      QSpinBox       ::up-button, ::down-button
      QProgressBar   ::chunk
      QTabWidget     ::tab, ::tab-bar, ::pane
      QHeaderView    ::section
      QToolTip       整个控件
    """

    SUBCONTROL_QSS = """
        /* ================================================================
           QCheckBox ::indicator 子控件
           自定义复选框的勾选图标
           ================================================================ */
        .styledCheckBox {
            font-size: 14px;
            spacing: 10px;
            padding: 4px;
        }
        .styledCheckBox::indicator {
            width: 22px;
            height: 22px;
            border: 2px solid #AAA;
            border-radius: 4px;
            background-color: white;
        }
        .styledCheckBox::indicator:checked {
            background-color: #007BFF;
            border-color: #007BFF;
            /* QSS 不支持直接在 ::indicator 内绘图，实际项目用 image 属性
               或用 qproperty-icon 在代码中设置 */
        }
        .styledCheckBox::indicator:hover {
            border-color: #007BFF;
        }

        /* ================================================================
           QRadioButton ::indicator 子控件
           自定义单选按钮的圆形图标
           ================================================================ */
        .styledRadio {
            font-size: 14px;
            spacing: 10px;
            padding: 4px;
        }
        .styledRadio::indicator {
            width: 22px;
            height: 22px;
            border-radius: 11px;     /* 圆形 */
            border: 2px solid #AAA;
            background-color: white;
        }
        .styledRadio::indicator:checked {
            background-color: #007BFF;
            border-color: #007BFF;
        }
        .styledRadio::indicator:hover {
            border-color: #007BFF;
        }

        /* ================================================================
           QComboBox ::drop-down, ::down-arrow 子控件
           自定义下拉框的箭头按钮区域
           ================================================================ */
        .styledCombo {
            border: 2px solid #CCC;
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 14px;
            background-color: white;
            min-width: 150px;
        }
        .styledCombo::drop-down {
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 30px;
            border-left: 1px solid #CCC;
            border-top-right-radius: 6px;
            border-bottom-right-radius: 6px;
            background-color: #F0F0F0;
        }
        .styledCombo::down-arrow {
            width: 12px;
            height: 12px;
            /* image: url(...) 设置自定义箭头图标 */
        }
        .styledCombo QAbstractItemView {
            border: 1px solid #CCC;
            selection-background-color: #007BFF;
            selection-color: white;
            padding: 4px;
        }

        /* ================================================================
           QSlider ::groove, ::handle, ::sub-page 子控件
           自定义滑块的轨道和手柄
           ================================================================ */
        .styledSlider::groove:horizontal {
            height: 8px;
            background: #E0E0E0;
            border-radius: 4px;
            border: none;
        }
        .styledSlider::handle:horizontal {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #007BFF, stop:1 #00BFFF);
            width: 24px;
            height: 24px;
            margin: -8px 0;       /* 使 handle 在 groove 上居中 */
            border-radius: 12px;   /* 圆形手柄 */
            border: 2px solid white;
        }
        .styledSlider::handle:horizontal:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #0056B3, stop:1 #0099CC);
        }
        .styledSlider::sub-page:horizontal {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #007BFF, stop:1 #00BFFF);
            border-radius: 4px;
        }

        /* ================================================================
           QScrollBar 完整定制
           垂直滚动条的子控件:
             ::handle      — 拖动手柄
             ::add-line    — 底部按钮区域
             ::sub-line    — 顶部按钮区域
             ::add-page    — handle 与 add-line 之间的空白
             ::sub-page    — handle 与 sub-line 之间的空白
             ::up-arrow    — 向上箭头
             ::down-arrow  — 向下箭头
           ================================================================ */
        .styledScrollBar:vertical {
            border: none;
            background: #F0F0F0;
            width: 12px;
            margin: 0;
        }
        .styledScrollBar::handle:vertical {
            background: #C0C0C0;
            border-radius: 6px;
            min-height: 30px;      /* 最小高度，防止手柄太小 */
        }
        .styledScrollBar::handle:vertical:hover {
            background: #A0A0A0;
        }
        .styledScrollBar::handle:vertical:pressed {
            background: #808080;
        }
        .styledScrollBar::add-line:vertical {
            height: 0px;            /* 隐藏上下按钮 */
        }
        .styledScrollBar::sub-line:vertical {
            height: 0px;
        }
        .styledScrollBar::add-page:vertical,
        .styledScrollBar::sub-page:vertical {
            background: none;       /* 空白区域透明 */
        }

        /* ================================================================
           QSpinBox ::up-button, ::down-button 子控件
           自定义数字输入框的增减按钮
           ================================================================ */
        .styledSpinBox {
            border: 2px solid #CCC;
            border-radius: 6px;
            padding: 8px;
            font-size: 14px;
            background: white;
            min-width: 100px;
        }
        .styledSpinBox::up-button {
            subcontrol-origin: border;
            subcontrol-position: top right;
            width: 28px;
            border-left: 1px solid #CCC;
            border-bottom: 1px solid #CCC;
            border-top-right-radius: 4px;
            background-color: #F0F0F0;
        }
        .styledSpinBox::up-button:hover {
            background-color: #007BFF;
        }
        .styledSpinBox::down-button {
            subcontrol-origin: border;
            subcontrol-position: bottom right;
            width: 28px;
            border-left: 1px solid #CCC;
            border-bottom-right-radius: 4px;
            background-color: #F0F0F0;
        }
        .styledSpinBox::down-button:hover {
            background-color: #007BFF;
        }

        /* ================================================================
           QProgressBar ::chunk 子控件
           自定义进度条的前进块
           ================================================================ */
        .styledProgress {
            border: 2px solid #E0E0E0;
            border-radius: 10px;
            background-color: #F5F5F5;
            text-align: center;
            font-size: 12px;
            font-weight: bold;
            color: #333;
            height: 24px;
        }
        .styledProgress::chunk {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #007BFF, stop:1 #00D4AA);
            border-radius: 8px;     /* chunk 的圆角 */
        }
    """

    def __init__(self, parent=None):
        super().__init__("🔧 子控件 (Sub-Controls) 自定义演示", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # ── QCheckBox ::indicator ──
        lbl_cb = QLabel("▸ QCheckBox ::indicator — 自定义复选框图标")
        lbl_cb.setStyleSheet("font-weight: bold; font-size: 13px;")
        layout.addWidget(lbl_cb)

        cb_row = QHBoxLayout()
        options = ["选项 A", "选项 B", "选项 C"]
        for opt in options:
            cb = QCheckBox(opt)
            cb.setProperty("class", "styledCheckBox")
            cb_row.addWidget(cb)
        cb_row.addStretch()
        layout.addLayout(cb_row)

        # ── QRadioButton ::indicator ──
        lbl_rb = QLabel("▸ QRadioButton ::indicator — 自定义单选按钮")
        lbl_rb.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_rb)

        rb_row = QHBoxLayout()
        radio_group = QButtonGroup(self)
        for i, opt in enumerate(["男", "女", "保密"]):
            rb = QRadioButton(opt)
            rb.setProperty("class", "styledRadio")
            if i == 0:
                rb.setChecked(True)
            radio_group.addButton(rb)
            rb_row.addWidget(rb)
        rb_row.addStretch()
        layout.addLayout(rb_row)

        # ── QComboBox ::drop-down, ::down-arrow ──
        lbl_combo = QLabel("▸ QComboBox ::drop-down + ::down-arrow — 自定义下拉框")
        lbl_combo.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_combo)

        combo = QComboBox()
        combo.setProperty("class", "styledCombo")
        combo.addItems(["请选择一个选项", "Python", "JavaScript", "TypeScript", "Go", "Rust"])
        layout.addWidget(combo)

        # ── QSlider ::groove, ::handle, ::sub-page ──
        lbl_slider = QLabel("▸ QSlider ::groove + ::handle + ::sub-page — 自定义滑块")
        lbl_slider.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_slider)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setProperty("class", "styledSlider")
        slider.setValue(60)
        layout.addWidget(slider)

        # ── QScrollBar ──
        lbl_sb = QLabel("▸ QScrollBar — 完整定制滚动条 (右侧滚动条)")
        lbl_sb.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_sb)

        # 用一个带滚动条的文本区域演示
        text_area = QTextEdit()
        text_area.setProperty("class", "styledScrollBar")
        text_area.setMaximumHeight(100)
        text_area.setPlainText(
            "这是一段用于演示滚动条样式的文字。\n" * 10 +
            "滚动右侧的滚动条来查看自定义效果。"
        )
        layout.addWidget(text_area)

        # ── QSpinBox ::up-button, ::down-button ──
        lbl_spin = QLabel("▸ QSpinBox ::up-button + ::down-button — 自定义数字输入框")
        lbl_spin.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_spin)

        spin = QSpinBox()
        spin.setProperty("class", "styledSpinBox")
        spin.setRange(0, 100)
        spin.setValue(42)
        layout.addWidget(spin)

        # ── QProgressBar ::chunk ──
        lbl_prog = QLabel("▸ QProgressBar ::chunk — 自定义进度条")
        lbl_prog.setStyleSheet("font-weight: bold; font-size: 13px; margin-top: 8px;")
        layout.addWidget(lbl_prog)

        self.progress_bar = QProgressBar()
        self.progress_bar.setProperty("class", "styledProgress")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(65)

        # 用定时器模拟进度变化
        self._prog_timer = QTimer(self)
        self._prog_timer.timeout.connect(self._update_progress)
        self._prog_timer.start(80)  # 每 80ms 更新
        self._prog_value = 0
        self._prog_direction = 1

        layout.addWidget(self.progress_bar)

        # 应用所有子控件 QSS
        self.setStyleSheet(self.SUBCONTROL_QSS)
        layout.addStretch()

    def _update_progress(self):
        """模拟进度条动画。"""
        self._prog_value += self._prog_direction * 2
        if self._prog_value >= 100:
            self._prog_value = 100
            self._prog_direction = -1
        elif self._prog_value <= 0:
            self._prog_value = 0
            self._prog_direction = 1
        self.progress_bar.setValue(self._prog_value)


# =============================================================================
# 知识点 3: 样式展示器 (Style Viewer)
# =============================================================================

THEMES = {
    "light": {
        "name": "☀️ 亮色主题",
        "app_bg": "#F5F6FA",
        "list_bg": "#FFFFFF",
        "list_item_bg": "#FFFFFF",
        "list_item_hover": "#E8F0FE",
        "list_item_selected": "#D2E3FC",
        "list_item_selected_text": "#1A73E8",
        "list_text": "#333333",
        "preview_bg": "#FFFFFF",
        "preview_border": "#E0E0E0",
        "label_color": "#333333",
        "section_title": "#1A73E8",
        "group_title": "#555555",
        "status_bg": "#FFF3CD",
        "status_color": "#856404",
        "scrollbar_bg": "#F0F0F0",
        "scrollbar_handle": "#C0C0C0",
        "scrollbar_handle_hover": "#A0A0A0",
    },
    "dark": {
        "name": "🌙 暗色主题",
        "app_bg": "#1E1E2E",
        "list_bg": "#2D2D3F",
        "list_item_bg": "#2D2D3F",
        "list_item_hover": "#3A3A52",
        "list_item_selected": "#45475A",
        "list_item_selected_text": "#89B4FA",
        "list_text": "#CDD6F4",
        "preview_bg": "#313244",
        "preview_border": "#45475A",
        "label_color": "#CDD6F4",
        "section_title": "#89B4FA",
        "group_title": "#A6ADC8",
        "status_bg": "#332B00",
        "status_color": "#F9E2AF",
        "scrollbar_bg": "#313244",
        "scrollbar_handle": "#585B70",
        "scrollbar_handle_hover": "#6C7086",
    }
}


class StyleViewer(QGroupBox):
    """
    交互式样式展示器: 左侧列表选择控件类型 → 右侧实时预览效果。

    知识点:
      - QListWidget + QStackedWidget 联动
      - 动态生成预览控件
      - 主题切换 (亮色/暗色) 通过替换全局 QSS 实现
    """

    def __init__(self, parent=None):
        super().__init__("🖥️ 交互式样式展示器 (Style Viewer)", parent)
        self.current_theme = "light"
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(0)

        # ── 左侧: 控件类型列表 ──
        self.list_widget = QListWidget()
        self.list_widget.setObjectName("controlList")
        self.list_widget.setFixedWidth(180)

        # 列表项: (显示名称, 页面索引)
        items = [
            ("🔘 QPushButton", 0),
            ("☑️ QCheckBox", 1),
            ("🔘 QRadioButton", 2),
            ("📋 QComboBox", 3),
            ("🎚️ QSlider", 4),
            ("📊 QProgressBar", 5),
            ("🔢 QSpinBox", 6),
            ("📝 QLineEdit", 7),
        ]
        for name, _ in items:
            item = QListWidgetItem(name)
            self.list_widget.addItem(item)

        self.list_widget.setCurrentRow(0)

        # ── 右侧: 预览区域 (QStackedWidget) ──
        self.stack = QStackedWidget()
        self._build_preview_pages()

        # ── 联动: 列表选中 → 切换预览页面 ──
        self.list_widget.currentRowChanged.connect(self.stack.setCurrentIndex)

        layout.addWidget(self.list_widget)
        layout.addWidget(self.stack, 1)

        self.apply_theme("light")

    def _build_preview_pages(self):
        """构建每个控件类型的预览页面。"""
        # 页面 0: QPushButton 预览
        page0 = self._make_preview_container("QPushButton 各状态预览")
        btn_layout = QVBoxLayout(page0)

        # 普通状态
        btn_normal = QPushButton("普通按钮 (Normal)")
        btn_normal.setObjectName("previewBtn")
        btn_layout.addWidget(btn_normal)

        # checkable 按钮
        btn_toggle = QPushButton("可切换按钮 (Checkable) — 点击切换")
        btn_toggle.setObjectName("previewToggleBtn")
        btn_toggle.setCheckable(True)
        btn_layout.addWidget(btn_toggle)

        # 禁用按钮
        btn_disabled = QPushButton("禁用按钮 (Disabled)")
        btn_disabled.setObjectName("previewBtn")
        btn_disabled.setEnabled(False)
        btn_layout.addWidget(btn_disabled)

        btn_layout.addStretch()
        self.stack.addWidget(page0)

        # 页面 1: QCheckBox
        page1 = self._make_preview_container("QCheckBox ::indicator 预览")
        cb_layout = QVBoxLayout(page1)
        for text in ["选项 Alpha", "选项 Beta (选中)", "选项 Gamma (禁用)"]:
            cb = QCheckBox(text)
            cb.setObjectName("previewCheckBox")
            cb_layout.addWidget(cb)
        cb_layout.itemAt(1).widget().setChecked(True)
        cb_layout.itemAt(2).widget().setEnabled(False)
        cb_layout.addStretch()
        self.stack.addWidget(page1)

        # 页面 2: QRadioButton
        page2 = self._make_preview_container("QRadioButton ::indicator 预览")
        rb_layout = QVBoxLayout(page2)
        rb_group = QButtonGroup(self)
        for i, text in enumerate(["选项 A", "选项 B", "选项 C"]):
            rb = QRadioButton(text)
            rb.setObjectName("previewRadio")
            rb_group.addButton(rb)
            if i == 0:
                rb.setChecked(True)
            rb_layout.addWidget(rb)
        rb_layout.addStretch()
        self.stack.addWidget(page2)

        # 页面 3: QComboBox
        page3 = self._make_preview_container("QComboBox ::drop-down + ::down-arrow 预览")
        combo_layout = QVBoxLayout(page3)
        combo = QComboBox()
        combo.setObjectName("previewCombo")
        combo.addItems(["选项 1", "选项 2", "选项 3", "选项 4"])
        combo_layout.addWidget(combo)
        combo_layout.addStretch()
        self.stack.addWidget(page3)

        # 页面 4: QSlider
        page4 = self._make_preview_container("QSlider ::groove + ::handle + ::sub-page 预览")
        slider_layout = QVBoxLayout(page4)
        for orient, label_text in [(Qt.Orientation.Horizontal, "水平滑块"), (Qt.Orientation.Vertical, "垂直滑块")]:
            lbl = QLabel(label_text)
            lbl.setObjectName("previewLabel")
            slider_layout.addWidget(lbl)
            sl = QSlider(orient)
            sl.setObjectName("previewSlider")
            sl.setValue(50)
            if orient == Qt.Orientation.Vertical:
                sl.setFixedHeight(100)
            slider_layout.addWidget(sl)
        slider_layout.addStretch()
        self.stack.addWidget(page4)

        # 页面 5: QProgressBar
        page5 = self._make_preview_container("QProgressBar ::chunk 预览")
        prog_layout = QVBoxLayout(page5)
        self._preview_progress = QProgressBar()
        self._preview_progress.setObjectName("previewProgress")
        self._preview_progress.setValue(72)
        prog_layout.addWidget(self._preview_progress)
        prog_layout.addStretch()
        self.stack.addWidget(page5)

        # 页面 6: QSpinBox
        page6 = self._make_preview_container("QSpinBox ::up-button + ::down-button 预览")
        spin_layout = QVBoxLayout(page6)
        spin = QSpinBox()
        spin.setObjectName("previewSpinBox")
        spin.setRange(0, 999)
        spin.setValue(42)
        spin_layout.addWidget(spin)
        spin_layout.addStretch()
        self.stack.addWidget(page6)

        # 页面 7: QLineEdit
        page7 = self._make_preview_container("QLineEdit :focus + :read-only 预览")
        edit_layout = QVBoxLayout(page7)

        edit_focus = QLineEdit()
        edit_focus.setObjectName("previewLineEdit")
        edit_focus.setPlaceholderText("点击获得焦点...")
        edit_layout.addWidget(edit_focus)

        edit_ro = QLineEdit("只读内容")
        edit_ro.setObjectName("previewLineEdit")
        edit_ro.setReadOnly(True)
        edit_layout.addWidget(edit_ro)

        edit_layout.addStretch()
        self.stack.addWidget(page7)

    def _make_preview_container(self, title_text):
        """创建一个预览容器 Frame，包含标题。"""
        frame = QFrame()
        frame.setObjectName("previewFrame")
        layout_v = QVBoxLayout(frame)
        title = QLabel(title_text)
        title.setObjectName("previewTitle")
        layout_v.addWidget(title)
        return frame

    def _build_theme_qss(self, theme_name):
        """根据主题名称构建完整的 QSS 字符串。"""
        t = THEMES[theme_name]

        return f"""
            /* ===== 全局 ===== */
            QMainWindow {{
                background-color: {t['app_bg']};
            }}
            QWidget {{
                color: {t['label_color']};
            }}
            QGroupBox {{
                border: 1px solid {t['preview_border']};
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 20px;
                font-weight: bold;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
                color: {t['group_title']};
            }}

            /* ===== 左侧列表 ===== */
            #controlList {{
                background-color: {t['list_bg']};
                border: none;
                border-right: 1px solid {t['preview_border']};
                font-size: 13px;
                outline: none;
                padding: 4px;
            }}
            #controlList::item {{
                padding: 10px 14px;
                border-radius: 6px;
                margin: 2px 4px;
                color: {t['list_text']};
            }}
            #controlList::item:hover {{
                background-color: {t['list_item_hover']};
            }}
            #controlList::item:selected {{
                background-color: {t['list_item_selected']};
                color: {t['list_item_selected_text']};
                font-weight: bold;
            }}

            /* ===== 右侧预览面板 ===== */
            #previewFrame {{
                background-color: {t['preview_bg']};
                border: 1px solid {t['preview_border']};
                border-radius: 8px;
                padding: 16px;
            }}
            #previewTitle {{
                font-size: 14px;
                font-weight: bold;
                color: {t['section_title']};
                margin-bottom: 10px;
            }}
            #previewLabel {{
                font-size: 13px;
                color: {t['label_color']};
            }}

            /* ── QPushButton 预览 ── */
            #previewBtn {{
                background-color: #007BFF;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 14px;
            }}
            #previewBtn:hover {{
                background-color: #0056B3;
            }}
            #previewBtn:pressed {{
                background-color: #003D80;
            }}
            #previewBtn:disabled {{
                background-color: #CCCCCC;
                color: #999999;
            }}
            #previewToggleBtn {{
                background-color: {t['preview_border']};
                border: 2px solid {t['preview_border']};
                border-radius: 20px;
                padding: 10px 20px;
                font-size: 14px;
            }}
            #previewToggleBtn:checked {{
                background-color: #28A745;
                color: white;
                border-color: #1E7E34;
            }}

            /* ── QCheckBox 预览 ── */
            #previewCheckBox {{
                font-size: 14px;
                spacing: 10px;
                padding: 4px;
            }}
            #previewCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border: 2px solid #AAA;
                border-radius: 4px;
                background-color: white;
            }}
            #previewCheckBox::indicator:checked {{
                background-color: #007BFF;
                border-color: #007BFF;
            }}

            /* ── QRadioButton 预览 ── */
            #previewRadio {{
                font-size: 14px;
                spacing: 10px;
                padding: 4px;
            }}
            #previewRadio::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 10px;
                border: 2px solid #AAA;
                background-color: white;
            }}
            #previewRadio::indicator:checked {{
                background-color: #007BFF;
                border-color: #007BFF;
            }}

            /* ── QComboBox 预览 ── */
            #previewCombo {{
                border: 2px solid #CCC;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
                background: white;
            }}
            #previewCombo::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 28px;
                border-left: 1px solid #CCC;
                border-radius: 0 6px 6px 0;
                background: #F0F0F0;
            }}

            /* ── QSlider 预览 ── */
            #previewSlider::groove:horizontal {{
                height: 6px;
                background: #E0E0E0;
                border-radius: 3px;
            }}
            #previewSlider::handle:horizontal {{
                background: #007BFF;
                width: 18px;
                height: 18px;
                margin: -6px 0;
                border-radius: 9px;
            }}
            #previewSlider::sub-page:horizontal {{
                background: #007BFF;
                border-radius: 3px;
            }}
            #previewSlider::groove:vertical {{
                width: 6px;
                background: #E0E0E0;
                border-radius: 3px;
            }}
            #previewSlider::handle:vertical {{
                background: #007BFF;
                width: 18px;
                height: 18px;
                margin: 0 -6px;
                border-radius: 9px;
            }}
            #previewSlider::sub-page:vertical {{
                background: #007BFF;
                border-radius: 3px;
            }}

            /* ── QProgressBar 预览 ── */
            #previewProgress {{
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                background: #F5F5F5;
                text-align: center;
                color: #333;
                height: 24px;
            }}
            #previewProgress::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #007BFF, stop:1 #00D4AA);
                border-radius: 8px;
            }}

            /* ── QSpinBox 预览 ── */
            #previewSpinBox {{
                border: 2px solid #CCC;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
                background: white;
            }}
            #previewSpinBox::up-button {{
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 28px;
                border-left: 1px solid #CCC;
                border-bottom: 1px solid #CCC;
                background: #F0F0F0;
            }}
            #previewSpinBox::down-button {{
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 28px;
                border-left: 1px solid #CCC;
                background: #F0F0F0;
            }}

            /* ── QLineEdit 预览 ── */
            #previewLineEdit {{
                border: 2px solid #CCC;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                background: white;
            }}
            #previewLineEdit:focus {{
                border-color: #007BFF;
                background: #F0F7FF;
            }}
            #previewLineEdit:read-only {{
                background: #F5F5F5;
                color: #999;
            }}

            /* ── QScrollBar ── */
            QScrollBar:vertical {{
                border: none;
                background: {t['scrollbar_bg']};
                width: 10px;
                margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {t['scrollbar_handle']};
                border-radius: 5px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {t['scrollbar_handle_hover']};
            }}
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: none;
            }}
        """

    def apply_theme(self, theme_name):
        """应用指定主题。"""
        self.current_theme = theme_name
        self.setStyleSheet(self._build_theme_qss(theme_name))


class ThemeSwitcher(QWidget):
    """主题切换控件。"""

    def __init__(self, viewer, parent=None):
        super().__init__(parent)
        self.viewer = viewer
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        lbl = QLabel("主题:")
        lbl.setStyleSheet("font-size: 13px; margin-right: 6px;")
        layout.addWidget(lbl)

        self.btn_light = QPushButton(THEMES["light"]["name"])
        self.btn_light.setCheckable(True)
        self.btn_light.setChecked(True)
        self.btn_light.clicked.connect(lambda: self._switch("light"))
        layout.addWidget(self.btn_light)

        self.btn_dark = QPushButton(THEMES["dark"]["name"])
        self.btn_dark.setCheckable(True)
        self.btn_dark.clicked.connect(lambda: self._switch("dark"))
        layout.addWidget(self.btn_dark)

        layout.addStretch()

        self.setStyleSheet("""
            QPushButton {
                padding: 6px 14px;
                border: 1px solid #CCC;
                border-radius: 4px;
                background: #F5F5F5;
                font-size: 13px;
            }
            QPushButton:checked {
                background: #007BFF;
                color: white;
                border-color: #007BFF;
            }
        """)

    def _switch(self, theme_name):
        self.btn_light.setChecked(theme_name == "light")
        self.btn_dark.setChecked(theme_name == "dark")
        self.viewer.apply_theme(theme_name)


# =============================================================================
# 主窗口
# =============================================================================

class MainWindow(QMainWindow):
    """
    Unit 06 主窗口: QSS 伪状态与子控件综合演示。

    使用 QTabWidget 组织:
      Tab 0: 伪状态演示
      Tab 1: 子控件演示
      Tab 2: 交互式样式展示器 + 主题切换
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
            padding: 10px 18px;
            margin-right: 2px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            font-size: 13px;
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
        self.setWindowTitle("Unit 06: QSS 伪状态与子控件")
        self.resize(800, 750)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.MAIN_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # ── 顶部: 主题切换器 ──
        theme_row = QHBoxLayout()

        title_label = QLabel("🎨 QSS 伪状态 & 子控件 综合演示")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #333;")
        theme_row.addWidget(title_label)
        theme_row.addStretch()

        theme_row.addStretch()
        main_layout.addLayout(theme_row)

        # Tab 容器
        self.tabs = QTabWidget()

        # Tab 0: 伪状态
        pseudo_demo = PseudoStateDemo()
        scroll0 = self._wrap_scroll(pseudo_demo)
        self.tabs.addTab(scroll0, "🎭 伪状态")

        # Tab 1: 子控件
        sub_demo = SubControlDemo()
        scroll1 = self._wrap_scroll(sub_demo)
        self.tabs.addTab(scroll1, "🔧 子控件")

        # Tab 2: 样式展示器
        viewer_tab = QWidget()
        viewer_layout = QVBoxLayout(viewer_tab)

        self.style_viewer = StyleViewer()
        self.theme_switcher = ThemeSwitcher(self.style_viewer)

        viewer_layout.addWidget(self.theme_switcher)
        viewer_layout.addWidget(self.style_viewer, 1)

        self.tabs.addTab(viewer_tab, "🖥️ 样式展示器")

        main_layout.addWidget(self.tabs)

        # 底部状态栏
        status = QLabel(
            "💡 提示: 在「样式展示器」Tab 中可以选择不同控件类型查看 QSS 效果，"
            "并通过主题切换器对比亮色/暗色主题。"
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
