# PySide6 + QSS 系统学习计划 🎯

基于 [PySide6 官方文档](https://doc.qt.io/qtforpython-6/) 和 [Qt Style Sheets Reference](https://doc.qt.io/qt-6/stylesheet-reference.html) 设计的渐进式学习课程。

## 课程结构

| Unit | 主题 | 核心知识点 |
|------|------|-----------|
| 01 | Hello World | QApplication, QWidget, 事件循环 |
| 02 | 布局管理 | QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout |
| 03 | 基础控件 | QPushButton, QLabel, QLineEdit, QCheckBox, QComboBox |
| 04 | 信号与槽 | connect() 机制, lambda, 自定义信号, 信号映射 |
| 05 | QSS 基础语法 | 选择器, 盒模型, 颜色, 字体, 边框, 背景 |
| 06 | QSS 伪状态与子控件 | :hover, :pressed, ::drop-down, ::indicator 等 |
| 07 | 高级控件 QSS | QTableWidget, QTabWidget, QScrollBar, QProgressBar |
| 08 | Model/View 框架 | QTableView, QAbstractTableModel, QListView |
| 09 | 对话框与主窗口 | QMainWindow, QDialog, QMenuBar, QToolBar, QStatusBar |
| 10 | 绘图与自定义控件 | QPainter, paintEvent, 自定义 QSS 属性 |
| 11 | 线程与并发 | QThread, QThreadPool, 信号跨线程通信 |
| 12 | 实战项目 | 任务管理桌面应用（综合演练） |

## 学习方法

1. **按顺序学习**：每个 Unit 都是后续的基础
2. **阅读注释**：代码中有详细的中文注释解释每个知识点
3. **动手修改**：运行代码后，尝试修改参数观察效果变化
4. **QSS 调试**：修改 QSS 属性值，观察界面变化来加深理解

## 环境依赖

```bash
# Python 3.9+ 推荐
pip install PySide6>=6.5.0
```

### 依赖列表

| 包名 | 版本要求 | 用途 |
|------|---------|------|
| PySide6 | >=6.5.0 | Qt for Python 框架 |
| (标准库) | — | sys, os, json, datetime, random, sqlite3 |

> **无需安装额外依赖**。所有 Unit 仅依赖 PySide6 和 Python 标准库。

### 安装步骤

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安装 PySide6
pip install PySide6
```

### 运行方式

```bash
# 在每个 Unit 目录下运行
cd unit01_hello_world
python main.py

# 实战项目
cd unit12_task_manager
python main.py
```

## 参考资源

- [PySide6 官方文档](https://doc.qt.io/qtforpython-6/)
- [Qt Style Sheets Reference](https://doc.qt.io/qt-6/stylesheet-reference.html)
- [Qt Style Sheets Examples](https://doc.qt.io/qt-6/stylesheet-examples.html)
- [PySide6 示例仓库](https://code.qt.io/cgit/pyside/pyside-setup.git/)
- [Qt for Python Wiki](https://wiki.qt.io/Qt_for_Python)

## QSS 速查表

### 选择器类型

```css
/* 类型选择器 */
QPushButton { color: red; }

/* 类选择器（匹配自身及子类） */
.QPushButton { color: red; }

/* ID 选择器 */
QPushButton#okButton { color: red; }

/* 属性选择器 */
QPushButton[flat="false"] { color: red; }

/* 后代选择器 */
QDialog QPushButton { color: red; }

/* 子选择器 */
QDialog > QPushButton { color: red; }
```

### 伪状态

```css
QPushButton:hover { background: lightblue; }
QPushButton:pressed { background: darkblue; }
QPushButton:checked { border: 2px solid green; }
QPushButton:disabled { color: gray; }
QPushButton:focus { outline: 1px solid blue; }
```

### 盒模型

```
+---------------------------+
|        margin             |
|  +---------------------+  |
|  |      border         |  |
|  |  +---------------+  |  |
|  |  |   padding     |  |  |
|  |  | +-----------+ |  |  |
|  |  | |  content  | |  |  |
|  |  | +-----------+ |  |  |
|  |  +---------------+  |  |
|  +---------------------+  |
+---------------------------+
```

---

> 各 Unit 的详细代码和注释请进入对应目录查看。每个 Unit 的 `main.py` 可以直接运行。
