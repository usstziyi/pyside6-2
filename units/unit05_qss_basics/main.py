#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 05: QSS（Qt Style Sheets）基础语法
========================================
本文件演示 QSS 的核心概念：
  - 选择器类型：类型、ID、属性、类、后代
  - 盒模型：margin, border, padding, content
  - 颜色语法：rgb(), rgba(), #hex, 命名颜色
  - 字体属性：font-family, font-size, font-weight, font-style
  - 背景属性：background, background-image, background-repeat
  - 边框属性：border, border-radius, border-image
  - QSS 的三种设置方式
  - QSS 层叠与优先级

运行: python3 unit05_qss_basics/main.py
依赖: PySide6
"""

import sys
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QGroupBox, QCheckBox, QTabWidget,
    QGridLayout, QFrame, QSplitter, QTextEdit, QScrollArea
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor


# =============================================================================
# 知识点 1: QSS 的三种设置方式
# =============================================================================

def demo_three_ways_to_apply_qss():
    """
    QSS 有三种设置方式：
      1. 直接在代码中调用 setStyleSheet() 传入 QSS 字符串
      2. 从外部 .qss 文件读取内容后调用 setStyleSheet()
      3. 对单个控件调用 setStyleSheet() 覆盖全局样式

    下面是方式 1 和 3 的演示。方式 2 需要外部文件，见注释说明。
    """
    pass  # 此函数仅作文档说明，实际演示在 MainWindow 中


# =============================================================================
# 盒模型可视化组件
# =============================================================================

class BoxModelDemo(QGroupBox):
    """
    盒模型四层可视化演示。
    CSS/QSS 盒模型从外到内分为四层:
      - margin (外边距): 元素与相邻元素之间的间距，透明不可见
      - border (边框): 围绕 padding 的边框线，可有颜色/样式/宽度
      - padding (内边距): 边框与内容之间的间距，显示背景色/图片
      - content (内容): 实际内容区域 (文本/图片等)

    QSS 语法示例:
      QFrame {
          margin: 10px;           /* 外边距 */
          border: 2px solid red;  /* 边框 */
          padding: 10px;          /* 内边距 */
      }
    """

    BOX_MODEL_QSS = """
        /* ========== 最外层容器 (margin 演示) ==========
           margin: 外边距，元素与相邻元素的间距 */
        #marginLayer {
            background-color: #FFF3CD;   /* 浅黄色 = margin 区域 */
            margin: 20px;                /* 四周 20px 外边距 */
            border: 2px dashed #FFC107;  /* 虚线边框标示 margin 边界 */
            padding: 10px;
        }
        /* ========== 第2层容器 (border 演示) ==========
           border: 边框，位于 margin 内侧 */
        #borderLayer {
            background-color: #D1ECF1;   /* 浅蓝色 = border+padding 区域 */
            border: 5px solid #0C5460;   /* 5px 实线深色边框 */
            padding: 15px;
        }
        /* ========== 第3层容器 (padding 演示) ==========
           padding: 内边距，border 与 content 之间的空间 */
        #paddingLayer {
            background-color: #D4EDDA;   /* 浅绿色 = padding 区域 */
            border: 2px dashed #28A745;
            padding: 15px;
        }
        /* ========== 第4层容器 (content 演示) ==========
           content: 实际内容，文字/图片等在此显示 */
        #contentLayer {
            background-color: #F8D7DA;   /* 浅红色 = 内容区域 */
            border: 2px solid #DC3545;
            padding: 10px;
            font-size: 16px;
            font-weight: bold;
        }
        /* 标注标签样式 */
        .layerLabel {
            font-size: 12px;
            font-weight: bold;
            background: transparent;
            border: none;
        }
    """

    def __init__(self, parent=None):
        super().__init__("📦 盒模型 (Box Model) 可视化 — margin → border → padding → content", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.BOX_MODEL_QSS)

        # 外层 = margin 层
        margin_layer = QFrame()
        margin_layer.setObjectName("marginLayer")
        margin_layout = QVBoxLayout(margin_layer)
        margin_layout.setContentsMargins(5, 5, 5, 5)

        lbl_margin = QLabel("← margin (外边距 20px)")
        lbl_margin.setProperty("class", "layerLabel")
        margin_layout.addWidget(lbl_margin)

        # 第二层 = border 层
        border_layer = QFrame()
        border_layer.setObjectName("borderLayer")
        border_layout = QVBoxLayout(border_layer)
        border_layout.setContentsMargins(5, 5, 5, 5)

        lbl_border = QLabel("← border (边框 5px solid)")
        lbl_border.setProperty("class", "layerLabel")
        border_layout.addWidget(lbl_border)

        # 第三层 = padding 层
        padding_layer = QFrame()
        padding_layer.setObjectName("paddingLayer")
        padding_layout = QVBoxLayout(padding_layer)
        padding_layout.setContentsMargins(5, 5, 5, 5)

        lbl_padding = QLabel("← padding (内边距 15px)")
        lbl_padding.setProperty("class", "layerLabel")
        padding_layout.addWidget(lbl_padding)

        # 第四层 = content 层
        content_layer = QFrame()
        content_layer.setObjectName("contentLayer")
        content_layout = QVBoxLayout(content_layer)
        lbl_content = QLabel("📝 content (实际内容)")
        lbl_content.setProperty("class", "layerLabel")
        lbl_content.setAlignment(Qt.AlignCenter)
        lbl_content.setStyleSheet("color: #721C24; font-size: 18px; background: transparent; border: none;")
        content_layout.addWidget(lbl_content)

        padding_layout.addWidget(content_layer)
        border_layout.addWidget(padding_layer)
        margin_layout.addWidget(border_layer)
        self.layout_ = QVBoxLayout(self)
        self.layout_.addWidget(margin_layer)


# =============================================================================
# 选择器演示面板
# =============================================================================

class SelectorDemo(QGroupBox):
    """
    选择器是 QSS 规则中用于"选择"哪些控件应用样式的那部分。

    QSS 支持的选择器类型:
      1. 类型选择器: QPushButton { ... }           → 匹配所有该类型的控件
      2. ID 选择器:   #submitBtn { ... }             → 匹配 objectName 为指定值的控件
      3. 属性选择器:  QPushButton[flat="true"] { ... }  → 匹配具有特定属性的控件
      4. 类选择器:    .danger { ... }                → 匹配 property("class") 匹配的控件
      5. 后代选择器:  QGroupBox QPushButton { ... }  → 匹配某容器内的子控件
      6. 子元素选择器: QGroupBox > QPushButton { ... } → 直接子控件
      7. 分组选择器:   QLineEdit, QTextEdit { ... }   → 多个选择器共享样式

    层叠与优先级:
      - 优先级从低到高: 类型 < 类/属性 < ID < 内联
      - 相同优先级时，后定义的覆盖先定义的
      - !important 可提升某条声明的优先级
    """

    SELECTOR_QSS = """
        /* ─── 1. 类型选择器 (Type Selector) ───
           匹配所有 QPushButton 控件
           格式: QPushButton { property: value; } */
        QPushButton {
            background-color: #007BFF;
            color: white;
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-size: 13px;
            margin: 2px;
        }

        /* ─── 4-PART: 分组选择器 ───
           多个选择器共用同一套样式，用逗号分隔 */
        QLineEdit, QTextEdit {
            border: 2px solid #CCC;
            border-radius: 4px;
            padding: 6px;
            font-size: 14px;
        }

        /* ─── 2. ID 选择器 (ID Selector) ───
           匹配 objectName="submitBtn" 的控件
           优先级高于类型选择器
           格式: #objectName { property: value; } */
        #submitBtn {
            background-color: #28A745;       /* 绿色: 主要操作 */
            font-weight: bold;
        }
        #cancelBtn {
            background-color: #6C757D;       /* 灰色: 次要操作 */
        }

        /* ─── 4. 类选择器 (Class Selector) ───
           匹配 property("class") == "danger" 的控件
           在代码中通过 setProperty("class", "danger") 设置
           格式: .className { property: value; } */
        .danger {
            background-color: #DC3545;       /* 红色: 危险操作 */
            color: white;
        }

        /* ─── 3. 属性选择器 (Attribute Selector) ───
           匹配 flat 属性为 "true" 的 QPushButton
           格式: QPushButton[flat="true"] { property: value; } */
        QPushButton[flat="true"] {
            background-color: transparent;   /* 扁平按钮无背景 */
            color: #007BFF;
            border: 1px solid #007BFF;
        }

        /* ─── 5. 后代选择器 (Descendant Selector) ───
           匹配 QGroupBox 内部（任意层级）的 QLabel
           格式: ancestor descendant { property: value; } */
        #selectorDemo QLabel {
            font-size: 12px;
            color: #555;
        }

        /* ─── 6. 子元素选择器 (Child Selector) ───
           只匹配直接子元素，用 > 连接
           格式: parent > child { property: value; } */
        #buttonRow > QPushButton {
            margin: 4px;
        }

        /*
         * 优先级/层叠演示:
         * 下面的规则用 !important 提升某条属性的优先级
         * 格式: property: value !important;
         */
        #priorityTest {
            border: 1px solid #CCC;
            padding: 10px;
            border-radius: 5px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("🎯 选择器 (Selectors) 演示", parent)
        self.setObjectName("selectorDemo")
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.SELECTOR_QSS)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # ── 类型选择器说明 ──
        lbl_type = QLabel("▸ 类型选择器: 下面的按钮默认使用 QPushButton 全局样式 (蓝色)")
        lbl_type.setWordWrap(True)
        layout.addWidget(lbl_type)

        # ── ID 选择器演示 ──
        lbl_id = QLabel("▸ ID 选择器: 绿色=#submitBtn, 灰色=#cancelBtn")
        lbl_id.setWordWrap(True)
        layout.addWidget(lbl_id)

        btn_row = QWidget()
        btn_row.setObjectName("buttonRow")
        btn_row_layout = QHBoxLayout(btn_row)
        btn_row_layout.setContentsMargins(0, 0, 0, 0)

        btn_submit = QPushButton("✅ 提交 (ID=submitBtn)")
        btn_submit.setObjectName("submitBtn")
        btn_row_layout.addWidget(btn_submit)

        btn_cancel = QPushButton("❌ 取消 (ID=cancelBtn)")
        btn_cancel.setObjectName("cancelBtn")
        btn_row_layout.addWidget(btn_cancel)
        layout.addWidget(btn_row)

        # ── 类选择器演示 ──
        lbl_class = QLabel("▸ 类选择器 (.danger): 通过 setProperty('class', 'danger') 设置")
        lbl_class.setWordWrap(True)
        layout.addWidget(lbl_class)

        btn_danger = QPushButton("⚠️ 危险操作 (class=danger)")
        btn_danger.setProperty("class", "danger")
        layout.addWidget(btn_danger)

        # ── 属性选择器演示 ──
        lbl_attr = QLabel("▸ 属性选择器 QPushButton[flat='true']: 扁平按钮")
        lbl_attr.setWordWrap(True)
        layout.addWidget(lbl_attr)

        btn_flat = QPushButton("📎 扁平按钮 (flat=true)")
        btn_flat.setProperty("flat", "true")
        layout.addWidget(btn_flat)

        # ── 层叠/优先级演示 ──
        lbl_cascade = QLabel(
            "▸ 层叠与优先级:\n"
            "  类型 < 类/属性 < ID < 内联 styleSheet\n"
            "  同级时后定义的覆盖先定义的\n"
            "  !important 提升权重"
        )
        lbl_cascade.setWordWrap(True)
        layout.addWidget(lbl_cascade)

        # 优先级对比区域
        priority_frame = QFrame()
        priority_frame.setObjectName("priorityTest")
        priority_layout = QVBoxLayout(priority_frame)

        # 这个按钮被全局 QPushButton 规则选中(蓝色)，但也被内联样式覆盖
        btn_priority = QPushButton("🔴 内联样式覆盖全局 (红色)")
        # 方式 3: 对单个控件设置 QSS (优先级最高，类似内联样式)
        btn_priority.setStyleSheet("background-color: #DC3545; color: white; border: none; border-radius: 4px; padding: 8px;")
        priority_layout.addWidget(btn_priority)

        lbl_priority_note = QLabel("此按钮同时命中 QPushButton 类型选择器和内联 setStyleSheet，内联优先级更高")
        lbl_priority_note.setWordWrap(True)
        priority_layout.addWidget(lbl_priority_note)

        layout.addWidget(priority_frame)


# =============================================================================
# CSS 属性演示面板
# =============================================================================

class PropertyDemo(QGroupBox):
    """
    演示 QSS 中常用属性的语法和效果。
    包含: 颜色、字体、背景、边框 四大类。
    """

    PROPERTY_QSS = """
        /* ===== 颜色演示 =====
           四种写法:
             - #RRGGBB 或 #RGB (十六进制)
             - rgb(R, G, B)   (0-255 或百分比)
             - rgba(R, G, B, A)  (A=0透明~1不透明)
             - 命名颜色: red, blue, transparent 等 */
        #colorHex   { color: #FF6B35; font-weight: bold; }
        #colorRGB   { color: rgb(0, 123, 255); font-weight: bold; }
        #colorRGBA  { color: rgba(220, 53, 69, 0.8); font-weight: bold; }
        #colorName  { color: darkcyan; font-weight: bold; }

        /* ===== 字体演示 =====
           常用字体属性:
             - font-family: 字体族 (如 "Microsoft YaHei", sans-serif)
             - font-size: 字号 (px, pt, em)
             - font-weight: 粗细 (normal/bold/100-900)
             - font-style: 样式 (normal/italic/oblique)
             - text-decoration: 文本装饰 (none/underline/line-through) */
        #fontSerif       { font-family: "Georgia", serif; font-size: 15px; }
        #fontSans        { font-family: "Helvetica Neue", sans-serif; font-size: 15px; }
        #fontBold        { font-weight: bold; font-size: 15px; }
        #fontItalic      { font-style: italic; font-size: 15px; }
        #fontUnderline   { text-decoration: underline; font-size: 15px; }

        /* ===== 背景演示 =====
           常用背景属性:
             - background-color: 背景色
             - background-image: url(path)  背景图片
             - background-repeat: no-repeat/repeat-x/repeat-y
             - background-position: 定位
             - background: 简写属性 */
        #bgColor   { background-color: #17A2B8; color: white; padding: 8px; border-radius: 4px; }
        #bgGradient {
            /* 注意: QSS 的渐变语法与 CSS 略有不同
               qlineargradient 线性渐变 */
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #667eea, stop:1 #764ba2);
            color: white; padding: 8px; border-radius: 4px;
        }
        #bgRepeat {
            background-color: #F8F9FA;
            background-image: url(data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20'><circle cx='10' cy='10' r='3' fill='%23DE5300'/></svg>);
            background-repeat: repeat;
            padding: 10px; border: 1px solid #DDD; border-radius: 4px; min-height: 30px;
        }

        /* ===== 边框演示 =====
           常用边框属性:
             - border: width style color (简写)
             - border-radius: 圆角半径 (px 或 %)
             - border-style: solid/dashed/dotted/double/groove
             - border-width / border-color: 单独设置
             - border-image: url(path) 用图片做边框 (CSS3 border-image 在 QSS 中有限支持) */
        #borderSolid    { border: 3px solid #007BFF; padding: 8px; border-radius: 8px; }
        #borderDashed   { border: 3px dashed #28A745; padding: 8px; border-radius: 8px; }
        #borderDotted   { border: 3px dotted #DC3545; padding: 8px; border-radius: 8px; }
        #borderRadiusLg { border: 2px solid #6C757D; padding: 8px;
                          border-top-left-radius: 15px;
                          border-bottom-right-radius: 15px;
                          border-top-right-radius: 5px;
                          border-bottom-left-radius: 5px; }
        #borderColorPartial {
            border-width: 3px;
            border-style: solid;
            /* 分别为四条边设置颜色 */
            border-left-color: #007BFF;
            border-top-color: #28A745;
            border-right-color: #DC3545;
            border-bottom-color: #FFC107;
            padding: 8px; border-radius: 5px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("🎨 CSS 属性 (Properties) 演示 — 颜色 | 字体 | 背景 | 边框", parent)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(self.PROPERTY_QSS)

        layout = QVBoxLayout(self)

        # ── 颜色演示 ──
        lbl_color_title = QLabel("▎颜色 (Color)：四种写法")
        lbl_color_title.setStyleSheet("font-weight: bold; margin-top: 5px;")
        layout.addWidget(lbl_color_title)

        color_grid = QGridLayout()
        labels_color = [
            ("#FF6B35 (十六进制)", "colorHex"),
            ("rgb(0,123,255) (RGB)", "colorRGB"),
            ("rgba(220,53,69,0.8) (RGBA)", "colorRGBA"),
            ("darkcyan (命名颜色)", "colorName"),
        ]
        for i, (text, obj_name) in enumerate(labels_color):
            lbl = QLabel(text)
            lbl.setObjectName(obj_name)
            color_grid.addWidget(lbl, i // 2, i % 2)
        layout.addLayout(color_grid)

        # ── 字体演示 ──
        lbl_font_title = QLabel("▎字体 (Font)")
        lbl_font_title.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(lbl_font_title)

        font_grid = QGridLayout()
        labels_font = [
            ("Georgia, serif", "fontSerif"),
            ("Helvetica, sans-serif", "fontSans"),
            ("Bold (font-weight: bold)", "fontBold"),
            ("Italic (font-style: italic)", "fontItalic"),
            ("Underline (text-decoration)", "fontUnderline"),
        ]
        for i, (text, obj_name) in enumerate(labels_font):
            lbl = QLabel(f"  {text}")
            lbl.setObjectName(obj_name)
            font_grid.addWidget(lbl, i, 0)
        layout.addLayout(font_grid)

        # ── 背景演示 ──
        lbl_bg_title = QLabel("▎背景 (Background)")
        lbl_bg_title.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(lbl_bg_title)

        bg_grid = QGridLayout()
        labels_bg = [
            ("纯色背景 (#17A2B8)", "bgColor"),
            ("渐变背景 (qlineargradient)", "bgGradient"),
            ("图案重复 (SVG pattern)", "bgRepeat"),
        ]
        for i, (text, obj_name) in enumerate(labels_bg):
            lbl = QLabel(text)
            lbl.setObjectName(obj_name)
            lbl.setAlignment(Qt.AlignCenter)
            bg_grid.addWidget(lbl, i, 0)
        layout.addLayout(bg_grid)

        # ── 边框演示 ──
        lbl_border_title = QLabel("▎边框 (Border)")
        lbl_border_title.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(lbl_border_title)

        border_grid = QGridLayout()
        labels_border = [
            ("solid 实线 + 圆角 8px", "borderSolid"),
            ("dashed 虚线", "borderDashed"),
            ("dotted 点线", "borderDotted"),
            ("非对称圆角", "borderRadiusLg"),
            ("四边不同颜色", "borderColorPartial"),
        ]
        for i, (text, obj_name) in enumerate(labels_border):
            lbl = QLabel(f"  {text}")
            lbl.setObjectName(obj_name)
            border_grid.addWidget(lbl, i // 2, i % 2)
        layout.addLayout(border_grid)


# =============================================================================
# 登录表单演示 (综合应用)
# =============================================================================

class LoginForm(QGroupBox):
    """
    综合 QSS 演示: 一个美观的登录表单。

    应用知识点:
      - ID 选择器 (#loginFormContainer)
      - 后代选择器 (容器内所有子控件)
      - 类型选择器 (QLineEdit, QPushButton)
      - 伪状态 (QLineEdit:focus, QPushButton:hover)
      - 颜色/字体/背景/边框综合应用
    """

    FORM_QSS = """
        /* 表单容器 */
        #loginFormContainer {
            background-color: #FFFFFF;
            border: 1px solid #E0E0E0;
            border-radius: 12px;
            padding: 25px;
        }
        /* 标题 */
        #formTitle {
            font-size: 22px;
            font-weight: bold;
            color: #333;
            margin-bottom: 16px;
        }
        /* 输入框 */
        #loginFormContainer QLineEdit {
            border: 2px solid #E0E0E0;
            border-radius: 8px;              /* 圆角 8px */
            padding: 10px 14px;              /* 上下10px, 左右14px 内边距 */
            font-size: 14px;
            color: #333;
            background-color: #F8F9FA;
            margin: 4px 0;                   /* 上下外边距 */
        }
        /* 输入框获得焦点时 — 伪状态 :focus */
        #loginFormContainer QLineEdit:focus {
            border-color: #007BFF;            /* 焦点时边框变蓝 */
            background-color: #FFFFFF;
        }
        /* 占位符文字样式 */
        #loginFormContainer QLineEdit::placeholder {
            color: #AAAAAA;
            font-style: italic;
        }
        /* 复选框 */
        #loginFormContainer QCheckBox {
            font-size: 13px;
            color: #666;
            spacing: 8px;                    /* 复选框与文字间距 */
        }
        /* 主要按钮 — ID 选择器 */
        #loginBtn {
            background-color: #007BFF;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px;
            font-size: 15px;
            font-weight: bold;
            margin-top: 8px;
        }
        /* 主要按钮悬停 — 伪状态 :hover */
        #loginBtn:hover {
            background-color: #0056B3;
        }
        /* 主要按钮按下 — 伪状态 :pressed */
        #loginBtn:pressed {
            background-color: #004085;
        }
        /* 链接按钮 — 扁平样式 */
        #registerLink {
            background: transparent;
            border: none;
            color: #007BFF;
            font-size: 13px;
            text-decoration: underline;
        }
        #registerLink:hover {
            color: #0056B3;
        }
        /* 分割线 Label */
        #divider {
            color: #CCC;
            font-size: 13px;
        }
    """

    def __init__(self, parent=None):
        super().__init__("🔐 综合实例: 登录表单 (QSS 美化)", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 表单容器
        form = QWidget()
        form.setObjectName("loginFormContainer")
        form_layout = QVBoxLayout(form)
        form_layout.setSpacing(10)

        # 标题
        title = QLabel("👤 用户登录")
        title.setObjectName("formTitle")
        form_layout.addWidget(title)

        # 用户名输入
        lbl_user = QLabel("用户名")
        lbl_user.setStyleSheet("font-size: 13px; color: #666; font-weight: bold;")
        form_layout.addWidget(lbl_user)

        self.edit_user = QLineEdit()
        self.edit_user.setPlaceholderText("请输入用户名或邮箱")
        form_layout.addWidget(self.edit_user)

        # 密码输入
        lbl_pass = QLabel("密码")
        lbl_pass.setStyleSheet("font-size: 13px; color: #666; font-weight: bold;")
        form_layout.addWidget(lbl_pass)

        self.edit_pass = QLineEdit()
        self.edit_pass.setPlaceholderText("请输入密码")
        self.edit_pass.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.edit_pass)

        # 记住我 + 忘记密码
        row = QHBoxLayout()
        self.cb_remember = QCheckBox("记住我")
        row.addWidget(self.cb_remember)
        row.addStretch()
        btn_forgot = QPushButton("忘记密码?")
        btn_forgot.setProperty("class", "linkBtn")
        btn_forgot.setStyleSheet(
            "background: transparent; border: none; color: #007BFF; "
            "font-size: 13px; text-decoration: underline;"
        )
        row.addWidget(btn_forgot)
        form_layout.addLayout(row)

        # 登录按钮 (ID 选择器)
        btn_login = QPushButton("登 录")
        btn_login.setObjectName("loginBtn")
        form_layout.addWidget(btn_login)

        # 分割线
        divider = QLabel("——— 或者 ———")
        divider.setObjectName("divider")
        divider.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(divider)

        # 注册链接
        btn_register = QPushButton("还没有账号？立即注册 →")
        btn_register.setObjectName("registerLink")
        form_layout.addWidget(btn_register)

        form_layout.addStretch()

        layout.addWidget(form)
        # 应用 QSS (方式 1: 直接用字符串调用 setStyleSheet)
        form.setStyleSheet(self.FORM_QSS)


# =============================================================================
# QSS 从文件加载演示 (方式 2)
# =============================================================================

class QssFileLoader(QGroupBox):
    """
    演示 QSS 的第二种设置方式: 从外部 .qss 文件加载。

    流程:
      1. 用 Python 标准库读取 .qss 文件内容
      2. 调用 app.setStyleSheet(content) 或 widget.setStyleSheet(content)

    优点:
      - 样式与代码分离，便于维护
      - 可让设计师独立修改样式
      - 支持动态切换主题 (加载不同 .qss 文件)
    """

    def __init__(self, parent=None):
        super().__init__("📁 QSS 方式 2: 从 .qss 文件加载", parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        lbl_info = QLabel(
            "此面板演示从外部 .qss 文件加载样式。\n"
            "代码逻辑: with open('style.qss') as f: app.setStyleSheet(f.read())\n"
            "实际项目中将 QSS 独立为 .qss 文件，便于设计和代码分离。"
        )
        lbl_info.setWordWrap(True)
        lbl_info.setStyleSheet("color: #666; font-size: 13px; padding: 10px;")
        layout.addWidget(lbl_info)

        # 模拟一个带样式的按钮 — 展示文件加载的效果
        btn_file_styled = QPushButton("✨ 此按钮样式模拟来自外部 .qss 文件")
        btn_file_styled.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #F857A6, stop:1 #FF5858);
                color: white;
                border: none;
                border-radius: 20px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #FF5858, stop:1 #F857A6);
            }
        """)
        layout.addWidget(btn_file_styled)

        # 示例代码展示
        code_label = QLabel(
            "# 方式 2 示例代码:\n"
            "# style_path = Path(__file__).parent / 'theme.qss'\n"
            "# with open(style_path, 'r', encoding='utf-8') as f:\n"
            "#     app.setStyleSheet(f.read())"
        )
        code_label.setStyleSheet(
            "background: #1E1E1E; color: #D4D4D4; font-family: monospace; "
            "font-size: 12px; padding: 10px; border-radius: 6px;"
        )
        layout.addWidget(code_label)


# =============================================================================
# 主窗口
# =============================================================================

class MainWindow(QMainWindow):
    """
    Unit 05 主窗口: QSS 基础语法综合演示。

    使用 QTabWidget 将各个知识点面板组织为 Tab 页:
      Tab 0: 选择器演示
      Tab 1: CSS 属性演示
      Tab 2: 盒模型演示
      Tab 3: 登录表单 (综合)
      Tab 4: QSS 加载方式
    """

    # 窗口级别的 QSS (方式 1: 全局 setStyleSheet)
    MAIN_QSS = """
        /* 全局样式 — 类型选择器匹配所有 QMainWindow */
        QMainWindow {
            background-color: #F0F2F5;
        }
        /* TabWidget 整体样式 */
        QTabWidget::pane {
            border: 1px solid #D0D0D0;
            background: white;
            border-radius: 8px;
            padding: 15px;
        }
        QTabBar::tab {
            background: #E8E8E8;
            color: #666;
            padding: 10px 20px;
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
        /* GroupBox 统一样式 */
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
        /* ScrollArea */
        QScrollArea {
            border: none;
            background: transparent;
        }
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 05: QSS（Qt Style Sheets）基础语法")
        self.resize(700, 800)
        self.init_ui()

    def init_ui(self):
        # 应用全局 QSS
        self.setStyleSheet(self.MAIN_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Tab 容器
        self.tabs = QTabWidget()

        # Tab 0: 选择器演示
        self.selector_demo = SelectorDemo()
        scroll0 = self._wrap_scroll(self.selector_demo)
        self.tabs.addTab(scroll0, "🎯 选择器")

        # Tab 1: CSS 属性演示
        self.property_demo = PropertyDemo()
        scroll1 = self._wrap_scroll(self.property_demo)
        self.tabs.addTab(scroll1, "🎨 属性")

        # Tab 2: 盒模型演示
        self.box_demo = BoxModelDemo()
        scroll2 = self._wrap_scroll(self.box_demo)
        self.tabs.addTab(scroll2, "📦 盒模型")

        # Tab 3: 登录表单 (综合 QSS)
        self.login_form = LoginForm()
        scroll3 = self._wrap_scroll(self.login_form)
        self.tabs.addTab(scroll3, "🔐 登录表单")

        # Tab 4: QSS 加载方式
        self.loader_demo = QssFileLoader()
        scroll4 = self._wrap_scroll(self.loader_demo)
        self.tabs.addTab(scroll4, "📁 加载方式")

        main_layout.addWidget(self.tabs)

        # 底部状态信息
        status = QLabel(
            "💡 提示：切换到不同 Tab 查看 QSS 各项知识点的可视化演示。"
            "所有控件样式均由 QSS 定义，查看代码了解具体属性用法。"
        )
        status.setStyleSheet(
            "color: #666; font-size: 12px; padding: 8px; "
            "background: #FFF3CD; border-radius: 4px; margin-top: 5px;"
        )
        status.setWordWrap(True)
        main_layout.addWidget(status)

    @staticmethod
    def _wrap_scroll(widget):
        """将 widget 包装在 QScrollArea 中，确保内容过多时可滚动。"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(widget)
        return scroll


# =============================================================================
# 入口
# =============================================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # ── 可选: 方式 2 演示 — 读取外部 .qss 文件 ──
    # qss_path = Path(__file__).parent / "theme.qss"
    # if qss_path.exists():
    #     with open(qss_path, "r", encoding="utf-8") as f:
    #         app.setStyleSheet(f.read())

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
