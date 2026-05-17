# -*- coding: utf-8 -*-
"""
===============================================================================
任务对话框 (TaskDialog)
===============================================================================

用于添加和编辑任务的模态对话框。

功能：
  - 添加模式：创建新任务
  - 编辑模式：修改已有任务
  - 表单验证：标题不能为空
  - 字段：
    · 标题（必填，QLineEdit）
    · 描述（可选，QTextEdit）
    · 优先级（QComboBox：高/中/低）
    · 状态（QComboBox：待处理/进行中/已完成）
    · 分类（QComboBox：工作/学习/个人/其他）
    · 截止日期（QDateEdit）

设计：
  - 模态对话框：exec() 阻塞父窗口
  - 使用 QFormLayout 整齐排列标签和输入框
  - 通过 get_task_data() 获取填写的数据
"""

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDateEdit,
    QPushButton,
    QDialogButtonBox,
    QMessageBox,
    QLabel,
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont
from typing import Optional

from task_manager.models.database import TaskData


class TaskDialog(QDialog):
    """
    添加/编辑任务对话框。

    使用示例：
        # 添加模式
        dialog = TaskDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            task_data = dialog.get_task_data()

        # 编辑模式
        dialog = TaskDialog(parent=self, task=existing_task)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_task_data()
    """

    def __init__(self, parent=None, task: Optional[TaskData] = None):
        """
        初始化对话框。

        Args:
            parent: 父窗口
            task: 要编辑的任务（None 表示添加模式）
        """
        super().__init__(parent)

        self._task = task
        self._is_edit = task is not None

        # 窗口设置
        self.setWindowTitle("编辑任务" if self._is_edit else "新建任务")
        self.setMinimumSize(450, 500)
        self.setModal(True)

        self._setup_ui()

        # 编辑模式：预填数据
        if self._is_edit:
            self._load_task_data()

    def _setup_ui(self):
        """构建对话框 UI。"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # ── 标题 ──
        title_text = "✏️ 编辑任务" if self._is_edit else "➕ 新建任务"
        title_label = QLabel(title_text)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        layout.addSpacing(8)

        # ── 表单布局 ──
        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # 标题（必填）
        self._title_edit = QLineEdit()
        self._title_edit.setPlaceholderText("请输入任务标题...")
        self._title_edit.setMinimumHeight(36)
        form.addRow("标题 *：", self._title_edit)

        # 描述
        self._desc_edit = QTextEdit()
        self._desc_edit.setPlaceholderText("请输入任务描述（可选）...")
        self._desc_edit.setMaximumHeight(100)
        form.addRow("描述：", self._desc_edit)

        # 优先级
        self._priority_combo = QComboBox()
        self._priority_combo.addItems(["高", "中", "低"])
        self._priority_combo.setCurrentIndex(1)  # 默认"中"
        form.addRow("优先级：", self._priority_combo)

        # 状态（添加模式固定为"待处理"）
        self._status_combo = QComboBox()
        self._status_combo.addItems(["待处理", "进行中", "已完成"])
        if not self._is_edit:
            self._status_combo.setEnabled(False)  # 添加模式不可改状态
        form.addRow("状态：", self._status_combo)

        # 分类
        self._category_combo = QComboBox()
        self._category_combo.addItems(["工作", "学习", "个人", "其他"])
        form.addRow("分类：", self._category_combo)

        # 截止日期
        self._due_date = QDateEdit()
        self._due_date.setCalendarPopup(True)  # 点击弹出日历
        self._due_date.setDate(QDate.currentDate().addDays(7))  # 默认一周后
        self._due_date.setMinimumDate(QDate.currentDate())  # 不能早于今天
        # 允许清空日期
        self._due_date.setSpecialValueText("不设置")
        self._due_date.setMinimumDate(QDate(2000, 1, 1))  # 支持清空
        form.addRow("截止日期：", self._due_date)

        layout.addLayout(form)
        layout.addStretch()

        # ── 按钮组 ──
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setObjectName("btnPrimary")
        save_btn.clicked.connect(self._on_save)
        save_btn.setDefault(True)  # 回车键触发
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

    def _load_task_data(self):
        """编辑模式：用已有数据填充表单。"""
        if not self._task:
            return

        self._title_edit.setText(self._task.title)
        self._desc_edit.setPlainText(self._task.description)

        # 优先级
        priority_map = {1: 0, 2: 1, 3: 2}
        self._priority_combo.setCurrentIndex(
            priority_map.get(self._task.priority, 1)
        )

        # 状态
        status_map = {"pending": 0, "in_progress": 1, "completed": 2}
        self._status_combo.setCurrentIndex(
            status_map.get(self._task.status, 0)
        )

        # 分类
        cat_index = self._category_combo.findText(self._task.category)
        if cat_index >= 0:
            self._category_combo.setCurrentIndex(cat_index)

        # 截止日期
        if self._task.due_date:
            try:
                dt = QDate.fromString(self._task.due_date, "yyyy-MM-dd")
                if dt.isValid():
                    self._due_date.setDate(dt)
            except Exception:
                pass

    def _on_save(self):
        """
        保存按钮点击处理。

        验证标题非空后接受对话框。
        """
        title = self._title_edit.text().strip()
        if not title:
            QMessageBox.warning(
                self,
                "输入错误",
                "任务标题不能为空！"
            )
            self._title_edit.setFocus()
            return

        self.accept()

    def get_task_data(self) -> TaskData:
        """
        获取对话框中的数据。

        调用时机：exec() 返回 Accepted 后。

        Returns:
            包含表单数据的 TaskData 对象
        """
        # 解析优先级
        priority_map = {"高": 1, "中": 2, "低": 3}
        priority = priority_map.get(
            self._priority_combo.currentText(), 2
        )

        # 解析状态
        status_map = {"待处理": "pending", "进行中": "in_progress", "已完成": "completed"}
        status = status_map.get(
            self._status_combo.currentText(), "pending"
        )

        # 解析日期
        due_date = ""
        if self._due_date.date() >= QDate(2000, 1, 2):  # 不是"不设置"
            due_date = self._due_date.date().toString("yyyy-MM-dd")

        return TaskData(
            id=self._task.id if self._task else None,
            title=self._title_edit.text().strip(),
            description=self._desc_edit.toPlainText().strip(),
            priority=priority,
            status=status,
            category=self._category_combo.currentText(),
            due_date=due_date,
            created_at=self._task.created_at if self._task else "",
            updated_at=self._task.updated_at if self._task else "",
        )
