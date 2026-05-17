#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 04: 信号与槽机制

信号与槽 (Signals & Slots) 是 Qt 的核心通信机制，实现对象间的松耦合交互。

本文件涵盖:
  1. connect() 连接内置信号
  2. lambda 传递参数
  3. 自定义信号 (pyqtSignal)
  4. 信号重载选择 (@Signal / [int] 索引)
  5. QButtonGroup 信号
  6. 控件间信号联动
  7. @Slot() 装饰器
  8. QSignalMapper 信号映射
  9. eventFilter 事件过滤器
  10. 综合示例: 交互式计数器应用
"""

import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QTabWidget,
    QPushButton,
    QLabel,
    QLineEdit,
    QSlider,
    QSpinBox,
    QComboBox,
    QCheckBox,
    QTextEdit,
    QProgressBar,
    QButtonGroup,
    QRadioButton,
    QMessageBox,
    QFrame,
)
from PySide6.QtCore import (
    Qt,
    Signal,
    Slot,
    QObject,
    QEvent,
    QSignalMapper,
)


# ================================================================
# 综合示例: 交互式计数器应用
# ================================================================
class CounterApp(QMainWindow):
    """
    综合示例: 交互式计数器

    知识涵盖:
      - 内置信号连接
      - lambda 传参
      - 自定义信号
      - @Slot 装饰器
      - 控件联动
      - 事件过滤器
    """

    # ---- 自定义信号 ----
    # pyqtSignal 的参数类型列表定义了发射 (emit) 时可以传递的数据类型
    value_changed = Signal(int)           # 值变化信号，携带新的计数值
    limit_reached = Signal(str)           # 到达限制信号，携带提示文字
    count_reset = Signal()                # 重置信号，无参数

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 04: 信号与槽 — 交互式计数器")
        self.resize(500, 400)

        self._count = 0
        self._min_val = 0
        self._max_val = 99

        self._build_ui()
        self._connect_signals()

    # -----------------------------------------------------------
    # 构建界面
    # -----------------------------------------------------------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        # --- 标题 ---
        title = QLabel("🔢 交互式计数器")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # --- 显示区 ---
        display_frame = QFrame()
        display_frame.setStyleSheet("""
            QFrame {
                background: #f0f4ff;
                border: 2px solid #4a90d9;
                border-radius: 12px;
            }
        """)
        disp_layout = QVBoxLayout(display_frame)

        self.label_count = QLabel("0")
        self.label_count.setStyleSheet(
            "font-size: 64px; font-weight: bold; color: #4a90d9;"
        )
        self.label_count.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disp_layout.addWidget(self.label_count)

        self.label_msg = QLabel("点击下方按钮开始计数")
        self.label_msg.setStyleSheet("color: #888; font-size: 13px;")
        self.label_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disp_layout.addWidget(self.label_msg)

        layout.addWidget(display_frame)

        # --- 进度条 ---
        self.progress = QProgressBar()
        self.progress.setRange(self._min_val, self._max_val)
        self.progress.setValue(self._count)
        self.progress.setTextVisible(True)
        self.progress.setFormat("%v / %m")
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #ddd;
                border-radius: 6px;
                text-align: center;
                height: 20px;
            }
            QProgressBar::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4a90d9, stop:1 #50c878
                );
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.progress)

        # --- 按钮区 ---
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.btn_dec = QPushButton("− 减少")
        self.btn_inc = QPushButton("+ 增加")
        self.btn_reset = QPushButton("⟳ 重置")

        for btn in (self.btn_dec, self.btn_inc, self.btn_reset):
            btn.setMinimumHeight(44)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_dec.setStyleSheet(
            "background:#ff6b6b; color:white; font-size:16px; border-radius:6px;"
        )
        self.btn_inc.setStyleSheet(
            "background:#4caf50; color:white; font-size:16px; border-radius:6px;"
        )
        self.btn_reset.setStyleSheet(
            "background:#ffa726; color:white; font-size:16px; border-radius:6px;"
        )

        btn_layout.addWidget(self.btn_dec)
        btn_layout.addWidget(self.btn_inc)
        btn_layout.addWidget(self.btn_reset)
        layout.addLayout(btn_layout)

        # --- 设置范围 ---
        range_layout = QHBoxLayout()
        range_layout.addWidget(QLabel("范围:"))
        self.spin_min = QSpinBox()
        self.spin_min.setRange(-999, 999)
        self.spin_min.setValue(self._min_val)
        range_layout.addWidget(self.spin_min)
        range_layout.addWidget(QLabel("—"))
        self.spin_max = QSpinBox()
        self.spin_max.setRange(-999, 999)
        self.spin_max.setValue(self._max_val)
        range_layout.addWidget(self.spin_max)
        range_layout.addWidget(QLabel("步长:"))
        self.spin_step = QSpinBox()
        self.spin_step.setRange(1, 100)
        self.spin_step.setValue(1)
        range_layout.addWidget(self.spin_step)
        layout.addLayout(range_layout)

        # --- 日志区 ---
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(120)
        self.log.setPlaceholderText("操作日志...")
        layout.addWidget(self.log)

        # 保存控件引用以便外部访问
        self._save_refs()

    def _save_refs(self):
        """保存需要额外引用的控件"""
        # 此处将需要事件过滤器处理的控件登记
        # label_count 和 label_msg 将被安装事件过滤器
        pass

    # -----------------------------------------------------------
    # 信号连接（核心知识点集中区）
    # -----------------------------------------------------------
    def _connect_signals(self):
        """
        【知识点 01-06】信号与槽的各种连接方式演示
        """

        # ---- 01. 内置信号直连 ----
        # 按钮的 clicked 信号是 PySide6 内置信号
        self.btn_inc.clicked.connect(self._increment)
        self.btn_dec.clicked.connect(self._decrement)
        self.btn_reset.clicked.connect(self._reset)

        # ---- 02. 使用 lambda 传递额外参数 ----
        # 当槽函数需要额外参数时，用 lambda 包装
        self.spin_min.valueChanged.connect(
            lambda v: self._update_range(v, self.spin_max.value())
        )
        self.spin_max.valueChanged.connect(
            lambda v: self._update_range(self.spin_min.value(), v)
        )

        # ---- 03. 自定义信号连接 ----
        # 将自定义信号连接到处理函数
        self.value_changed.connect(self._on_value_changed)
        self.limit_reached.connect(self._show_warning)
        self.count_reset.connect(lambda: self._log("计数器已重置"))

        # ---- 04. 控件间信号联动 ----
        # 一个控件的值变化直接触发另一个控件更新
        # 步进器的值变化 → 滑块跟随
        # （在控件联动区域有一个更完整的 spin ↔ slider 演示）

        # ---- 05. @Slot 装饰器方式 ----
        # _on_value_changed 用 @Slot 装饰（见下方定义）

    # -----------------------------------------------------------
    # 槽函数 — 业务逻辑
    # -----------------------------------------------------------

    def _increment(self):
        """增加计数"""
        step = self.spin_step.value()
        new_val = self._count + step
        if new_val > self._max_val:
            self.limit_reached.emit(f"已达到最大值 {self._max_val}")
            return
        self._count = new_val
        self.value_changed.emit(self._count)

    def _decrement(self):
        """减少计数"""
        step = self.spin_step.value()
        new_val = self._count - step
        if new_val < self._min_val:
            self.limit_reached.emit(f"已达到最小值 {self._min_val}")
            return
        self._count = new_val
        self.value_changed.emit(self._count)

    def _reset(self):
        """重置计数"""
        self._count = 0
        self.count_reset.emit()
        self.value_changed.emit(self._count)

    @Slot(int)
    def _on_value_changed(self, value: int):
        """
        【知识点 05】@Slot() 装饰器

        显式声明这是一个槽函数。在 PySide6 中 @Slot 主要用于:
          1. 类型安全 —— 明确参数类型
          2. 信号重载选择 —— 用 @Slot(type) 精确匹配重载版本
          3. 与 QML 交互 —— QML 调用 Python 函数时必须用 @Slot
        """
        self.label_count.setText(str(value))
        self.progress.setValue(value)

        # 数值颜色反馈
        if value > 0:
            self.label_count.setStyleSheet(
                "font-size: 64px; font-weight: bold; color: #4caf50;"
            )
        elif value < 0:
            self.label_count.setStyleSheet(
                "font-size: 64px; font-weight: bold; color: #ff6b6b;"
            )
        else:
            self.label_count.setStyleSheet(
                "font-size: 64px; font-weight: bold; color: #4a90d9;"
            )

    def _update_range(self, mn: int, mx: int):
        """更新范围并钳制当前值"""
        if mn >= mx:
            self._log("错误: 最小值必须小于最大值")
            return
        self._min_val = mn
        self._max_val = mx
        self.progress.setRange(mn, mx)
        # 钳制当前值到新范围
        self._count = max(mn, min(mx, self._count))
        self.value_changed.emit(self._count)
        self._log(f"范围更新: [{mn}, {mx}]")

    def _show_warning(self, msg: str):
        """显示限制警告"""
        QMessageBox.warning(self, "限制提示", msg)
        self._log(f"⚠ {msg}")

    def _log(self, msg: str):
        """追加日志"""
        self.log.append(f"[{self._count}] {msg}")

    # -----------------------------------------------------------
    # 事件过滤器 (eventFilter)
    # -----------------------------------------------------------
    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """
        【知识点 09】事件过滤器 eventFilter

        事件过滤器可以拦截任何控件的任何事件，在事件到达目标之前处理。
        比信号更底层，能拦截鼠标、键盘、焦点等所有事件。

        返回 True  → 事件被拦截，不再向下传递
        返回 False → 事件继续传递给目标对象
        """
        # 拦截标签上的鼠标双击事件
        if watched is self.label_count and event.type() == QEvent.Type.MouseButtonDblClick:
            # 双击计数标签 → 重置
            self._reset()
            self._log("🖱 双击计数标签 → 重置")
            return True  # 拦截此事件

        return super().eventFilter(watched, event)


# ================================================================
# 主演示窗口
# ================================================================
class SignalsSlotsDemo(QMainWindow):
    """信号与槽专题演示窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 04: 信号与槽机制")
        self.resize(900, 700)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # 在 CounterApp 上安装事件过滤器
        self.counter = CounterApp()
        self.counter.label_count.installEventFilter(self.counter)
        self.counter.label_msg.installEventFilter(self.counter)

        self.tabs.addTab(self.tab_basic_connect(), "📡 基础连接")
        self.tabs.addTab(self.tab_custom_signal(), "⚡ 自定义信号")
        self.tabs.addTab(self.tab_signal_overload(), "🔀 信号重载")
        self.tabs.addTab(self.tab_button_group(), "🎛 按钮组信号")
        self.tabs.addTab(self.tab_signal_mapper(), "🗺 信号映射")
        self.tabs.addTab(self.tab_event_filter(), "🛡 事件过滤")
        self.tabs.addTab(self.counter, "🧩 综合示例")

    # ================================================================
    # Tab 1: 基础信号连接
    # ================================================================
    def tab_basic_connect(self) -> QWidget:
        """
        【知识点 01-02】connect() 基础用法 + lambda 传参

        connect(signal, slot) 将信号连接到槽函数:
          - 信号: 事件发生时发射（如 clicked, textChanged, valueChanged）
          - 槽:  响应信号的可调用对象（函数、方法、lambda）
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # --- 方式 1: 信号直连槽函数 ---
        group1 = QGroupBox("方式 1: 信号直连槽函数")
        v1 = QVBoxLayout(group1)

        self.btn_demo1 = QPushButton("点击我 → 槽函数 demo_on_click()")
        self.btn_demo1.clicked.connect(self.demo_on_click)
        #                  ^^^^^^^            ^^^^^^^^^^^^^
        #                  信号 (signal)       槽函数 (slot)

        self.label_demo1 = QLabel("等待点击...")
        v1.addWidget(self.btn_demo1)
        v1.addWidget(self.label_demo1)
        layout.addWidget(group1)

        # --- 方式 2: lambda 传递参数 ---
        group2 = QGroupBox("方式 2: lambda 传递额外参数")
        v2 = QVBoxLayout(group2)

        # 问题: clicked 信号不携带参数，但槽函数需要知道是哪个按钮触发的
        # 解决: 用 lambda 包裹
        for i in range(1, 6):
            btn = QPushButton(f"lambda 按钮 {i}")
            btn.clicked.connect(
                lambda checked=False, idx=i: self._log_demo(
                    f"按钮 {idx} 被点击 (checked={checked})"
                )
            )
            # 注意: lambda 中的 idx=i 需要"默认参数捕获"技巧
            # 如果直接写 lambda: f(idx) 会因闭包捕获的是循环变量引用而出错
            v2.addWidget(btn)

        layout.addWidget(group2)

        # --- 方式 3: 多种内置信号演示 ---
        group3 = QGroupBox("方式 3: 多种内置信号演示")
        v3 = QVBoxLayout(group3)

        # QLineEdit 的信号
        self.edit_signal_demo = QLineEdit()
        self.edit_signal_demo.setPlaceholderText("试试各种编辑信号...")

        # textChanged(str) — 文本每次改变都触发
        self.edit_signal_demo.textChanged.connect(
            lambda t: self._update_demo3(f"textChanged: '{t}'")
        )

        # editingFinished — 按 Enter 或失去焦点时触发
        self.edit_signal_demo.editingFinished.connect(
            lambda: self._update_demo3("editingFinished: 编辑完成")
        )

        # returnPressed — 按 Enter 键触发
        self.edit_signal_demo.returnPressed.connect(
            lambda: self._update_demo3("returnPressed: 按下回车")
        )

        v3.addWidget(self.edit_signal_demo)
        self.label_demo3 = QLabel("输入文字观察信号触发...")
        self.label_demo3.setStyleSheet("color: #666; font-size: 13px;")
        v3.addWidget(self.label_demo3)
        layout.addWidget(group3)

        # --- 方式 4: 断开信号 ---
        group4 = QGroupBox("方式 4: 断开信号连接 (disconnect)")
        h4 = QHBoxLayout(group4)

        self.btn_toggle = QPushButton("可断开按钮 (当前: 已连接)")

        self.btn_connect = QPushButton("重新连接")
        self.btn_connect.clicked.connect(self._reconnect_toggle)

        self.btn_disconnect = QPushButton("断开信号")
        self.btn_disconnect.clicked.connect(self._disconnect_toggle)

        self.btn_toggle.clicked.connect(self._toggle_handler)
        h4.addWidget(self.btn_toggle)
        h4.addWidget(self.btn_connect)
        h4.addWidget(self.btn_disconnect)
        layout.addWidget(group4)

        layout.addStretch()
        return page

    def demo_on_click(self):
        """被 clicked 信号直连的槽函数"""
        self.label_demo1.setText("✅ 槽函数被调用！")

    def _log_demo(self, msg: str):
        """统一日志输出"""
        self.statusBar().showMessage(msg, 2000)

    def _update_demo3(self, msg: str):
        self.label_demo3.setText(msg)

    def _toggle_handler(self):
        self._log_demo("toggle 按钮被点击")

    def _disconnect_toggle(self):
        try:
            self.btn_toggle.clicked.disconnect(self._toggle_handler)
            self.btn_toggle.setText("可断开按钮 (当前: 已断开)")
            self._log_demo("信号已断开")
        except RuntimeError:
            self._log_demo("信号已经断开")

    def _reconnect_toggle(self):
        try:
            self.btn_toggle.clicked.connect(self._toggle_handler)
        except RuntimeError:
            pass  # 已连接也不报错
        self.btn_toggle.setText("可断开按钮 (当前: 已连接)")
        self._log_demo("信号已重新连接")

    # ================================================================
    # Tab 2: 自定义信号
    # ================================================================
    def tab_custom_signal(self) -> QWidget:
        """
        【知识点 03】自定义信号 (pyqtSignal)

        语法: signal_name = Signal(arg_type1, arg_type2, ...)
          - 必须定义在 QObject 子类的类体中（不能实例化后再定义）
          - emit(...) 发射信号，参数类型必须与声明一致
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # --- 演示: 工作器类发射自定义信号 ---
        group1 = QGroupBox("自定义信号: 模拟异步任务")
        v1 = QVBoxLayout(group1)

        # 创建一个 Worker 实例
        self.worker = Worker()
        # Worker 的自定义信号连接
        self.worker.progress.connect(
            lambda p: self.label_progress.setText(f"进度: {p}%")
        )
        self.worker.finished.connect(
            lambda result: self._log_demo(f"✅ 任务完成: {result}")
        )
        self.worker.error_occurred.connect(
            lambda msg: QMessageBox.warning(self, "错误", msg)
        )

        self.label_progress = QLabel("进度: 0%")
        v1.addWidget(self.label_progress)

        btn_start = QPushButton("▶ 开始模拟任务")
        btn_start.clicked.connect(lambda: self.worker.do_work("数据处理"))
        v1.addWidget(btn_start)

        layout.addWidget(group1)

        # --- 第二个自定义信号演示 ---
        group2 = QGroupBox("自定义信号: 聊天消息模拟")
        v2 = QVBoxLayout(group2)

        self.chatter = Chatter()

        self.chat_log = QTextEdit()
        self.chat_log.setReadOnly(True)
        self.chat_log.setMaximumHeight(150)
        v2.addWidget(self.chat_log)

        # 连接带两个参数的信号
        self.chatter.message_sent.connect(self._on_chat_message)
        self.chatter.user_joined.connect(
            lambda name: self.chat_log.append(f"👤 {name} 加入了聊天")
        )

        h2 = QHBoxLayout()
        btn_chat1 = QPushButton("模拟消息 1")
        btn_chat2 = QPushButton("模拟消息 2")
        btn_chat1.clicked.connect(lambda: self.chatter.send_message("小代", "大家好！"))
        btn_chat2.clicked.connect(lambda: self.chatter.send_message("小王", "你好啊~"))
        h2.addWidget(btn_chat1)
        h2.addWidget(btn_chat2)
        v2.addLayout(h2)

        layout.addWidget(group2)
        layout.addStretch()
        return page

    def _on_chat_message(self, sender: str, content: str):
        """处理聊天消息信号"""
        self.chat_log.append(f"💬 {sender}: {content}")

    # ================================================================
    # Tab 3: 信号重载选择
    # ================================================================
    def tab_signal_overload(self) -> QWidget:
        """
        【知识点 04】信号重载选择

        PySide6 中同一个信号名可能有多个重载版本（不同参数类型）。
        当存在重载时，必须显式选择要连接的重载版本。

        选择方式:
          方式 A: @Slot 装饰器指定参数类型
          方式 B: signal[str].connect(...) 用 [] 索引选择
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        group = QGroupBox("QComboBox 信号重载演示")
        v = QVBoxLayout(group)

        combo = QComboBox()
        combo.addItems(["Apple", "Banana", "Cherry", "Date"])

        # QComboBox.currentIndexChanged 有两个重载:
        #   1. currentIndexChanged(int)    — 携带索引
        #   2. currentIndexChanged(str)    — 携带文本
        # 当存在重载时直接用 connect 可能报错，需要用 [] 选择:

        # 方式 A: [] 索引选择重载版本
        combo.currentIndexChanged[int].connect(
            lambda idx: self._log_demo(f"[重载:int] 索引={idx}, 文本={combo.currentText()}")
        )

        # 方式 B: 不同的重载版本
        combo.currentTextChanged.connect(
            lambda txt: self._log_demo(f"[重载:str] 文本='{txt}'")
        )

        v.addWidget(QLabel("选择一个选项观察信号重载输出:"))
        v.addWidget(combo)

        layout.addWidget(group)

        # --- 第二个重载演示: QSpinBox ---
        group2 = QGroupBox("QSpinBox valueChanged 重载")
        v2 = QVBoxLayout(group2)

        spin = QSpinBox()
        spin.setRange(0, 100)

        # QSpinBox.valueChanged 有两个重载:
        #   valueChanged(int)    — 携带整数值
        #   valueChanged(str)    — 携带格式化后的字符串
        spin.valueChanged[int].connect(
            lambda v: label_int.setText(f"int 信号: {v}")
        )
        spin.valueChanged[str].connect(
            lambda v: label_str.setText(f"str 信号: '{v}'")
        )

        label_int = QLabel("int 信号: 0")
        label_str = QLabel("str 信号: '0'")
        v2.addWidget(spin)
        v2.addWidget(label_int)
        v2.addWidget(label_str)

        layout.addWidget(group2)
        layout.addStretch()
        return page

    # ================================================================
    # Tab 4: QButtonGroup 信号
    # ================================================================
    def tab_button_group(self) -> QWidget:
        """
        【知识点 05】QButtonGroup 信号

        QButtonGroup 将多个按钮（RadioButton/CheckBox）组织为逻辑组。
        提供统一的信号:
          - buttonClicked(QAbstractButton)  — 任意按钮被点击
          - buttonToggled(QAbstractButton, bool) — 按钮状态切换
          - idClicked(int) — 通过 ID 定位按钮
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        group = QGroupBox("QButtonGroup — 带 ID 的单选按钮组")
        v = QVBoxLayout(group)

        self.radio_group = QButtonGroup(group)

        # 添加按钮时指定 ID
        sizes = {
            0: "小杯 (300ml)",
            1: "中杯 (500ml)",
            2: "大杯 (700ml)",
            3: "超大杯 (1000ml)",
        }

        for sid, label in sizes.items():
            rb = QRadioButton(label)
            self.radio_group.addButton(rb, sid)
            v.addWidget(rb)

        self.label_cup = QLabel("当前选择: 小杯 (300ml)")
        v.addWidget(self.label_cup)

        # 使用 idClicked(int) 信号 —— 直接拿到按钮 ID
        # 前提是 addButton 时传入了 id 参数
        self.radio_group.idClicked.connect(
            lambda sid: self.label_cup.setText(f"当前选择: {sizes[sid]} (ID={sid})")
        )

        # 也可使用 buttonClicked(QAbstractButton) 获取按钮对象本身
        self.radio_group.buttonClicked.connect(
            lambda btn: self._log_demo(f"buttonClicked: 点击了 '{btn.text()}'")
        )

        layout.addWidget(group)
        layout.addStretch()
        return page

    # ================================================================
    # Tab 5: QSignalMapper 信号映射
    # ================================================================
    def tab_signal_mapper(self) -> QWidget:
        """
        【知识点 08】QSignalMapper 信号映射器

        当多个同类控件需要连接到同一个槽函数，但需要区分来源时，
        QSignalMapper 可以将"哪个按钮"映射为字符串/整数/Widget。

        使用流程:
          1. 创建 QSignalMapper
          2. 对每个控件: mapper.setMapping(widget, identifier)
          3. 连接: widget.clicked.connect(mapper.map)
          4. 连接: mapper.mappedInt/mappedString/mappedWidget.connect(slot)
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        group1 = QGroupBox("QSignalMapper — 映射整数 ID")
        v1 = QVBoxLayout(group1)

        # 创建信号映射器
        self.mapper = QSignalMapper(self)

        # 创建 6 个颜色按钮
        colors = ["#ff6b6b", "#ffa726", "#ffd93d", "#6bcb77", "#4d96ff", "#9b59b6"]

        h_btns = QHBoxLayout()
        h_btns.setSpacing(6)

        for i, color in enumerate(colors):
            btn = QPushButton()
            btn.setFixedSize(50, 50)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    border: 2px solid #ddd;
                    border-radius: 8px;
                }}
                QPushButton:hover {{ border-color: #333; }}
            """)
            # 设置映射: 按钮 i → 映射值 i
            self.mapper.setMapping(btn, i)
            # 按钮点击 → 触发 mapper.map()
            btn.clicked.connect(self.mapper.map)
            h_btns.addWidget(btn)

        v1.addLayout(h_btns)

        # 接收映射后的整数值
        self.mapper.mappedInt.connect(self._on_color_button)
        self.label_color = QLabel("点击选中你的颜色")
        self.label_color.setStyleSheet("font-size: 16px; padding: 8px;")
        v1.addWidget(self.label_color)

        layout.addWidget(group1)

        # --- 第二个演示: 映射字符串 ---
        group2 = QGroupBox("QSignalMapper — 映射字符串")
        v2 = QVBoxLayout(group2)

        self.str_mapper = QSignalMapper(self)
        self.label_str_map = QLabel("等待选择...")

        fruits = ["🍎 苹果", "🍌 香蕉", "🍇 葡萄", "🍊 橙子", "🍓 草莓"]
        h_fruits = QHBoxLayout()

        for fruit in fruits:
            btn = QPushButton(fruit)
            self.str_mapper.setMapping(btn, fruit)
            btn.clicked.connect(self.str_mapper.map)
            h_fruits.addWidget(btn)

        self.str_mapper.mappedString.connect(self.label_str_map.setText)

        v2.addLayout(h_fruits)
        v2.addWidget(self.label_str_map)
        layout.addWidget(group2)

        layout.addStretch()
        return page

    def _on_color_button(self, color_id: int):
        """处理颜色按钮映射后的值"""
        color_names = ["红色", "橙色", "黄色", "绿色", "蓝色", "紫色"]
        self.label_color.setText(f"你选择了: {color_names[color_id]} (ID={color_id})")

    # ================================================================
    # Tab 6: 事件过滤器
    # ================================================================
    def tab_event_filter(self) -> QWidget:
        """
        【知识点 09】事件过滤器 eventFilter

        eventFilter 在事件到达目标控件之前拦截。
        比信号更底层，能处理鼠标移动、键盘按下等信号无法覆盖的事件。

        安装: target.installEventFilter(filter_obj)
        卸载: target.removeEventFilter(filter_obj)
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        group = QGroupBox("事件过滤器: 拦截鼠标事件")
        v = QVBoxLayout(group)

        # 目标标签
        self.event_label = QLabel("🖱 在这里尝试鼠标操作:\n单击 / 双击 / 右键 / 滚轮")
        self.event_label.setStyleSheet("""
            QLabel {
                background: #f5f5f5;
                border: 2px dashed #ccc;
                border-radius: 8px;
                padding: 20px;
                font-size: 14px;
            }
        """)
        self.event_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.event_label.setMinimumHeight(120)

        # 安装事件过滤器
        self.event_label.installEventFilter(self)

        v.addWidget(self.event_label)

        self.event_log_label = QLabel("事件日志将显示在这里...")
        self.event_log_label.setStyleSheet("color: #666; font-size: 13px;")
        v.addWidget(self.event_log_label)

        layout.addWidget(group)
        layout.addStretch()
        return page

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        """
        统一事件过滤器

        处理:
          - 标签上的鼠标事件（Tab 6 演示）
          - 计数器标签的双击事件（CounterApp 演示）

        返回 True = 事件已处理，不再传递
        返回 False = 事件继续传递
        """
        if watched is self.event_label:
            # ---- 鼠标按下 ----
            if event.type() == QEvent.Type.MouseButtonPress:
                from PySide6.QtGui import QMouseEvent
                me = event  # type: QMouseEvent
                btn_map = {
                    Qt.MouseButton.LeftButton: "左键",
                    Qt.MouseButton.RightButton: "右键",
                    Qt.MouseButton.MiddleButton: "中键",
                }
                btn_name = btn_map.get(me.button(), "未知键")
                self.event_log_label.setText(
                    f"MouseButtonPress: {btn_name} 按下于 ({me.position().x():.0f}, {me.position().y():.0f})"
                )

            # ---- 鼠标双击 ----
            elif event.type() == QEvent.Type.MouseButtonDblClick:
                self.event_log_label.setText("MouseButtonDblClick: 双击!")
                return True  # 拦截双击，不让它继续传递

            # ---- 鼠标释放 ----
            elif event.type() == QEvent.Type.MouseButtonRelease:
                self.event_log_label.setText("MouseButtonRelease: 鼠标释放")

            # ---- 滚轮 ----
            elif event.type() == QEvent.Type.Wheel:
                from PySide6.QtGui import QWheelEvent
                we = event  # type: QWheelEvent
                delta = we.angleDelta().y()
                direction = "向上" if delta > 0 else "向下"
                self.event_log_label.setText(f"Wheel: 滚轮{direction} ({delta})")

            # ---- 进入/离开区域 ----
            elif event.type() == QEvent.Type.Enter:
                self.event_label.setStyleSheet("""
                    QLabel {
                        background: #e3f2fd;
                        border: 2px solid #4a90d9;
                        border-radius: 8px;
                        padding: 20px;
                        font-size: 14px;
                    }
                """)
            elif event.type() == QEvent.Type.Leave:
                self.event_label.setStyleSheet("""
                    QLabel {
                        background: #f5f5f5;
                        border: 2px dashed #ccc;
                        border-radius: 8px;
                        padding: 20px;
                        font-size: 14px;
                    }
                """)

        # CounterApp 的事件过滤器（如果存在）
        if hasattr(self, 'counter'):
            return self.counter.eventFilter(watched, event)

        return super().eventFilter(watched, event)


# ================================================================
# 辅助类: Worker (自定义信号演示)
# ================================================================
class Worker(QObject):
    """
    模拟异步任务的工作器类

    演示自定义信号的定义与发射:
      - progress(int)    → 进度更新
      - finished(str)    → 任务完成
      - error_occurred(str) → 错误
    """

    # ---- 自定义信号定义 ----
    progress = Signal(int)            # 携带进度百分比
    finished = Signal(str)            # 携带完成消息
    error_occurred = Signal(str)      # 携带错误消息

    def __init__(self):
        super().__init__()

    def do_work(self, task_name: str):
        """
        模拟分段执行任务，逐步发射 progress 信号

        在实际应用中，这通常放在 QThread 中执行，
        这里用 QTimer 模拟以避免阻塞主线程。
        """
        from PySide6.QtCore import QTimer

        self._task_name = task_name
        self._progress = 0

        # 使用 QTimer 分步推进（避免在主线程用 time.sleep 阻塞 UI）
        self._timer = QTimer()
        self._timer.timeout.connect(self._step)
        self._timer.start(50)  # 每 50ms 推进一步
        self.progress.emit(0)

    def _step(self):
        """单步推进（由 QTimer 调用）"""
        self._progress += 1
        self.progress.emit(self._progress)

        if self._progress >= 100:
            self._timer.stop()
            self.finished.emit(
                f"任务 '{self._task_name}' 已完成! (共 100 步)"
            )


class Chatter(QObject):
    """
    模拟聊天对象

    演示带多个参数的自定义信号:
      - message_sent(str, str) → (发送者, 内容)
    """

    message_sent = Signal(str, str)   # 参数: (发送者, 消息内容)
    user_joined = Signal(str)         # 参数: (用户名)

    def send_message(self, sender: str, content: str):
        """发射消息信号"""
        self.message_sent.emit(sender, content)


# ================================================================
# 入口
# ================================================================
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

    window = SignalsSlotsDemo()
    center_window(window)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
