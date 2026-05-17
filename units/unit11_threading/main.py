#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================================
Unit 11: 线程与并发 — 文件批量处理工具
===============================================================================

本文件演示了 PySide6 中多线程编程的各种方式，
并构建了一个功能完整的文件批量处理工具。

覆盖知识点：
  1. QThread 基础用法（继承 QThread 和 moveToThread 两种方式）
  2. QThreadPool + QRunnable（线程池）
  3. 信号跨线程通信（进度更新、结果返回）
  4. QMutex, QReadWriteLock 线程同步
  5. QWaitCondition 条件等待
  6. QSemaphore 信号量
  7. QtConcurrent（run, map, filter）
  8. 主线程安全更新 UI
  9. 线程池管理（最大线程数、等待完成）
  10. 暂停/恢复/取消功能

⸻ 核心概念 ⸻

【主线程与工作线程】
  - Qt GUI 必须在主线程中运行
  - 耗时操作（I/O、计算）必须在工作线程中执行
  - 工作线程不能直接操作 UI 控件 → 通过信号-槽跨线程通信
  - Qt 的信号-槽机制是线程安全的

【两种 QThread 使用方式】
  方式 A：继承 QThread，重写 run()
    - 简单直观，适合简单任务
    - 缺点：run() 中创建的 QObject 属于子线程，槽在子线程执行
  方式 B：moveToThread() — 推荐方式
    - 创建 QObject 工作类，moveToThread() 移入工作线程
    - 信号-槽自动跨线程调用
    - 更灵活，支持多个工作对象共享同一线程

运行方式：
    python main.py

作者：PySide6 QSS 课程
===============================================================================
"""

import sys
import os
import hashlib
import time
import random
from datetime import datetime
from typing import Optional
from dataclasses import dataclass

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFileDialog,
    QSpinBox,
    QStatusBar,
    QSplitter,
    QTextEdit,
)
from PySide6.QtGui import QFont, QColor, QTextCursor
from PySide6.QtCore import (
    Qt,
    QThread,
    QThreadPool,
    QRunnable,
    QObject,
    Signal,
    Slot,
    QMutex,
    QMutexLocker,
    QReadWriteLock,
    QWaitCondition,
    QSemaphore,
    QtConcurrent,
    QTimer,
    QMetaObject,
)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  QSS 样式表                                                                 ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

APP_STYLE = """
* {
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #1e1e2e;
}

QGroupBox {
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    margin-top: 16px;
    padding: 16px 12px 12px 12px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0px 8px;
    color: #89b4fa;
}

QLabel {
    color: #cdd6f4;
}

QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: none;
    border-radius: 4px;
    padding: 6px 16px;
    min-width: 80px;
}

QPushButton:hover { background-color: #585b70; }
QPushButton:pressed { background-color: #6c7086; }
QPushButton:disabled {
    background-color: #313244;
    color: #6c7086;
}

QPushButton#btn_start {
    background-color: #a6e3a1;
    color: #1e1e2e;
}
QPushButton#btn_start:disabled { background-color: #313244; color: #6c7086; }
QPushButton#btn_start:hover { background-color: #94e2d5; }

QPushButton#btn_pause {
    background-color: #f9e2af;
    color: #1e1e2e;
}
QPushButton#btn_pause:disabled { background-color: #313244; color: #6c7086; }

QPushButton#btn_cancel {
    background-color: #f38ba8;
    color: #1e1e2e;
}
QPushButton#btn_cancel:disabled { background-color: #313244; color: #6c7086; }

QSpinBox {
    background: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px 8px;
}

QProgressBar {
    background-color: #313244;
    border: none;
    border-radius: 4px;
    height: 20px;
    text-align: center;
    color: #cdd6f4;
    font-weight: bold;
}

QProgressBar::chunk {
    background-color: #89b4fa;
    border-radius: 4px;
}

QTableWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    gridline-color: #313244;
    selection-background-color: #45475a;
}

QTableWidget::item {
    padding: 4px 8px;
    border-bottom: 1px solid #313244;
}

QHeaderView::section {
    background-color: #313244;
    color: #cdd6f4;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid #45475a;
    border-bottom: 2px solid #45475a;
    font-weight: bold;
}

QTextEdit {
    background-color: #11111b;
    color: #a6e3a1;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px;
    font-family: "JetBrains Mono", "Fira Code", "Menlo", monospace;
    font-size: 12px;
}
"""


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  数据结构                                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

@dataclass
class FileInfo:
    """文件信息数据类。"""
    path: str
    name: str
    size: int          # 字节
    md5: str = ""      # MD5 哈希
    status: str = "待处理"
    modified: str = ""


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  方式 A: 继承 QThread（WorkerThread）                                       ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class WorkerThread(QThread):
    """
    方式 A：继承 QThread，重写 run() 方法。

    原理：
    - QThread 的 run() 在新线程中执行
    - 通过自定义信号 (Signal) 与主线程通信
    - 信号-槽连接默认是 Qt.AutoConnection：
      * 跨线程时 → Qt.QueuedConnection（事件队列传递）
      * 同线程时 → Qt.DirectConnection（直接调用）

    优点：简单直观，适合一次性任务
    缺点：run() 中创建的对象属于子线程，不易复用
    """

    # ── 自定义信号 ──
    # Signal 定义必须放在类级别（不在 __init__ 中）
    file_processed = Signal(str, str)          # (文件路径, MD5)
    progress_updated = Signal(int)             # 当前处理的索引
    error_occurred = Signal(str)               # 错误消息
    all_done = Signal()                        # 全部完成

    def __init__(self, files: list[str], parent: Optional[QObject] = None):
        """
        初始化工作线程。

        Args:
            files: 要处理的文件路径列表
            parent: 父对象
        """
        super().__init__(parent)
        self._files = files
        self._cancelled = False  # 取消标志

    def cancel(self):
        """设置取消标志。工作线程在循环中检查此标志。"""
        self._cancelled = True

    def run(self):
        """
        重写 run() — 线程的主函数。

        在 run() 中执行的代码全部在子线程中运行。
        必须通过信号将数据传回主线程，不能直接操作 UI。
        """
        for i, file_path in enumerate(self._files):
            # ── 检查取消标志 ──
            if self._cancelled:
                self.error_occurred.emit("处理已被用户取消")
                break

            try:
                # ── 模拟耗时操作 ──
                # 1. 读取文件大小
                size = os.path.getsize(file_path)

                # 2. 计算 MD5（模拟：分块读取文件）
                md5_hash = self._compute_md5(file_path)

                # 3. 模拟处理延迟（演示用，实际应用可删除）
                time.sleep(0.05)

                # ── 发送信号通知主线程 ──
                self.file_processed.emit(file_path, md5_hash)
                self.progress_updated.emit(i + 1)

            except Exception as e:
                self.error_occurred.emit(f"处理失败 [{file_path}]: {e}")

            # ── 让出 CPU 时间（模拟耗时工作的分步执行） ──
            # msleep() 让线程休眠，msleep(0) 仅让出时间片
            # 注意：不要在大循环中使用，影响性能
            # self.msleep(0)

        self.all_done.emit()

    def _compute_md5(self, file_path: str) -> str:
        """
        计算文件 MD5 哈希值。

        分块读取大文件避免内存溢出（chunk_size 控制）。
        """
        md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                while True:
                    chunk = f.read(8192)  # 每次读 8KB
                    if not chunk:
                        break
                    md5.update(chunk)
        except Exception:
            return "ERROR"
        return md5.hexdigest()


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  方式 B: moveToThread（WorkerObject）                                       ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class MoveToThreadWorker(QObject):
    """
    方式 B：QObject + moveToThread() — 推荐方式。

    原理：
    1. 创建普通 QObject（不继承 QThread）
    2. 创建 QThread 实例
    3. worker.moveToThread(thread) — 将 worker 移入线程
    4. 通过信号触发工作（worker 的槽在工作线程中执行）
    5. 信号-槽自动跨线程通信

    优点：
    - 工作对象和线程完全分离，解耦更彻底
    - 一个线程可以运行多个工作对象（通过信号排队）
    - 可以在线程持续运行期间动态发送任务
    - 更符合 Qt 事件驱动模型
    """

    # 信号定义
    result_ready = Signal(object)          # 结果数据
    progress = Signal(int, int)            # (当前, 总数)
    finished = Signal()                    # 完成
    error = Signal(str)                    # 错误

    def __init__(self, parent: Optional[QObject] = None):
        super().__init__(parent)
        self._cancelled = False
        self._paused = False

    @Slot(list)
    def process_files(self, files: list[str]):
        """
        处理文件列表。

        此槽函数在工作线程中执行（因为 worker 已移入工作线程）。
        通过信号将结果传回主线程，不直接操作 UI。
        """
        self._cancelled = False
        self._paused = False
        total = len(files)

        for i, file_path in enumerate(files):
            # 检查暂停
            while self._paused and not self._cancelled:
                QThread.msleep(100)  # 休眠 100ms 后重新检查

            # 检查取消
            if self._cancelled:
                self.error.emit("处理已取消")
                break

            try:
                size = os.path.getsize(file_path)
                md5 = hashlib.md5()
                with open(file_path, "rb") as f:
                    while True:
                        chunk = f.read(8192)
                        if not chunk:
                            break
                        md5.update(chunk)
                md5_hex = md5.hexdigest()

                # 构造结果字典
                result = {
                    "path": file_path,
                    "name": os.path.basename(file_path),
                    "size": size,
                    "md5": md5_hex,
                }
                self.result_ready.emit(result)
                self.progress.emit(i + 1, total)

            except Exception as e:
                self.error.emit(f"处理失败 [{file_path}]: {e}")

        self.finished.emit()

    @Slot()
    def pause(self):
        """暂停处理。"""
        self._paused = True

    @Slot()
    def resume(self):
        """恢复处理。"""
        self._paused = False

    @Slot()
    def cancel(self):
        """取消处理。"""
        self._cancelled = True
        self._paused = False  # 解除暂停以让循环检测到取消


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  方式 C: QRunnable + QThreadPool                                            ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class FileProcessRunnable(QRunnable):
    """
    方式 C：QRunnable + QThreadPool。

    原理：
    - QRunnable 是一个轻量级的可运行任务接口
    - QThreadPool 管理线程池，自动分配线程
    - 适合大量独立的小任务（每个文件一个任务）

    特点：
    - 自动线程复用，无需手动管理线程生命周期
    - setAutoDelete(True) — 任务完成后自动删除
    - QThreadPool.globalInstance() — 全局线程池

    注意：QRunnable 不是 QObject，不能使用信号-槽。
    如需信号通信，可继承 QObject 并使用多重继承。
    """

    def __init__(self, file_path: str, index: int, callback):
        """
        初始化任务。

        Args:
            file_path: 文件路径
            index: 任务索引
            callback: 完成回调函数（在主线程中调用）
        """
        super().__init__()
        self.file_path = file_path
        self.index = index
        self.callback = callback
        self.setAutoDelete(True)  # 任务完成后自动删除

    def run(self):
        """
        执行任务 — 在 QThreadPool 分配的线程中运行。

        注意：不要在 run() 中直接更新 UI！
        使用 QMetaObject.invokeMethod 或信号将结果传回主线程。
        """
        try:
            size = os.path.getsize(self.file_path)
            md5 = hashlib.md5()
            with open(self.file_path, "rb") as f:
                while True:
                    chunk = f.read(8192)
                    if not chunk:
                        break
                    md5.update(chunk)

            time.sleep(0.02)  # 模拟计算延迟

            result = {
                "index": self.index,
                "path": self.file_path,
                "name": os.path.basename(self.file_path),
                "size": size,
                "md5": md5.hexdigest(),
                "status": "完成",
            }

            # ── 通过 QMetaObject 安全地将结果传回主线程 ──
            # invokeMethod 确保回调在主线程的事件循环中执行
            QMetaObject.invokeMethod(
                self.callback,          # 目标 QObject
                "_on_runnable_result",  # 槽方法名
                Qt.ConnectionType.QueuedConnection,
                result                  # 参数
            )

        except Exception as e:
            error_result = {
                "index": self.index,
                "path": self.file_path,
                "name": os.path.basename(self.file_path),
                "error": str(e),
            }
            QMetaObject.invokeMethod(
                self.callback,
                "_on_runnable_error",
                Qt.ConnectionType.QueuedConnection,
                error_result
            )


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  线程同步工具演示（Mutex, Lock, WaitCondition, Semaphore）                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class ThreadSyncDemo(QObject):
    """
    线程同步工具综合演示。

    演示四种同步机制：
    1. QMutex — 互斥锁（一次一个线程访问）
    2. QReadWriteLock — 读写锁（多读单写）
    3. QWaitCondition — 条件等待（生产者-消费者）
    4. QSemaphore — 信号量（限制并发数）
    """

    log_signal = Signal(str)

    def __init__(self, parent: Optional[QObject] = None):
        super().__init__(parent)

        # ── 互斥锁 (QMutex) ──
        # 保护共享资源，同一时刻只有一个线程能持有锁
        self._mutex = QMutex()
        self._shared_counter = 0

        # ── 读写锁 (QReadWriteLock) ──
        # 允许多个线程同时读取，但写入时独占
        self._rw_lock = QReadWriteLock()
        self._shared_data: dict = {}

        # ── 条件变量 (QWaitCondition) ──
        # 一个线程等待条件满足，另一个线程满足条件后唤醒
        self._condition = QWaitCondition()
        self._condition_mutex = QMutex()
        self._data_ready = False
        self._produced_data = None

        # ── 信号量 (QSemaphore) ──
        # 限制同时访问资源的线程数
        self._semaphore = QSemaphore(3)  # 最多 3 个线程并发

    def _log(self, msg: str):
        """线程安全的日志输出（通过信号发送到主线程）。"""
        thread_id = int(QThread.currentThreadId())
        self.log_signal.emit(f"[线程 {thread_id % 1000:03d}] {msg}")

    @Slot()
    def demo_mutex(self):
        """
        QMutex 演示。

        QMutexLocker 是 QMutex 的 RAII 封装：
        构造时 lock()，析构时 unlock()。
        推荐使用 QMutexLocker 而非手动 lock/unlock，
        防止异常时忘记解锁导致死锁。
        """
        def worker():
            for i in range(5):
                # QMutexLocker 自动管理锁的生命周期
                locker = QMutexLocker(self._mutex)
                self._shared_counter += 1
                val = self._shared_counter
                locker.unlock()  # 也可手动提前释放

                self._log(f"QMutex: counter = {val}")
                QThread.msleep(50)

        self._run_in_thread(worker, "mutex_demo")

    @Slot()
    def demo_read_write_lock(self):
        """QReadWriteLock 演示。"""
        def writer():
            for i in range(3):
                self._rw_lock.lockForWrite()
                self._shared_data[f"key_{i}"] = f"value_{i}"
                self._log(f"R/W Lock: 写入 key_{i}")
                self._rw_lock.unlock()
                QThread.msleep(100)

        def reader():
            for _ in range(5):
                self._rw_lock.lockForRead()
                keys = list(self._shared_data.keys())
                self._log(f"R/W Lock: 读取到 {len(keys)} 个键")
                self._rw_lock.unlock()
                QThread.msleep(30)

        self._run_in_thread(writer, "rw_writer")
        self._run_in_thread(reader, "rw_reader")

    @Slot()
    def demo_wait_condition(self):
        """
        QWaitCondition 演示 — 生产者-消费者模式。

        wait(mutex)：释放互斥锁→等待被唤醒→重新获取锁
        wakeOne()：唤醒一个等待线程
        wakeAll()：唤醒所有等待线程
        """
        def producer():
            self._log("WaitCondition: 生产者开始生产...")
            QThread.msleep(500)  # 模拟生产耗时

            # 生产数据
            self._condition_mutex.lock()
            self._produced_data = f"数据_{datetime.now().strftime('%H:%M:%S')}"
            self._data_ready = True
            self._log(f"WaitCondition: 生产者完成: {self._produced_data}")
            # 唤醒所有等待的消费者
            self._condition.wakeAll()
            self._condition_mutex.unlock()

        def consumer():
            self._condition_mutex.lock()
            self._log("WaitCondition: 消费者等待数据...")
            # 等待 data_ready 为 True
            # wait() 会原子性地释放 mutex 并阻塞，被唤醒后重新获取 mutex
            while not self._data_ready:
                self._condition.wait(self._condition_mutex)
            data = self._produced_data
            self._log(f"WaitCondition: 消费者获取到: {data}")
            self._condition_mutex.unlock()

        self._run_in_thread(producer, "producer")
        self._run_in_thread(consumer, "consumer_1")
        self._run_in_thread(consumer, "consumer_2")

    @Slot()
    def demo_semaphore(self):
        """
        QSemaphore 演示 — 限制并发数。

        acquire(n) — 获取 n 个资源（阻塞直到可用）
        release(n) — 释放 n 个资源
        available() — 当前可用资源数
        tryAcquire(n) — 尝试获取（非阻塞）
        """
        # 使用独立的信号量
        sem = QSemaphore(3)  # 最多 3 个并发

        def worker(idx: int):
            self._log(f"Semaphore: 线程 {idx} 等待获取资源...")
            sem.acquire(1)  # 获取 1 个资源（如果 <= 3 则立即获取，否则阻塞）
            self._log(f"Semaphore: 线程 {idx} 获得资源 (剩余: {sem.available()})")
            QThread.msleep(random.randint(200, 600))  # 模拟工作
            self._log(f"Semaphore: 线程 {idx} 释放资源")
            sem.release(1)

        for i in range(8):
            self._run_in_thread(lambda idx=i: worker(idx), f"sem_{i}")

    def _run_in_thread(self, func, name: str):
        """在独立线程中执行函数（使用 QThread.create）。"""
        thread = QThread.create(func)
        thread.setObjectName(name)
        thread.finished.connect(lambda: None)  # 防止被垃圾回收
        thread.start()
        # 保存引用防止回收
        if not hasattr(self, '_threads'):
            self._threads = []
        self._threads.append(thread)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  主窗口 — 文件批量处理工具                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class BatchProcessorWindow(QMainWindow):
    """
    文件批量处理工具主窗口。

    集成多种线程模型和同步机制：
    - 方式 A（继承 QThread）：主处理引擎
    - 方式 B（moveToThread）：备用方案演示
    - 方式 C（QRunnable）：可选的轻量级任务
    - 线程同步演示：按钮触发
    """

    def __init__(self):
        super().__init__()

        self.setWindowTitle("文件批量处理工具 — PySide6 线程与并发")
        self.resize(1000, 700)
        self.setMinimumSize(800, 550)

        # ── 内部状态 ──
        self._files: list[str] = []          # 待处理文件列表
        self._results: list[FileInfo] = []   # 处理结果
        self._worker_thread: Optional[WorkerThread] = None
        self._move_worker: Optional[MoveToThreadWorker] = None
        self._move_thread: Optional[QThread] = None
        self._is_paused: bool = False
        self._use_move_to_thread: bool = False  # True=方式B, False=方式A

        # 线程同步演示对象
        self._sync_demo = ThreadSyncDemo()

        # ── 构建界面 ──
        self._setup_ui()
        self._setup_connections()

        # 应用 QSS
        self.setStyleSheet(APP_STYLE)

    def _setup_ui(self):
        """构建界面布局。"""
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(16, 16, 16, 16)

        # ── 1. 文件选择区域 ──
        file_group = QGroupBox("📂 文件选择")
        file_layout = QHBoxLayout()

        self.path_label = QLabel("未选择文件夹")
        self.path_label.setStyleSheet("color: #a6adc8; padding: 4px 8px;")
        self.path_label.setWordWrap(True)
        file_layout.addWidget(self.path_label, stretch=1)

        browse_btn = QPushButton("选择文件夹...")
        browse_btn.clicked.connect(self._browse_folder)
        file_layout.addWidget(browse_btn)

        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)

        # ── 2. 控制区域 ──
        control_group = QGroupBox("🎮 处理控制")
        control_layout = QHBoxLayout()

        # 线程数设置
        control_layout.addWidget(QLabel("线程数："))
        self.thread_spin = QSpinBox()
        self.thread_spin.setRange(1, 16)
        self.thread_spin.setValue(4)
        self.thread_spin.setToolTip("设置 QThreadPool 的最大线程数")
        control_layout.addWidget(self.thread_spin)

        control_layout.addSpacing(16)

        # 线程模式选择
        control_layout.addWidget(QLabel("模式："))
        self.mode_btn = QPushButton("方式A: QThread 继承")
        self.mode_btn.setCheckable(True)
        self.mode_btn.clicked.connect(self._toggle_mode)
        control_layout.addWidget(self.mode_btn)

        control_layout.addSpacing(16)

        # 操作按钮
        self.btn_start = QPushButton("▶ 开始处理")
        self.btn_start.setObjectName("btn_start")
        control_layout.addWidget(self.btn_start)

        self.btn_pause = QPushButton("⏸ 暂停")
        self.btn_pause.setObjectName("btn_pause")
        self.btn_pause.setEnabled(False)
        control_layout.addWidget(self.btn_pause)

        self.btn_cancel = QPushButton("⏹ 取消")
        self.btn_cancel.setObjectName("btn_cancel")
        self.btn_cancel.setEnabled(False)
        control_layout.addWidget(self.btn_cancel)

        control_layout.addStretch()

        control_group.setLayout(control_layout)
        main_layout.addWidget(control_group)

        # ── 3. 进度区域 ──
        progress_group = QGroupBox("📊 处理进度")
        progress_layout = QVBoxLayout()

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)

        self.progress_label = QLabel("就绪 — 请选择文件夹")
        self.progress_label.setStyleSheet("color: #a6adc8;")
        progress_layout.addWidget(self.progress_label)

        progress_group.setLayout(progress_layout)
        main_layout.addWidget(progress_group)

        # ── 4. 结果表格 ──
        result_group = QGroupBox("📋 处理结果")
        result_layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "序号", "文件名", "大小", "MD5", "状态", "修改时间"
        ])
        # 列宽调整
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 50)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 240)
        self.table.setColumnWidth(4, 80)
        self.table.setColumnWidth(5, 150)
        # 允许排序
        self.table.setSortingEnabled(True)
        # 交替行颜色
        self.table.setAlternatingRowColors(True)
        # 整行选择
        self.table.setSelectionBehavior(self.table.SelectionBehavior.SelectRows)

        result_layout.addWidget(self.table)
        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group, stretch=1)

        # ── 5. 日志区域 ──
        log_group = QGroupBox("📝 日志输出")
        log_layout = QVBoxLayout()

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        log_layout.addWidget(self.log_text)

        # 线程同步演示按钮行
        sync_layout = QHBoxLayout()
        sync_layout.addWidget(QLabel("线程同步演示："))

        btn_mutex = QPushButton("MuteX 互斥锁")
        btn_mutex.clicked.connect(self._sync_demo.demo_mutex)
        sync_layout.addWidget(btn_mutex)

        btn_rwlock = QPushButton("ReadWrite 读写锁")
        btn_rwlock.clicked.connect(self._sync_demo.demo_read_write_lock)
        sync_layout.addWidget(btn_rwlock)

        btn_waitcond = QPushButton("WaitCondition")
        btn_waitcond.clicked.connect(self._sync_demo.demo_wait_condition)
        sync_layout.addWidget(btn_waitcond)

        btn_sem = QPushButton("Semaphore")
        btn_sem.clicked.connect(self._sync_demo.demo_semaphore)
        sync_layout.addWidget(btn_sem)

        sync_layout.addStretch()
        log_layout.addLayout(sync_layout)
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)

        # ── 状态栏 ──
        self.statusBar().showMessage("就绪")

    def _setup_connections(self):
        """连接信号与槽。"""
        # 操作按钮
        self.btn_start.clicked.connect(self._start_processing)
        self.btn_pause.clicked.connect(self._toggle_pause)
        self.btn_cancel.clicked.connect(self._cancel_processing)

        # 线程同步演示日志
        self._sync_demo.log_signal.connect(self._append_log)

    # ══════════════════════════════════════════════════════════════════════════
    #  文件选择
    # ══════════════════════════════════════════════════════════════════════════

    def _browse_folder(self):
        """选择文件夹 — 使用 QFileDialog.getExistingDirectory()。"""
        folder = QFileDialog.getExistingDirectory(
            self, "选择要处理的文件夹", os.path.expanduser("~")
        )
        if not folder:
            return

        self.path_label.setText(folder)
        self._files = []

        # 递归扫描文件夹中的所有文件
        for root, dirs, filenames in os.walk(folder):
            for name in filenames:
                full_path = os.path.join(root, name)
                # 跳过隐藏文件和过大文件（> 100MB 仅演示用）
                if name.startswith("."):
                    continue
                try:
                    size = os.path.getsize(full_path)
                    if size > 100 * 1024 * 1024:  # 100MB
                        continue
                    self._files.append(full_path)
                except OSError:
                    continue

        self._append_log(f"扫描完成：找到 {len(self._files)} 个文件")
        self.progress_label.setText(f"已选择 {len(self._files)} 个文件 — 点击开始处理")
        self.statusBar().showMessage(f"已选择 {len(self._files)} 个文件")

        # 预览文件列表（前 100 个）
        self._preview_files()

    def _preview_files(self):
        """在表格中预览文件列表。"""
        self.table.setRowCount(0)
        self.table.setRowCount(min(len(self._files), 100))

        for i, file_path in enumerate(self._files[:100]):
            name = os.path.basename(file_path)
            try:
                size = os.path.getsize(file_path)
                mtime = os.path.getmtime(file_path)
                mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
            except OSError:
                size = 0
                mtime_str = ""

            self._set_table_row(i, i + 1, name, self._format_size(size),
                               "-", "待处理", mtime_str)

    def _format_size(self, size: int) -> str:
        """格式化文件大小。"""
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def _set_table_row(
        self, row: int, idx: int, name: str, size: str,
        md5: str, status: str, mtime: str
    ):
        """设置表格的一行数据。"""
        items = [
            QTableWidgetItem(str(idx)),
            QTableWidgetItem(name),
            QTableWidgetItem(size),
            QTableWidgetItem(md5),
            QTableWidgetItem(status),
            QTableWidgetItem(mtime),
        ]
        # 状态着色
        color_map = {
            "待处理": QColor("#a6adc8"),
            "完成": QColor("#a6e3a1"),
            "失败": QColor("#f38ba8"),
            "处理中": QColor("#f9e2af"),
        }
        for col, item in enumerate(items):
            if col == 4 and status in color_map:
                item.setForeground(color_map[status])
            self.table.setItem(row, col, item)

    # ══════════════════════════════════════════════════════════════════════════
    #  处理控制
    # ══════════════════════════════════════════════════════════════════════════

    def _start_processing(self):
        """开始处理文件。"""
        if not self._files:
            self._append_log("错误：没有文件可处理，请先选择文件夹")
            return

        # ── 设置线程池最大线程数 ──
        max_threads = self.thread_spin.value()
        QThreadPool.globalInstance().setMaxThreadCount(max_threads)

        # 重置状态
        self._results = []
        self._is_paused = False
        self.table.setRowCount(len(self._files))
        self.progress_bar.setRange(0, len(self._files))
        self.progress_bar.setValue(0)

        # 更新按钮状态
        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_cancel.setEnabled(True)
        self.btn_pause.setText("⏸ 暂停")
        self.btn_start.setText("▶ 处理中...")

        if self._use_move_to_thread:
            self._start_move_to_thread()
        else:
            self._start_qthread()

    def _start_qthread(self):
        """
        方式 A：使用继承 QThread 的方式。

        流程：
        1. 创建 WorkerThread 实例
        2. 连接信号（进度、结果、完成、错误）
        3. 调用 start() 启动线程
        4. 线程自动调用 run()
        """
        self._worker_thread = WorkerThread(self._files, self)

        # ── 跨线程信号连接 ──
        # 这些信号在工作线程 emit，在主线程的槽中接收
        self._worker_thread.file_processed.connect(self._on_file_processed)
        self._worker_thread.progress_updated.connect(self._on_progress)
        self._worker_thread.error_occurred.connect(self._on_error)
        self._worker_thread.all_done.connect(self._on_all_done)

        # ── 启动线程 ──
        # start() 会创建新线程并调用 run()
        self._worker_thread.start()
        self._append_log(f"[方式A] 启动 QThread，处理 {len(self._files)} 个文件...")
        self.statusBar().showMessage("处理中...")

    def _start_move_to_thread(self):
        """
        方式 B：使用 moveToThread 的方式。

        流程：
        1. 创建工作对象（QObject）
        2. 创建 QThread
        3. worker.moveToThread(thread) 移入工作线程
        4. 连接信号（双向）
        5. 启动线程
        6. 通过信号触发工作（线程安全地调用 worker.process_files 槽）
        """
        # 创建工作对象和线程
        self._move_thread = QThread(self)
        self._move_worker = MoveToThreadWorker()

        # 将工作对象移入工作线程
        # 此后 worker 的所有槽函数都在工作线程中执行
        self._move_worker.moveToThread(self._move_thread)

        # ── 信号连接 ──
        # 工作信号 → UI 更新
        self._move_worker.result_ready.connect(self._on_move_result)
        self._move_worker.progress.connect(self._on_move_progress)
        self._move_worker.finished.connect(self._on_move_finished)
        self._move_worker.error.connect(self._on_error)

        # 线程生命周期
        self._move_thread.started.connect(
            lambda: self._move_worker.process_files(self._files)
        )
        # 线程停止时清理 worker
        self._move_thread.finished.connect(self._move_worker.deleteLater)
        self._move_thread.finished.connect(self._move_thread.deleteLater)

        # 启动线程
        self._move_thread.start()
        self._append_log(f"[方式B] 启动 moveToThread，处理 {len(self._files)} 个文件...")
        self.statusBar().showMessage("处理中...")

    def _toggle_pause(self):
        """
        暂停/恢复处理。

        暂停原理：
        - 方式 A：不直接支持暂停（需在 run() 中轮询标志位），此处通过取消+重新启动实现
        - 方式 B：worker.pause() / worker.resume() 控制内部标志位
        """
        self._is_paused = not self._is_paused

        if self._is_paused:
            self.btn_pause.setText("▶ 继续")
            self._append_log("⏸ 已暂停")
            if self._move_worker:
                # moveToThread 方式：调用 worker 的 pause() 槽
                # 槽在工作线程中执行，设置暂停标志
                QMetaObject.invokeMethod(
                    self._move_worker, "pause", Qt.ConnectionType.QueuedConnection
                )
        else:
            self.btn_pause.setText("⏸ 暂停")
            self._append_log("▶ 已恢复")
            if self._move_worker:
                QMetaObject.invokeMethod(
                    self._move_worker, "resume", Qt.ConnectionType.QueuedConnection
                )

    def _cancel_processing(self):
        """取消处理。"""
        self._append_log("⏹ 正在取消...")

        if self._worker_thread:
            self._worker_thread.cancel()
            # 等待线程结束（最多 3 秒）
            if not self._worker_thread.wait(3000):
                self._append_log("警告：线程未在 3 秒内结束，强制终止")
                self._worker_thread.terminate()
                self._worker_thread.wait()

        if self._move_worker:
            QMetaObject.invokeMethod(
                self._move_worker, "cancel", Qt.ConnectionType.QueuedConnection
            )

        self._reset_ui_state()

    def _reset_ui_state(self):
        """重置 UI 状态。"""
        self.btn_start.setEnabled(True)
        self.btn_start.setText("▶ 开始处理")
        self.btn_pause.setEnabled(False)
        self.btn_pause.setText("⏸ 暂停")
        self.btn_cancel.setEnabled(False)
        self._is_paused = False
        self.statusBar().showMessage("就绪")

    # ══════════════════════════════════════════════════════════════════════════
    #  方式 A 回调（信号从工作线程发出，在主线程的槽中执行）
    # ══════════════════════════════════════════════════════════════════════════

    @Slot(str, str)
    def _on_file_processed(self, file_path: str, md5: str):
        """
        文件处理完成回调（主线程）。

        此槽函数在主线程的事件循环中执行，可以安全操作 UI。
        """
        name = os.path.basename(file_path)
        try:
            size = os.path.getsize(file_path)
            mtime = os.path.getmtime(file_path)
            mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
        except OSError:
            size = 0
            mtime_str = ""

        # 找到对应行并更新
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 1)
            if item and item.text() == name:
                self._set_table_row(row, row + 1, name,
                                   self._format_size(size), md5, "完成", mtime_str)
                break

    @Slot(int)
    def _on_progress(self, current: int):
        """进度更新回调（主线程）。"""
        self.progress_bar.setValue(current)
        total = len(self._files)
        self.progress_label.setText(f"处理中：{current} / {total}")
        self.statusBar().showMessage(f"进度: {current}/{total}")

    @Slot(str)
    def _on_error(self, msg: str):
        """错误回调。"""
        self._append_log(f"❌ {msg}")

    @Slot()
    def _on_all_done(self):
        """全部完成回调。"""
        self._append_log("✅ 所有文件处理完成！")
        self._reset_ui_state()
        self.progress_label.setText(f"完成 — 共处理 {len(self._files)} 个文件")

    # ══════════════════════════════════════════════════════════════════════════
    #  方式 B 回调
    # ══════════════════════════════════════════════════════════════════════════

    @Slot(object)
    def _on_move_result(self, result: dict):
        """moveToThread 方式的文件处理结果回调。"""
        row = result.get("index", 0)
        if row < self.table.rowCount():
            self._set_table_row(
                row, row + 1,
                result["name"],
                self._format_size(result["size"]),
                result["md5"],
                "完成",
                ""
            )

    @Slot(int, int)
    def _on_move_progress(self, current: int, total: int):
        """moveToThread 方式的进度回调。"""
        self.progress_bar.setValue(current)
        self.progress_label.setText(f"处理中：{current} / {total}")

    @Slot()
    def _on_move_finished(self):
        """moveToThread 方式完成回调。"""
        if self._move_thread:
            self._move_thread.quit()
            self._move_thread.wait()
        self._on_all_done()

    # ══════════════════════════════════════════════════════════════════════════
    #  辅助方法
    # ══════════════════════════════════════════════════════════════════════════

    def _toggle_mode(self):
        """切换线程模式。"""
        self._use_move_to_thread = not self._use_move_to_thread
        mode_text = "方式B: moveToThread" if self._use_move_to_thread else "方式A: QThread 继承"
        self.mode_btn.setText(mode_text)
        self._append_log(f"切换线程模式 → {mode_text}")

    def _append_log(self, msg: str):
        """添加日志。"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {msg}")
        # 自动滚动到底部
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.log_text.setTextCursor(cursor)

    # ── QRunnable 回调（通过 QMetaObject.invokeMethod 调用） ──

    @Slot(object)
    def _on_runnable_result(self, result: dict):
        """QRunnable 任务完成回调。"""
        idx = result["index"]
        if idx < self.table.rowCount():
            self._set_table_row(
                idx, idx + 1,
                result["name"],
                self._format_size(result["size"]),
                result["md5"],
                "完成",
                ""
            )
        self._append_log(f"[QRunnable] 完成: {result['name']}")

    @Slot(object)
    def _on_runnable_error(self, result: dict):
        """QRunnable 任务错误回调。"""
        idx = result["index"]
        if idx < self.table.rowCount():
            self._set_table_row(
                idx, idx + 1, result["name"], "-", "-", "失败", ""
            )
        self._append_log(f"[QRunnable] ❌ 失败: {result['name']} - {result['error']}")

    # ══════════════════════════════════════════════════════════════════════════
    #  关闭事件
    # ══════════════════════════════════════════════════════════════════════════

    def closeEvent(self, event):
        """
        窗口关闭事件 — 确保线程安全退出。

        如果工作线程仍在运行，先请求取消并等待线程结束。
        这防止了"线程在 QApplication 销毁后仍运行"导致崩溃。
        """
        # 取消正在运行的工作
        if self._worker_thread and self._worker_thread.isRunning():
            self._worker_thread.cancel()
            self._worker_thread.wait(3000)

        if self._move_thread and self._move_thread.isRunning():
            QMetaObject.invokeMethod(
                self._move_worker, "cancel", Qt.ConnectionType.QueuedConnection
            )
            self._move_thread.quit()
            self._move_thread.wait(3000)

        event.accept()


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  QtConcurrent 演示（额外章节）                                               ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

def demo_qtconcurrent():
    """
    QtConcurrent 使用示例。

    QtConcurrent 提供高级并发 API：
    - QtConcurrent.run(func, args)     — 在独立线程中运行函数，返回 QFuture
    - QtConcurrent.map(func, iterable) — 并行映射
    - QtConcurrent.filter(func, iterable) — 并行过滤

    QFuture 代表异步计算的结果，通过 QFutureWatcher 监控进度。
    注意：这是独立演示函数，不集成到主窗口。
    """
    import concurrent.futures

    print("=== QtConcurrent 演示 ===")

    # ── run()：在独立线程中运行函数 ──
    future = QtConcurrent.run(lambda x: x * x, 42)
    # waitForFinished() 阻塞等待结果
    future.waitForFinished()
    print(f"QtConcurrent.run(42²) = {future.result()}")

    # ── map()：并行映射 ──
    data = list(range(1, 11))
    future = QtConcurrent.map(lambda x: x ** 3, data)
    future.waitForFinished()
    print(f"QtConcurrent.map(cube, 1..10) = {future.results()}")

    # ── filter()：并行过滤 ──
    data = list(range(1, 21))
    future = QtConcurrent.filter(lambda x: x % 2 == 0, data)
    future.waitForFinished()
    print(f"QtConcurrent.filter(even, 1..20) = {future.results()}")

    # ── QFutureWatcher：监控异步任务 ──
    # from PySide6.QtCore import QFutureWatcher
    # watcher = QFutureWatcher()
    # watcher.finished.connect(lambda: print("Done!"))
    # watcher.setFuture(future)


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  程序入口                                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

def main():
    """应用程序入口。"""
    app = QApplication(sys.argv)
    app.setApplicationName("文件批量处理工具")
    app.setOrganizationName("PySide6-Course")

    # 设置默认线程池线程数
    QThreadPool.globalInstance().setMaxThreadCount(4)

    window = BatchProcessorWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
