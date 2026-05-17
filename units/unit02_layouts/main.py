#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 02: 布局管理专题

本文件涵盖 PySide6 五大核心布局:
  1. QVBoxLayout   — 垂直布局（控件纵向排列）
  2. QHBoxLayout   — 水平布局（控件横向排列）
  3. QGridLayout   — 网格布局（行列精确放置）
  4. QFormLayout   — 表单布局（标签-字段配对）
  5. QSplitter     — 可拖拽分割面板

进阶用法:
  - QGroupBox 将布局分组并添加标题边框
  - stretch（弹性空间）、spacing（间距）、alignment（对齐）
  - addStretch / setStretchFactor 精调比例

布局的核心优势: 当窗口尺寸变化时，布局会自动重新计算控件位置和大小。
"""

import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFormLayout,
    QGroupBox,
    QSplitter,
    QPushButton,
    QLabel,
    QLineEdit,
    QComboBox,
    QCheckBox,
    QTextEdit,
)
from PySide6.QtCore import Qt


class LayoutDemoWindow(QMainWindow):
    """布局演示主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 02: 布局管理专题")
        self.resize(900, 650)

        # ---- 整体结构: 使用 QSplitter 垂直分割 ----
        # QSplitter 允许用户拖拽分割条调整子面板大小
        main_splitter = QSplitter(Qt.Orientation.Vertical)
        self.setCentralWidget(main_splitter)

        # 上半部分: QVBoxLayout + QHBoxLayout
        top_panel = self.create_top_panel()
        main_splitter.addWidget(top_panel)

        # 下半部分: QGridLayout + QFormLayout（水平排列）
        bottom_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.addWidget(bottom_splitter)

        # 设置上下初始比例: 上半 45%, 下半 55%
        main_splitter.setStretchFactor(0, 45)
        main_splitter.setStretchFactor(1, 55)

        # 下半左: QGridLayout 计算器键盘样式
        grid_panel = self.create_grid_panel()
        bottom_splitter.addWidget(grid_panel)

        # 下半右: QFormLayout 表单样式
        form_panel = self.create_form_panel()
        bottom_splitter.addWidget(form_panel)

    # ================================================================
    # 上半部分: QVBoxLayout 垂直布局 + QHBoxLayout 水平布局
    # ================================================================
    def create_top_panel(self) -> QWidget:
        """
        【知识点 01】QVBoxLayout 与 QHBoxLayout 的嵌套使用

        QVBoxLayout: 控件从上到下依次排列
        QHBoxLayout: 控件从左到右依次排列
        嵌套使用可以构建复杂的布局层次
        """
        # 用 QGroupBox 给布局加标题边框
        group = QGroupBox("QVBoxLayout 垂直布局 + QHBoxLayout 水平布局")

        # ----- 外层: 垂直布局 -----
        vbox = QVBoxLayout(group)
        vbox.setSpacing(10)  # 控件间距
        vbox.setContentsMargins(12, 20, 12, 12)

        # --- 第一行: 水平布局（按钮组 1）---
        row1_label = QLabel("水平排列的按钮组：")
        row1_label.setStyleSheet("font-weight: bold; margin-top: 4px;")
        vbox.addWidget(row1_label)

        hbox1 = QHBoxLayout()
        # spacing 控制子控件间距
        hbox1.setSpacing(8)

        for i in range(1, 6):
            btn = QPushButton(f"按钮 {i}")
            hbox1.addWidget(btn)

        # addStretch 在布局末尾加弹性空间，把按钮推到左端
        hbox1.addStretch()
        vbox.addLayout(hbox1)  # 注意: 用 addLayout 嵌套子布局

        # --- 第二行: 水平布局（按钮组 2 + stretch 演示）---
        row2_label = QLabel("stretch 拉伸比例演示（1:2:3）：")
        row2_label.setStyleSheet("font-weight: bold; margin-top: 8px;")
        vbox.addWidget(row2_label)

        hbox2 = QHBoxLayout()
        hbox2.setSpacing(8)

        btn_a = QPushButton("Stretch=1")
        btn_b = QPushButton("Stretch=2")
        btn_c = QPushButton("Stretch=3")

        hbox2.addWidget(btn_a, stretch=1)
        hbox2.addWidget(btn_b, stretch=2)
        hbox2.addWidget(btn_c, stretch=3)
        # stretch 参数越大，该控件在可用空间中的占比越大
        # 这里 1:2:3 表示窗口拉伸时，多余空间按比例分配

        vbox.addLayout(hbox2)

        # --- 第三行: 水平布局（对齐方式演示）---
        row3_label = QLabel("对齐方式演示（左 / 中 / 右）：")
        row3_label.setStyleSheet("font-weight: bold; margin-top: 8px;")
        vbox.addWidget(row3_label)

        hbox3 = QHBoxLayout()
        hbox3.setSpacing(8)

        btn_left = QPushButton("左对齐")
        btn_center = QPushButton("居中")
        btn_right = QPushButton("右对齐")

        # alignment 参数控制控件在其"单元格"中的位置
        hbox3.addWidget(btn_left, alignment=Qt.AlignmentFlag.AlignLeft)
        hbox3.addWidget(btn_center, alignment=Qt.AlignmentFlag.AlignCenter)
        hbox3.addWidget(btn_right, alignment=Qt.AlignmentFlag.AlignRight)

        vbox.addLayout(hbox3)

        # --- 底部说明 ---
        note = QLabel(
            "💡 提示: 拖拽中间的分割条可以调整上下区域大小。"
            "拉伸窗口宽度可以看到 stretch 比例效果。"
        )
        note.setStyleSheet("color: #888; font-size: 12px; margin-top: 8px;")
        note.setWordWrap(True)
        vbox.addWidget(note)

        return group

    # ================================================================
    # 下半左: QGridLayout 网格布局
    # ================================================================
    def create_grid_panel(self) -> QWidget:
        """
        【知识点 02】QGridLayout 网格布局

        将控件放置在 (row, column) 坐标上，类似 Excel 表格。
        可以指定 rowSpan / colSpan 实现跨行/跨列。
        这里展示一个计算器键盘的布局。
        """
        group = QGroupBox("QGridLayout 网格布局 — 计算器键盘样式")

        grid = QGridLayout(group)
        grid.setSpacing(6)
        grid.setContentsMargins(12, 20, 12, 12)

        # ----- 显示区（跨 4 列）-----
        display = QLineEdit("0")
        display.setReadOnly(True)
        display.setAlignment(Qt.AlignmentFlag.AlignRight)
        display.setStyleSheet("""
            font-size: 24px;
            padding: 8px;
            background: #fff;
            border: 2px solid #ddd;
            border-radius: 4px;
        """)
        # addWidget(widget, row, col, rowSpan, colSpan)
        grid.addWidget(display, 0, 0, 1, 4)  # 第 0 行，跨 4 列

        # ----- 按钮键盘 (4x4 网格) -----
        buttons = [
            ("C", 1, 0), ("±", 1, 1), ("%", 1, 2), ("÷", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("×", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("-", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("+", 4, 3),
        ]

        for text, row, col in buttons:
            btn = QPushButton(text)
            btn.setMinimumHeight(40)
            # 给运算符按钮特殊颜色
            if text in ("÷", "×", "-", "+", "=", "C"):
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f0a030;
                        color: white;
                        font-weight: bold;
                        font-size: 16px;
                    }
                    QPushButton:hover { background-color: #d89020; }
                """)
            grid.addWidget(btn, row, col)

        # 0 按钮跨 2 列
        btn_zero = QPushButton("0")
        btn_zero.setMinimumHeight(40)
        grid.addWidget(btn_zero, 5, 0, 1, 2)  # rowSpan=1, colSpan=2

        # 小数点
        btn_dot = QPushButton(".")
        btn_dot.setMinimumHeight(40)
        grid.addWidget(btn_dot, 5, 2)

        # 等号 — 跨 2 行
        btn_eq = QPushButton("=")
        btn_eq.setStyleSheet("""
            QPushButton {
                background-color: #f0a030;
                color: white;
                font-weight: bold;
                font-size: 18px;
            }
            QPushButton:hover { background-color: #d89020; }
        """)
        grid.addWidget(btn_eq, 4, 3, 2, 1)  # rowSpan=2, colSpan=1

        return group

    # ================================================================
    # 下半右: QFormLayout 表单布局
    # ================================================================
    def create_form_panel(self) -> QWidget:
        """
        【知识点 03】QFormLayout 表单布局

        专为"标签-字段"配对设计，自动处理对齐、换行等细节。
        常用于登录框、设置面板、数据录入。
        addRow(label, field) 一行搞定，非常简洁。
        """
        group = QGroupBox("QFormLayout 表单布局 — 用户注册")

        form = QFormLayout(group)
        form.setSpacing(12)
        form.setContentsMargins(16, 20, 16, 16)
        # setLabelAlignment 控制左列标签的对齐方式
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # ----- 用户名 -----
        edit_username = QLineEdit()
        edit_username.setPlaceholderText("请输入用户名 (4-16位)")
        form.addRow("用户名:", edit_username)

        # ----- 密码 -----
        edit_password = QLineEdit()
        edit_password.setPlaceholderText("请输入密码")
        edit_password.setEchoMode(QLineEdit.EchoMode.Password)  # 密码遮罩
        form.addRow("密码:", edit_password)

        # ----- 确认密码 -----
        edit_confirm = QLineEdit()
        edit_confirm.setPlaceholderText("请再次输入密码")
        edit_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("确认密码:", edit_confirm)

        # ----- 邮箱 -----
        edit_email = QLineEdit()
        edit_email.setPlaceholderText("example@mail.com")
        form.addRow("邮箱:", edit_email)

        # ----- 角色（下拉框）-----
        combo_role = QComboBox()
        combo_role.addItems(["普通用户", "管理员", "超级管理员"])
        form.addRow("角色:", combo_role)

        # ----- 同意协议（复选框）-----
        check_agree = QCheckBox("我已阅读并同意《用户协议》")
        form.addRow("", check_agree)  # 第一参数留空，复选框占满一整行

        # ----- 注册按钮 -----
        btn_register = QPushButton("注  册")
        btn_register.setMinimumHeight(40)
        btn_register.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #43a047; }
        """)
        form.addRow("", btn_register)

        # ----- 提示 -----
        tip = QLabel(
            "💡 QFormLayout 自动对齐标签和输入框，"
            "窗口变宽时输入框也会自适应拉伸。"
        )
        tip.setStyleSheet("color: #888; font-size: 12px; padding-top: 8px;")
        tip.setWordWrap(True)
        form.addRow("", tip)

        return group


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
    # 创建应用
    app = QApplication(sys.argv)
    QApplication.setStyle("Fusion")

    # 设置全局样式微调
    app.setStyleSheet("""
        QGroupBox {
            font-weight: bold;
            font-size: 14px;
            border: 1px solid #ccc;
            border-radius: 6px;
            margin-top: 12px;
            padding-top: 16px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 6px;
        }
    """)

    # 创建并显示窗口
    window = LayoutDemoWindow()
    center_window(window)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
