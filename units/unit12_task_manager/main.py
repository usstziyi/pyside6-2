#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
Unit 12: 实战项目 — 任务管理桌面应用 (入口文件)
===============================================================================

这是一个完整的、可实际使用的任务管理应用。
按模块化设计拆分文件，清晰分离数据层、视图层和控件层。

项目结构：
    unit12_task_manager/
    ├── main.py                    # 入口文件（本文件）
    └── task_manager/
        ├── models/               # 数据层
        │   ├── database.py       # SQLite 数据库操作
        │   └── task_model.py     # 任务数据模型 (QAbstractTableModel)
        ├── views/                # 视图层
        │   ├── main_window.py    # 主窗口 (QMainWindow)
        │   ├── task_list_view.py # 任务列表视图
        │   ├── task_detail_view.py # 任务详情面板
        │   └── task_dialog.py    # 添加/编辑任务对话框
        ├── widgets/              # 自定义控件
        │   ├── sidebar.py        # 侧边栏（分类筛选）
        │   ├── search_bar.py     # 搜索栏
        │   └── statistics_panel.py # 统计面板（图表）
        └── styles/
            └── theme.py          # QSS 主题定义（亮色/暗色）

运行方式：
    python main.py

作者：PySide6 QSS 课程
===============================================================================
"""

import sys
import os

# 确保模块路径正确（支持直接运行和包导入）
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from task_manager.views.main_window import TaskManagerWindow


def main():
    """
    应用程序入口。

    流程：
    1. 创建 QApplication 实例
    2. 创建主窗口
    3. 显示并进入事件循环
    """
    app = QApplication(sys.argv)

    # 设置应用程序元信息
    app.setApplicationName("任务管理器")
    app.setOrganizationName("PySide6-Course")
    app.setApplicationVersion("1.0.0")

    # 可选：强制 Fusion 样式（跨平台统一外观，不影响 QSS）
    # app.setStyle("Fusion")

    # 创建并显示主窗口
    window = TaskManagerWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
