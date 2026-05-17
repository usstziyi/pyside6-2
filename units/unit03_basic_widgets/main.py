#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 03: 基础控件全集

本文件系统覆盖 PySide6 最常用的基础控件，按功能分类:
  Tab 1 - 按钮类:  QPushButton（普通/切换/扁平/图标/菜单）
  Tab 2 - 标签类:  QLabel（文本/图片/超链接/对齐）
  Tab 3 - 输入类:  QLineEdit（输入框/密码/掩码/验证器）、QTextEdit（富文本）
  Tab 4 - 选择类:  QCheckBox（三态）、QRadioButton（按钮组）、QComboBox（下拉/可编辑）
  Tab 5 - 数值类:  QSpinBox / QDoubleSpinBox / QSlider / QDial / QProgressBar

使用 QTabWidget 分页组织，便于浏览和学习。
"""

import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QPushButton,
    QLabel,
    QLineEdit,
    QTextEdit,
    QCheckBox,
    QRadioButton,
    QButtonGroup,
    QComboBox,
    QSpinBox,
    QDoubleSpinBox,
    QSlider,
    QDial,
    QProgressBar,
    QMenu,
    QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer, QRegularExpression
from PySide6.QtGui import (
    QIcon,
    QPixmap,
    QFont,
    QIntValidator,
    QDoubleValidator,
    QRegularExpressionValidator,
    QAction,
)


class WidgetGallery(QMainWindow):
    """控件展示主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 03: 基础控件全集")
        self.resize(950, 700)

        # 创建标签页容器
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # 添加 5 个分类标签页
        self.tabs.addTab(self.tab_buttons(), "🔘 按钮类")
        self.tabs.addTab(self.tab_labels(), "🏷️ 标签类")
        self.tabs.addTab(self.tab_inputs(), "⌨️ 输入类")
        self.tabs.addTab(self.tab_selectors(), "✅ 选择类")
        self.tabs.addTab(self.tab_numbers(), "🔢 数值类")


    # ================================================================
    # Tab 1: 按钮类 — QPushButton 的各种形态
    # ================================================================
    def tab_buttons(self) -> QWidget:
        """
        【知识点 01】QPushButton 的五种形态

        1. 普通按钮: 标准点击按钮
        2. 切换按钮: setCheckable(True)，按下保持状态
        3. 扁平按钮: setFlat(True)，无边框，悬停才显示
        4. 带图标按钮: setIcon() 添加图标
        5. 带菜单按钮: setMenu() 弹出下拉菜单
        6. 默认按钮: setDefault(True)，按 Enter 键触发
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # --- 1. 普通按钮 ---
        group1 = QGroupBox("1. 普通按钮 (QPushButton)")
        v1 = QVBoxLayout(group1)
        btn_normal = QPushButton("我是一个普通按钮")
        btn_normal.setToolTip("鼠标悬停会显示这段提示文字")  # 工具提示
        btn_normal.clicked.connect(
            lambda: self._show_msg("普通按钮被点击了!")
        )
        v1.addWidget(btn_normal)
        layout.addWidget(group1)

        # --- 2. 切换按钮 ---
        group2 = QGroupBox("2. 切换按钮 (setCheckable=True)")
        h2 = QHBoxLayout(group2)

        btn_toggle = QPushButton("🔴 未激活")
        btn_toggle.setCheckable(True)  # 关键：启用切换状态
        # 点击后在"按下"和"弹起"之间切换
        btn_toggle.toggled.connect(
            lambda checked: btn_toggle.setText(
                "🟢 已激活" if checked else "🔴 未激活"
            )
        )
        h2.addWidget(btn_toggle)

        # 再演示一个关键样式切换
        btn_toggle2 = QPushButton("静音模式: 关")
        btn_toggle2.setCheckable(True)
        btn_toggle2.setStyleSheet("""
            QPushButton {
                background: #ddd;
                padding: 6px 14px;
                border-radius: 12px;
            }
            QPushButton:checked {
                background: #ff6b6b;
                color: white;
                font-weight: bold;
            }
        """)
        btn_toggle2.toggled.connect(
            lambda checked: btn_toggle2.setText(
                "静音模式: 开" if checked else "静音模式: 关"
            )
        )
        h2.addWidget(btn_toggle2)
        h2.addStretch()
        layout.addWidget(group2)

        # --- 3. 扁平按钮 ---
        group3 = QGroupBox("3. 扁平按钮 (setFlat=True)")
        h3 = QHBoxLayout(group3)
        btn_flat = QPushButton("悬停我才现身")
        btn_flat.setFlat(True)  # 无边框无背景，只在悬停时显示轮廓
        btn_flat.setCursor(Qt.CursorShape.PointingHandCursor)
        h3.addWidget(btn_flat)
        h3.addStretch()
        layout.addWidget(group3)

        # --- 4. 带图标按钮 ---
        group4 = QGroupBox("4. 带图标按钮 (setIcon)")
        h4 = QHBoxLayout(group4)

        # 用 QPixmap 生成纯色方块作为图标（本地无图标文件时可用）
        icon_pixmap = QPixmap(16, 16)
        icon_pixmap.fill(Qt.GlobalColor.green)

        btn_icon = QPushButton("保存")
        btn_icon.setIcon(QIcon(icon_pixmap))
        btn_icon.setIconSize(icon_pixmap.size())
        h4.addWidget(btn_icon)

        btn_icon2 = QPushButton("删除")
        del_pixmap = QPixmap(16, 16)
        del_pixmap.fill(Qt.GlobalColor.red)
        btn_icon2.setIcon(QIcon(del_pixmap))
        h4.addWidget(btn_icon2)

        h4.addStretch()
        layout.addWidget(group4)

        # --- 5. 带菜单按钮 ---
        group5 = QGroupBox("5. 带下拉菜单按钮 (setMenu)")
        h5 = QHBoxLayout(group5)

        btn_menu = QPushButton("操作 ▼")
        # 创建一个弹出菜单
        menu = QMenu(btn_menu)
        menu.addAction("新建文件")
        menu.addAction("打开文件")
        menu.addSeparator()  # 分隔线
        action_save = QAction("保存", menu)
        action_save.setShortcut("Ctrl+S")  # 设置快捷键
        menu.addAction(action_save)
        menu.addAction("另存为...")
        btn_menu.setMenu(menu)  # 绑定菜单到按钮
        h5.addWidget(btn_menu)

        h5.addStretch()
        layout.addWidget(group5)

        # --- 6. 默认按钮 ---
        group6 = QGroupBox("6. 默认按钮 (setDefault / setAutoDefault)")
        h6 = QHBoxLayout(group6)
        btn_default = QPushButton("按 Enter 直接触发我")
        btn_default.setDefault(True)
        btn_default.clicked.connect(lambda: self._show_msg("默认按钮被触发了!"))
        h6.addWidget(btn_default)
        h6.addStretch()
        layout.addWidget(group6)

        layout.addStretch()
        return page

    # ================================================================
    # Tab 2: 标签类 — QLabel
    # ================================================================
    def tab_labels(self) -> QWidget:
        """
        【知识点 02】QLabel 的功能演示

        QLabel 不只是显示文字:
        - 纯文本 / 富文本 (HTML)
        - 图片显示 (QPixmap)
        - 超链接 (openExternalLinks)
        - 文字对齐与换行
        - 文本可选复制
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # --- 1. 普通文本 + 对齐 ---
        group1 = QGroupBox("1. 普通文本标签（对齐方式）")
        grid1 = QGridLayout(group1)

        alignments = {
            "左对齐": Qt.AlignmentFlag.AlignLeft,
            "居中": Qt.AlignmentFlag.AlignCenter,
            "右对齐": Qt.AlignmentFlag.AlignRight,
            "左右对齐": Qt.AlignmentFlag.AlignJustify,
        }

        for i, (name, align) in enumerate(alignments.items()):
            label = QLabel(f"【{name}】 PySide6 是 Qt for Python 的官方绑定。")
            label.setAlignment(align | Qt.AlignmentFlag.AlignVCenter)
            label.setStyleSheet("border: 1px solid #ddd; padding: 6px;")
            label.setFixedHeight(36)
            grid1.addWidget(QLabel(f"{name}:"), i, 0)
            grid1.addWidget(label, i, 1)

        layout.addWidget(group1)

        # --- 2. 富文本 (HTML) ---
        group2 = QGroupBox("2. 富文本标签（HTML 支持）")
        v2 = QVBoxLayout(group2)
        label_rich = QLabel()
        label_rich.setText(
            '<h2 style="color:#4a90d9;">Rich Text 标题</h2>'
            '<p>QLabel 支持 <b>粗体</b>、<i>斜体</i>、'
            '<span style="color:red;">彩色</span>文本。</p>'
            '<ul><li>列表项 1</li><li>列表项 2</li></ul>'
        )
        label_rich.setTextFormat(Qt.TextFormat.RichText)
        v2.addWidget(label_rich)
        layout.addWidget(group2)

        # --- 3. 超链接 ---
        group3 = QGroupBox("3. 超链接标签（openExternalLinks）")
        v3 = QVBoxLayout(group3)
        label_link = QLabel(
            '访问 <a href="https://doc.qt.io/qtforpython-6/">'
            'PySide6 官方文档</a> 了解更多。'
        )
        label_link.setOpenExternalLinks(True)  # 关键：允许浏览器打开链接
        # 不设置为 True 的话，点击链接只在 Qt 内部触发 linkActivated 信号
        v3.addWidget(label_link)
        layout.addWidget(group3)

        # --- 4. 图片显示 ---
        group4 = QGroupBox("4. 图片标签（QPixmap）")
        v4 = QVBoxLayout(group4)
        label_img = QLabel()
        pixmap = QPixmap(200, 80)
        # 绘制一个简单的渐变方块作为演示图片
        pixmap.fill(Qt.GlobalColor.white)
        from PySide6.QtGui import QPainter, QColor, QLinearGradient
        painter = QPainter(pixmap)
        grad = QLinearGradient(0, 0, 200, 80)
        grad.setColorAt(0, QColor("#4a90d9"))
        grad.setColorAt(1, QColor("#50c878"))
        painter.fillRect(0, 0, 200, 80, grad)
        painter.setPen(Qt.GlobalColor.white)
        painter.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "PySide6")
        painter.end()

        label_img.setPixmap(pixmap)
        label_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v4.addWidget(label_img)
        layout.addWidget(group4)

        # --- 5. 可选文本 ---
        group5 = QGroupBox("5. 可选中文字（setTextInteractionFlags）")
        v5 = QVBoxLayout(group5)
        label_selectable = QLabel("这段文字可以被选中并复制 (Ctrl+C)。试试看！")
        label_selectable.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        v5.addWidget(label_selectable)
        layout.addWidget(group5)

        layout.addStretch()
        return page

    # ================================================================
    # Tab 3: 输入类 — QLineEdit / QTextEdit
    # ================================================================
    def tab_inputs(self) -> QWidget:
        """
        【知识点 03】输入控件 QLineEdit 与 QTextEdit

        QLineEdit — 单行输入:
          - 普通文本 / 密码模式 / 输入掩码 / 验证器
        QTextEdit — 多行富文本编辑
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # ---- QLineEdit: 普通输入 ----
        group1 = QGroupBox("QLineEdit — 普通输入框")
        v1 = QVBoxLayout(group1)

        edit_normal = QLineEdit()
        edit_normal.setPlaceholderText("输入普通文本...")
        edit_normal.setClearButtonEnabled(True)
        edit_normal.textChanged.connect(
            lambda t: label_echo1.setText(f"实时回显: {t}")
        )
        v1.addWidget(edit_normal)

        label_echo1 = QLabel("实时回显: ")
        label_echo1.setStyleSheet("color: #666;")
        v1.addWidget(label_echo1)
        layout.addWidget(group1)

        # ---- QLineEdit: 密码模式 ----
        group2 = QGroupBox("QLineEdit — 密码模式")
        v2 = QVBoxLayout(group2)

        edit_pwd = QLineEdit()
        edit_pwd.setPlaceholderText("输入密码...")
        edit_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        # EchoMode 选项:
        #   Normal           — 正常显示字符
        #   NoEcho           — 连圆点都不显示（如 Linux sudo）
        #   Password         — 显示圆点
        #   PasswordEchoOnEdit — 输入时显示字符，失去焦点变圆点
        v2.addWidget(edit_pwd)
        layout.addWidget(group2)

        # ---- QLineEdit: 输入掩码 ----
        group3 = QGroupBox("QLineEdit — 输入掩码 (Input Mask)")
        v3 = QVBoxLayout(group3)

        # 手机号掩码
        edit_phone = QLineEdit()
        edit_phone.setPlaceholderText("手机号: 000-0000-0000")
        edit_phone.setInputMask("000-0000-0000;_")
        # 掩码规则:
        #   0 — 必须输入数字
        #   9 — 可选数字
        #   A — 必须输入字母或数字
        #   ;_ — 空白位显示下划线
        v3.addWidget(QLabel("手机号格式 (掩码: 000-0000-0000):"))
        v3.addWidget(edit_phone)

        # 日期掩码
        edit_date = QLineEdit()
        edit_date.setPlaceholderText("YYYY-MM-DD")
        edit_date.setInputMask("0000-00-00")
        v3.addWidget(QLabel("日期格式 (掩码: 0000-00-00):"))
        v3.addWidget(edit_date)
        layout.addWidget(group3)

        # ---- QLineEdit: 验证器 ----
        group4 = QGroupBox("QLineEdit — 验证器 (Validator)")
        v4 = QVBoxLayout(group4)

        # 整数验证器
        edit_int = QLineEdit()
        edit_int.setPlaceholderText("仅允许 1-100 的整数")
        int_validator = QIntValidator(1, 100, edit_int)
        edit_int.setValidator(int_validator)
        v4.addWidget(QLabel("整数范围 [1, 100]:"))
        v4.addWidget(edit_int)

        # 浮点验证器
        edit_float = QLineEdit()
        edit_float.setPlaceholderText("仅允许 0.0 - 99.99 的浮点数")
        double_validator = QDoubleValidator(0.0, 99.99, 2, edit_float)
        # QDoubleValidator(bottom, top, decimals, parent)
        edit_float.setValidator(double_validator)
        v4.addWidget(QLabel("浮点数范围 [0.00, 99.99] (2位小数):"))
        v4.addWidget(edit_float)

        # 正则验证器（邮箱格式）
        edit_email = QLineEdit()
        edit_email.setPlaceholderText("仅允许邮箱格式")
        email_regex = QRegularExpression(
            r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        )
        email_validator = QRegularExpressionValidator(email_regex, edit_email)
        edit_email.setValidator(email_validator)
        v4.addWidget(QLabel("邮箱格式 (正则验证):"))
        v4.addWidget(edit_email)
        layout.addWidget(group4)

        # ---- QTextEdit: 富文本编辑器 ----
        group5 = QGroupBox("QTextEdit — 多行富文本编辑器")
        v5 = QVBoxLayout(group5)

        text_edit = QTextEdit()
        text_edit.setPlaceholderText("在这里输入多行文本...\n支持富文本格式。")
        text_edit.setMinimumHeight(120)
        # 设置初始 HTML 内容
        text_edit.setHtml(
            "<h3>QTextEdit 功能:</h3>"
            "<ul>"
            "<li>✅ 多行文本输入</li>"
            "<li>✅ <b>粗体</b> <i>斜体</i> <u>下划线</u></li>"
            "<li>✅ 撤销/重做 (Ctrl+Z / Ctrl+Y)</li>"
            "<li>✅ 拖放文本</li>"
            "</ul>"
        )
        v5.addWidget(text_edit)
        layout.addWidget(group5)

        return page

    # ================================================================
    # Tab 4: 选择类 — CheckBox/RadioButton/ComboBox
    # ================================================================
    def tab_selectors(self) -> QWidget:
        """
        【知识点 04】选择控件

        QCheckBox — 复选框（支持三态）
        QRadioButton — 单选按钮（需要 QButtonGroup 互斥）
        QComboBox — 下拉组合框（可选/可编辑）
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # ---- QCheckBox: 复选框 ----
        group1 = QGroupBox("QCheckBox — 复选框")
        v1 = QVBoxLayout(group1)

        # 普通复选框
        cb1 = QCheckBox("普通复选框")
        v1.addWidget(cb1)

        # 默认选中复选框
        cb2 = QCheckBox("默认选中")
        cb2.setChecked(True)
        v1.addWidget(cb2)

        # 三态复选框
        cb3 = QCheckBox("三态复选框（全选/部分选中/未选）")
        cb3.setTristate(True)
        # 三态: Qt.CheckState.Unchecked → Qt.CheckState.PartiallyChecked → Qt.CheckState.Checked
        cb3.setCheckState(Qt.CheckState.PartiallyChecked)  # 初始为半选状态
        cb3.stateChanged.connect(
            lambda state: self._show_msg(
                f"三态复选框状态: {['未选', '半选', '选中'][state]}"
            )
        )
        v1.addWidget(cb3)

        # 显示复选框状态的按钮
        btn_show = QPushButton("查看选中状态")
        btn_show.clicked.connect(
            lambda: self._show_msg(
                f"cb1={cb1.isChecked()}, cb2={cb2.isChecked()}, "
                f"cb3={cb3.checkState()}"
            )
        )
        v1.addWidget(btn_show)
        layout.addWidget(group1)

        # ---- QRadioButton: 单选按钮 ----
        group2 = QGroupBox("QRadioButton — 单选按钮组")
        v2 = QVBoxLayout(group2)

        # QButtonGroup 让多个 QRadioButton 互斥
        # （放在同一个父容器中也可以互斥，但 QButtonGroup 更明确且能发信号）
        radio_group = QButtonGroup(group2)

        options = ["Python", "JavaScript", "Rust", "Go", "C++"]
        self.radio_buttons = []

        h_radio = QHBoxLayout()
        for opt in options:
            rb = QRadioButton(opt)
            radio_group.addButton(rb)
            self.radio_buttons.append(rb)
            h_radio.addWidget(rb)

        self.radio_buttons[0].setChecked(True)  # 默认选中第一个
        v2.addLayout(h_radio)

        # 显示选中项
        self.label_radio_selection = QLabel(f"当前选中: {options[0]}")
        v2.addWidget(self.label_radio_selection)

        radio_group.buttonClicked.connect(
            lambda btn: self.label_radio_selection.setText(f"当前选中: {btn.text()}")
        )
        layout.addWidget(group2)

        # ---- QComboBox: 下拉组合框 ----
        group3 = QGroupBox("QComboBox — 下拉组合框")
        v3 = QVBoxLayout(group3)

        # 普通下拉框
        combo1 = QComboBox()
        combo1.addItems(["选项 A", "选项 B", "选项 C", "选项 D"])
        combo1.setCurrentIndex(0)
        combo1.currentTextChanged.connect(
            lambda t: self._show_msg(f"下拉框选中: {t}")
        )
        v3.addWidget(QLabel("普通下拉框:"))
        v3.addWidget(combo1)

        # 可编辑下拉框
        combo2 = QComboBox()
        combo2.setEditable(True)  # 允许用户手动输入
        combo2.addItems(["中国", "美国", "日本", "韩国"])
        combo2.setPlaceholderText("选择或输入国家...")
        combo2.setCurrentText("")
        v3.addWidget(QLabel("可编辑下拉框 (setEditable=True):"))
        v3.addWidget(combo2)

        # 带图标的下拉框
        combo3 = QComboBox()
        for i in range(3):
            combo3.addItem(f"图标选项 {i + 1}")
        v3.addWidget(QLabel("带图标下拉框:"))
        v3.addWidget(combo3)

        layout.addWidget(group3)
        layout.addStretch()
        return page

    # ================================================================
    # Tab 5: 数值类 — SpinBox / Slider / Dial / ProgressBar
    # ================================================================
    def tab_numbers(self) -> QWidget:
        """
        【知识点 05】数值输入与反馈控件

        QSpinBox / QDoubleSpinBox — 整数/浮点步进器
        QSlider — 滑动条
        QDial — 旋钮
        QProgressBar — 进度条

        重点演示控件间的信号联动。
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # ---- QSpinBox / QDoubleSpinBox ----
        group1 = QGroupBox("QSpinBox / QDoubleSpinBox — 步进器")
        grid1 = QGridLayout(group1)

        # 整数步进器
        spin_int = QSpinBox()
        spin_int.setRange(0, 100)       # 范围
        spin_int.setValue(50)           # 初始值
        spin_int.setSingleStep(5)       # 步长（按上下箭头增减）
        spin_int.setSuffix(" 岁")       # 后缀
        spin_int.setPrefix("年龄: ")     # 前缀
        spin_int.valueChanged.connect(
            lambda v: label_int.setText(f"年龄: {v} 岁")
        )
        label_int = QLabel("年龄: 50 岁")
        grid1.addWidget(QLabel("QSpinBox:"), 0, 0)
        grid1.addWidget(spin_int, 0, 1)
        grid1.addWidget(label_int, 0, 2)

        # 浮点步进器
        spin_double = QDoubleSpinBox()
        spin_double.setRange(0.0, 100.0)
        spin_double.setValue(3.14)
        spin_double.setSingleStep(0.01)
        spin_double.setDecimals(2)       # 小数位数
        spin_double.setSuffix(" m")
        spin_double.valueChanged.connect(
            lambda v: label_double.setText(f"长度: {v:.2f} m")
        )
        label_double = QLabel("长度: 3.14 m")
        grid1.addWidget(QLabel("QDoubleSpinBox:"), 1, 0)
        grid1.addWidget(spin_double, 1, 1)
        grid1.addWidget(label_double, 1, 2)

        layout.addWidget(group1)

        # ---- QSlider ----
        group2 = QGroupBox("QSlider — 滑动条")
        v2 = QVBoxLayout(group2)

        # 水平滑动条
        slider_h = QSlider(Qt.Orientation.Horizontal)
        slider_h.setRange(0, 100)
        slider_h.setValue(50)
        slider_h.setTickPosition(QSlider.TickPosition.TicksBelow)  # 刻度位置
        slider_h.setTickInterval(10)  # 刻度间隔
        slider_h.valueChanged.connect(
            lambda v: label_slider.setText(f"当前值: {v}")
        )
        label_slider = QLabel("当前值: 50")
        v2.addWidget(QLabel("水平 QSlider (刻度在下方):"))
        v2.addWidget(slider_h)
        v2.addWidget(label_slider)

        # 垂直滑动条
        h_slider_row = QHBoxLayout()
        slider_v = QSlider(Qt.Orientation.Vertical)
        slider_v.setRange(0, 100)
        slider_v.setValue(30)
        slider_v.setTickPosition(QSlider.TickPosition.TicksLeft)
        slider_v.setTickInterval(20)
        h_slider_row.addWidget(QLabel("垂直:"))
        h_slider_row.addWidget(slider_v)
        h_slider_row.addStretch()
        v2.addLayout(h_slider_row)
        layout.addWidget(group2)

        # ---- QDial ----
        group3 = QGroupBox("QDial — 旋钮")
        v3 = QVBoxLayout(group3)

        dial = QDial()
        dial.setRange(0, 100)
        dial.setValue(30)
        dial.setNotchesVisible(True)   # 显示刻度缺口
        dial.setWrapping(False)        # False: 不循环; True: 到头后循环
        dial.valueChanged.connect(
            lambda v: label_dial.setText(f"旋钮值: {v}")
        )
        label_dial = QLabel("旋钮值: 30")
        # 让旋钮居中
        h_dial = QHBoxLayout()
        h_dial.addStretch()
        h_dial.addWidget(dial)
        h_dial.addStretch()
        v3.addLayout(h_dial)
        v3.addWidget(label_dial)
        layout.addWidget(group3)

        # ---- QProgressBar ----
        group4 = QGroupBox("QProgressBar — 进度条")
        v4 = QVBoxLayout(group4)

        # 普通进度条
        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(60)
        progress.setTextVisible(True)  # 显示百分比文字
        progress.setFormat("正在加载... %p%")  # %p = 百分比, %v = 当前值, %m = 最大值
        v4.addWidget(QLabel("标准进度条 (setFormat 自定义文字):"))
        v4.addWidget(progress)

        # 动画演示进度条
        progress_anim = QProgressBar()
        progress_anim.setRange(0, 100)
        progress_anim.setValue(0)
        progress_anim.setStyleSheet("""
            QProgressBar::chunk {
                background-color: #4caf50;
                border-radius: 4px;
            }
        """)
        v4.addWidget(QLabel("动画进度条 (点击按钮启动):"))
        v4.addWidget(progress_anim)

        btn_start = QPushButton("▶ 开始加载（自动步进）")
        # 使用 QTimer 模拟进度
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(
            lambda: self._advance_progress(progress_anim)
        )
        btn_start.clicked.connect(lambda: self._start_progress(progress_anim))
        v4.addWidget(btn_start)

        layout.addWidget(group4)

        # ---- 联动演示: Slider ↔ SpinBox ↔ ProgressBar ----
        group5 = QGroupBox("联动演示: Slider ↔ SpinBox ↔ ProgressBar")
        v5 = QVBoxLayout(group5)

        # 三个控件绑定到同一个值
        linked_spin = QSpinBox()
        linked_spin.setRange(0, 100)
        linked_spin.setValue(50)

        linked_slider = QSlider(Qt.Orientation.Horizontal)
        linked_slider.setRange(0, 100)
        linked_slider.setValue(50)

        linked_progress = QProgressBar()
        linked_progress.setRange(0, 100)
        linked_progress.setValue(50)

        # 信号联动: 任一控件值变化，同步更新其他两个
        linked_spin.valueChanged.connect(linked_slider.setValue)
        linked_spin.valueChanged.connect(linked_progress.setValue)
        linked_slider.valueChanged.connect(linked_spin.setValue)
        # 注意: ProgressBar 的 valueChanged 也连上以实现三向同步
        # 但这里只演示 SpinBox ↔ Slider 双向联动，
        # ProgressBar 作为纯反馈显示

        v5.addWidget(linked_spin)
        v5.addWidget(linked_slider)
        v5.addWidget(linked_progress)
        layout.addWidget(group5)

        layout.addStretch()
        return page

    # ================================================================
    # 辅助方法
    # ================================================================
    def _show_msg(self, msg: str):
        """在状态栏显示消息（简单反馈方式）"""
        self.statusBar().showMessage(msg, 3000)  # 显示 3 秒

    def _start_progress(self, bar: QProgressBar):
        """启动进度条动画"""
        bar.setValue(0)
        # 保存进度条引用以便 timeout 回调使用
        self._anim_bar = bar
        self.progress_timer.start(50)  # 每 50ms 触发一次

    def _advance_progress(self, bar: QProgressBar):
        """推进进度条（由 QTimer 调用）"""
        val = bar.value() + 1
        bar.setValue(val)
        if val >= 100:
            self.progress_timer.stop()
            self._show_msg("加载完成! ✅")


def center_window(window: QMainWindow):
    """将窗口居中显示"""
    screen = window.screen() if window.screen() else QApplication.primaryScreen()
    rect = screen.availableGeometry()
    window.move(
        rect.center().x() - window.width() // 2,
        rect.center().y() - window.height() // 2,
    )


def main():
    """主函数"""
    app = QApplication(sys.argv)
    QApplication.setStyle("Fusion")

    # 全局样式微调
    app.setStyleSheet("""
        QGroupBox {
            font-weight: bold;
            font-size: 13px;
            border: 1px solid #ccc;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 16px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 4px;
            color: #333;
        }
    """)

    window = WidgetGallery()
    center_window(window)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
