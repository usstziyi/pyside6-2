#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 01: PySide6 入门 —— Hello World 与基础概念

本文件涵盖:
  1. QApplication 的创建与事件循环
  2. QWidget 窗口基本属性（标题、大小、位置）
  3. 窗口居中显示技巧
  4. 应用程序图标与样式设置
  5. 基础控件展示（QLabel、QPushButton、QLineEdit）
  6. QVBoxLayout 垂直布局

每个知识点封装为独立函数，在 main() 中按序调用。
"""

import sys
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QVBoxLayout,
)
from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QFont, QIcon, QScreen


def demo_create_app():
    """
    【知识点 01】QApplication 的创建与事件循环

    QApplication 是所有 Qt 应用的入口。
    - 它管理 GUI 线程的控制流和事件分发
    - 每个 Qt 程序有且仅有一个 QApplication 实例
    - sys.argv 允许从命令行传入参数（如 --style=fusion 切换样式）
    """
    print(">>> 正在创建 QApplication 实例...")

    # 创建应用对象 —— 这是整个 Qt 世界的"心脏"
    app = QApplication(sys.argv)

    # exec() 进入事件循环，程序开始等待用户交互
    # 窗口关闭时 exec() 返回，程序退出
    print("    如果 exec() 被调用，窗口将进入循环（此处仅演示创建，未进入循环）")

    return app


def demo_window_basic():
    """
    【知识点 02】QWidget 窗口基本属性

    QWidget 是所有界面控件的基类，也是一个空白窗口。
    通过设置标题、大小、位置来控制窗口外观。
    """
    # 创建一个空白窗口
    window = QWidget()

    # ----- 标题 -----
    window.setWindowTitle("Unit 01: PySide6 入门 —— 窗口基本属性")
    # Qt 中窗口标题会显示在标题栏上

    # ----- 大小 -----
    window.resize(600, 400)
    # resize(width, height) 设置窗口的客户区大小
    # 注意：不包括标题栏和边框！

    # ----- 最小/最大尺寸约束 -----
    window.setMinimumSize(300, 200)  # 用户不能把窗口缩得比这更小
    window.setMaximumSize(1200, 800)  # 用户不能把窗口拉得比这更大

    # ----- 位置 -----
    window.move(100, 100)
    # move(x, y) 设置窗口左上角在屏幕上的坐标
    # 屏幕坐标系：原点 (0,0) 在屏幕左上角，x 向右，y 向下

    print(f"    窗口大小: {window.width()}x{window.height()}")
    print(f"    窗口位置: ({window.x()}, {window.y()})")

    return window


def center_window(window: QWidget):
    """
    【知识点 03】窗口居中显示

    利用 QScreen 获取屏幕尺寸，计算窗口居中坐标。
    这是一个很实用的技巧，几乎所有桌面应用都会用。
    """
    # 获取当前窗口所在屏幕的几何信息
    screen: QScreen = window.screen() if window.screen() else QApplication.primaryScreen()
    screen_rect: QRect = screen.availableGeometry()
    # availableGeometry() 返回去掉任务栏/Dock 后可用区域

    # 计算居中位置
    center_x = screen_rect.center().x() - window.width() // 2
    center_y = screen_rect.center().y() - window.height() // 2

    window.move(center_x, center_y)
    print(f"    窗口已居中: ({center_x}, {center_y})")


def demo_app_style():
    """
    【知识点 04】设置应用程序样式

    Qt 提供多种内置样式："Fusion"、"Windows"、"macOS"、"WindowsVista" 等。
    Fusion 风格跨平台一致，适合做教程。
    也可以通过 setStyleSheet() 自定义 CSS 样式。
    """
    # 设置全局样式为 Fusion（跨平台统一风格）
    QApplication.setStyle("Fusion")
    print("    全局样式已设置为: Fusion")

    # 也可以通过 setStyleSheet 微调控件外观（类似 CSS）
    # 这里给所有 QPushButton 定义全局默认样式
    QApplication.instance().setStyleSheet("""
        QPushButton {
            background-color: #4a90d9;
            color: white;
            border-radius: 4px;
            padding: 6px 16px;
            font-size: 14px;
        }
        QPushButton:hover {
            background-color: #357abd;
        }
        QPushButton:pressed {
            background-color: #2a5f9e;
        }
        QLineEdit {
            border: 1px solid #ccc;
            border-radius: 4px;
            padding: 4px 8px;
            font-size: 14px;
        }
        QLineEdit:focus {
            border-color: #4a90d9;
        }
    """)


def build_ui(window: QWidget):
    """
    【知识点 05】基础控件展示 + QVBoxLayout 垂直布局

    QVBoxLayout 将子控件从上到下依次排列。
    这里展示 5 个最常用的基础控件:
      - QLabel: 文本/标题标签
      - QLineEdit: 单行文本输入框
      - QPushButton: 按钮
    """
    # ----- 创建垂直布局 -----
    layout = QVBoxLayout(window)
    # layout 的父对象是 window，window 关闭时 layout 自动销毁
    # 这是 Qt 的"对象树"内存管理机制

    # 设置布局的间距和内边距
    layout.setSpacing(12)  # 控件之间的间距（像素）
    layout.setContentsMargins(24, 24, 24, 24)  # 布局四周边距: 左上右下

    # ----- 控件 1: QLabel 标签 -----
    label_title = QLabel("🎓 PySide6 课程 — 从这里开始")
    # 设置字体
    title_font = QFont()
    title_font.setPointSize(18)  # 字体大小
    title_font.setBold(True)     # 加粗
    label_title.setFont(title_font)
    # 设置对齐方式: 水平居中 + 垂直居中
    label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(label_title)

    # ----- 控件 2: QLabel 副标题 -----
    label_subtitle = QLabel(
        "PySide6 是 Qt for Python 的官方绑定，"
        "继承自 PySide2，提供完整的 Qt 6.x API"
    )
    label_subtitle.setWordWrap(True)  # 允许文字自动换行
    label_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label_subtitle.setStyleSheet("color: #666; font-size: 13px;")
    layout.addWidget(label_subtitle)

    # ----- 分隔线（用空 Label 模拟）-----
    separator = QLabel()
    separator.setFixedHeight(16)
    layout.addWidget(separator)

    # ----- 控件 3: QLabel 输入提示 -----
    label_prompt = QLabel("请输入你的名字：")
    label_prompt.setStyleSheet("font-weight: bold;")
    layout.addWidget(label_prompt)

    # ----- 控件 4: QLineEdit 单行输入框 -----
    line_edit = QLineEdit()
    line_edit.setPlaceholderText("在这里输入...")
    # placeholderText 是用户未输入时显示的灰色提示文字
    line_edit.setClearButtonEnabled(True)  # 右侧出现一键清除按钮
    line_edit.setMaxLength(50)  # 限制最大输入长度
    # 把 line_edit 保存到 window 属性上，方便外部访问
    window.line_edit = line_edit
    layout.addWidget(line_edit)

    # ----- 控件 5: QLabel 结果展示 -----
    label_result = QLabel("👆 输入后点击下方按钮")
    label_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label_result.setStyleSheet("""
        font-size: 16px;
        color: #333;
        padding: 12px;
        background-color: #f5f5f5;
        border-radius: 6px;
    """)
    window.label_result = label_result
    layout.addWidget(label_result)

    # ----- 控件 6: QPushButton 按钮 -----
    button_greet = QPushButton("打招呼")
    button_greet.setCursor(Qt.CursorShape.PointingHandCursor)  # 鼠标悬停变手型
    # 点击按钮时，读取输入框内容并显示到结果标签
    button_greet.clicked.connect(
        lambda: greet_user(window.line_edit.text(), window.label_result)
    )
    layout.addWidget(button_greet)

    # ----- 控件 7: QPushButton 清除按钮 -----
    button_clear = QPushButton("清除")
    button_clear.setCursor(Qt.CursorShape.PointingHandCursor)
    button_clear.clicked.connect(
        lambda: (
            window.line_edit.clear(),
            window.label_result.setText("👆 输入后点击下方按钮"),
        )
    )
    layout.addWidget(button_clear)

    # ----- 添加弹性空间，把控件推到顶部 -----
    layout.addStretch()
    # addStretch() 在布局末尾添加"弹性海绵"，
    # 它会吸收所有多余空间，使上面的控件紧贴顶部


def greet_user(name: str, label: QLabel):
    """处理按钮点击：拼接问候语并更新标签文字"""
    # strip() 去除首尾空格
    display_name = name.strip() if name.strip() else "神秘人"
    label.setText(f"你好，{display_name}！🎉 欢迎学习 PySide6！")


def main():
    """主函数：按顺序演示各个知识点"""

    # ---- 01. 创建 QApplication ----
    app = demo_create_app()

    # ---- 02. 设置样式 ----
    demo_app_style()

    # ---- 03. 创建窗口并设置基本属性 ----
    window = demo_window_basic()

    # ---- 04. 构建界面布局 ----
    build_ui(window)

    # ---- 05. 窗口居中 ----
    center_window(window)

    # ---- 06. 显示窗口 ----
    window.show()

    # ---- 07. 进入事件循环 ----
    # exec() 会阻塞在这里，直到最后一个窗口关闭
    # 返回值作为程序退出码
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
