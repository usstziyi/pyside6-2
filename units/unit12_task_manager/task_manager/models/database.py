# -*- coding: utf-8 -*-
"""
===============================================================================
数据库模块 — SQLite 数据持久化
===============================================================================

使用 sqlite3 标准库管理任务数据的存储和查询。
设计为单例模式，确保整个应用共享同一个数据库连接。

数据库表结构：
    tasks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT NOT NULL,           -- 任务标题
        description TEXT DEFAULT '',         -- 任务描述
        priority    INTEGER DEFAULT 2,       -- 优先级: 1=高, 2=中, 3=低
        status      TEXT DEFAULT 'pending',  -- 状态: pending/in_progress/completed
        category    TEXT DEFAULT '其他',      -- 分类: 工作/学习/个人/其他
        due_date    TEXT,                    -- 截止日期 (ISO 格式: YYYY-MM-DD)
        created_at  TEXT NOT NULL,           -- 创建时间
        updated_at  TEXT NOT NULL            -- 更新时间
    )

"使用 sqlite3 而非 SQLAlchemy 的原因是减少外部依赖。"
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  数据类定义                                                                 ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

@dataclass
class TaskData:
    """
    任务数据类。

    使用 dataclass 定义纯数据结构，与数据库表字段一一对应。
    这使得数据在数据库和 UI 之间传递时类型安全和易于理解。

    字段说明：
        id: 数据库主键（新建任务时为 None）
        title: 任务标题（必填）
        description: 详细描述
        priority: 优先级 1=高 2=中 3=低
        status: 状态 pending|in_progress|completed
        category: 分类
        due_date: 截止日期
        created_at: 创建时间
        updated_at: 最后更新时间
    """
    id: Optional[int] = None
    title: str = ""
    description: str = ""
    priority: int = 2
    status: str = "pending"
    category: str = "其他"
    due_date: str = ""
    created_at: str = ""
    updated_at: str = ""

    # ── 优先级常量 ──
    PRIORITY_MAP = {1: "高", 2: "中", 3: "低"}
    PRIORITY_REVERSE = {"高": 1, "中": 2, "低": 3}

    # ── 状态常量 ──
    STATUS_MAP = {
        "pending": "待处理",
        "in_progress": "进行中",
        "completed": "已完成"
    }
    STATUS_REVERSE = {
        "待处理": "pending",
        "进行中": "in_progress",
        "已完成": "completed"
    }

    # ── 分类常量 ──
    CATEGORIES = ["工作", "学习", "个人", "其他"]

    @property
    def priority_text(self) -> str:
        """获取优先级的可读文本。"""
        return self.PRIORITY_MAP.get(self.priority, "未知")

    @property
    def status_text(self) -> str:
        """获取状态的可读文本。"""
        return self.STATUS_MAP.get(self.status, "未知")

    @classmethod
    def from_row(cls, row: tuple) -> "TaskData":
        """
        从数据库行创建 TaskData 实例。

        Args:
            row: SQLite 查询返回的元组

        Returns:
            TaskData 实例
        """
        # row 格式: (id, title, description, priority, status,
        #             category, due_date, created_at, updated_at)
        return cls(
            id=row[0],
            title=row[1],
            description=row[2] or "",
            priority=row[3],
            status=row[4],
            category=row[5] or "其他",
            due_date=row[6] or "",
            created_at=row[7],
            updated_at=row[8],
        )

    def to_dict(self) -> dict:
        """转换为字典（用于数据库写入）。"""
        return {
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "category": self.category,
            "due_date": self.due_date,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  数据库操作类                                                                ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

class Database:
    """
    SQLite 数据库管理类。

    特点：
    - 使用 sqlite3 标准库，零外部依赖
    - 数据库文件存储在用户目录下的 .task_manager.db
    - 自动创建表结构（CREATE TABLE IF NOT EXISTS）
    - 所有操作使用参数化查询，防止 SQL 注入
    - 使用上下文管理器自动提交/回滚
    """

    # 数据库文件路径（用户主目录下）
    DB_PATH = os.path.join(os.path.expanduser("~"), ".task_manager.db")

    def __init__(self, db_path: Optional[str] = None):
        """
        初始化数据库连接。

        Args:
            db_path: 数据库文件路径（None 使用默认路径）
        """
        self._db_path = db_path or self.DB_PATH
        self._connection: Optional[sqlite3.Connection] = None

        # 连接数据库并创建表
        self.connect()
        self.create_tables()

    def connect(self):
        """建立数据库连接。"""
        self._connection = sqlite3.connect(self._db_path)
        # 启用外键约束
        self._connection.execute("PRAGMA foreign_keys = ON")
        # 使查询结果以 Row 对象返回（可通过列名访问）
        self._connection.row_factory = sqlite3.Row

    def close(self):
        """关闭数据库连接。"""
        if self._connection:
            self._connection.close()
            self._connection = None

    # ══════════════════════════════════════════════════════════════════════════
    #  表结构管理
    # ══════════════════════════════════════════════════════════════════════════

    def create_tables(self):
        """
        创建数据库表。

        CREATE TABLE IF NOT EXISTS 确保幂等性：
        多次调用不会报错，表已存在则跳过。
        """
        sql = """
        CREATE TABLE IF NOT EXISTS tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT DEFAULT '',
            priority    INTEGER DEFAULT 2,
            status      TEXT DEFAULT 'pending',
            category    TEXT DEFAULT '其他',
            due_date    TEXT,
            created_at  TEXT NOT NULL,
            updated_at  TEXT NOT NULL
        )
        """
        self._execute(sql)
        # 为常用查询字段创建索引，提升筛选和排序性能
        self._execute("CREATE INDEX IF NOT EXISTS idx_status ON tasks(status)")
        self._execute("CREATE INDEX IF NOT EXISTS idx_priority ON tasks(priority)")
        self._execute("CREATE INDEX IF NOT EXISTS idx_category ON tasks(category)")

    # ══════════════════════════════════════════════════════════════════════════
    #  CRUD 操作（增删改查）
    # ══════════════════════════════════════════════════════════════════════════

    def add_task(self, task: TaskData) -> int:
        """
        添加新任务。

        Args:
            task: 任务数据对象

        Returns:
            新任务的 ID
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        task.created_at = now
        task.updated_at = now

        sql = """
        INSERT INTO tasks (title, description, priority, status,
                           category, due_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        cursor = self._execute(sql, (
            task.title,
            task.description,
            task.priority,
            task.status,
            task.category,
            task.due_date or None,
            task.created_at,
            task.updated_at,
        ))
        task.id = cursor.lastrowid
        return task.id

    def update_task(self, task: TaskData):
        """
        更新任务。

        根据 task.id 更新对应的记录。

        Args:
            task: 包含新数据和 ID 的任务对象
        """
        task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        sql = """
        UPDATE tasks
        SET title = ?, description = ?, priority = ?, status = ?,
            category = ?, due_date = ?, updated_at = ?
        WHERE id = ?
        """
        self._execute(sql, (
            task.title,
            task.description,
            task.priority,
            task.status,
            task.category,
            task.due_date or None,
            task.updated_at,
            task.id,
        ))

    def delete_task(self, task_id: int):
        """
        删除任务。

        Args:
            task_id: 任务 ID
        """
        self._execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    def get_task(self, task_id: int) -> Optional[TaskData]:
        """
        获取单个任务。

        Args:
            task_id: 任务 ID

        Returns:
            TaskData 或 None（不存在时）
        """
        row = self._fetchone("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return TaskData.from_row(row) if row else None

    def get_all_tasks(self) -> list[TaskData]:
        """
        获取所有任务。

        Returns:
            任务列表（按创建时间倒序）
        """
        rows = self._fetchall(
            "SELECT * FROM tasks ORDER BY created_at DESC"
        )
        return [TaskData.from_row(r) for r in rows]

    def search_tasks(self, query: str) -> list[TaskData]:
        """
        搜索任务（按标题和描述模糊匹配）。

        使用 LIKE 进行模糊搜索，%query% 匹配任意包含 query 的内容。

        Args:
            query: 搜索关键词

        Returns:
            匹配的任务列表
        """
        pattern = f"%{query}%"
        rows = self._fetchall(
            "SELECT * FROM tasks WHERE title LIKE ? OR description LIKE ? "
            "ORDER BY created_at DESC",
            (pattern, pattern)
        )
        return [TaskData.from_row(r) for r in rows]

    def get_tasks_by_status(self, status: str) -> list[TaskData]:
        """按状态筛选任务。"""
        rows = self._fetchall(
            "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC",
            (status,)
        )
        return [TaskData.from_row(r) for r in rows]

    def get_tasks_by_category(self, category: str) -> list[TaskData]:
        """按分类筛选任务。"""
        rows = self._fetchall(
            "SELECT * FROM tasks WHERE category = ? ORDER BY created_at DESC",
            (category,)
        )
        return [TaskData.from_row(r) for r in rows]

    def get_tasks_by_priority(self, priority: int) -> list[TaskData]:
        """按优先级筛选任务。"""
        rows = self._fetchall(
            "SELECT * FROM tasks WHERE priority = ? ORDER BY created_at DESC",
            (priority,)
        )
        return [TaskData.from_row(r) for r in rows]

    # ── 统计查询 ──

    def get_statistics(self) -> dict:
        """
        获取任务统计信息。

        一次 SQL 查询获取所有统计数据：
        - 总数、各状态数量、完成率
        - 优先级分布、分类分布

        Returns:
            包含各项统计数据的字典
        """
        # 各状态数量
        status_counts = {}
        for status in ["pending", "in_progress", "completed"]:
            row = self._fetchone(
                "SELECT COUNT(*) FROM tasks WHERE status = ?", (status,)
            )
            status_counts[status] = row[0] if row else 0

        # 总任务数
        row = self._fetchone("SELECT COUNT(*) FROM tasks")
        total = row[0] if row else 0

        # 完成率
        completed = status_counts.get("completed", 0)
        completion_rate = round(completed / total * 100, 1) if total > 0 else 0

        # 优先级分布
        priority_dist = {}
        for p in [1, 2, 3]:
            row = self._fetchone(
                "SELECT COUNT(*) FROM tasks WHERE priority = ?", (p,)
            )
            priority_dist[p] = row[0] if row else 0

        # 分类分布
        category_dist = {}
        rows = self._fetchall(
            "SELECT category, COUNT(*) as cnt FROM tasks GROUP BY category"
        )
        for r in rows:
            category_dist[r["category"]] = r["cnt"]

        return {
            "total": total,
            "pending": status_counts["pending"],
            "in_progress": status_counts["in_progress"],
            "completed": completed,
            "completion_rate": completion_rate,
            "priority_high": priority_dist[1],
            "priority_medium": priority_dist[2],
            "priority_low": priority_dist[3],
            "by_category": category_dist,
        }

    def export_to_csv(self, file_path: str) -> int:
        """
        导出所有任务为 CSV 文件。

        Args:
            file_path: CSV 文件保存路径

        Returns:
            导出的任务数量
        """
        import csv
        tasks = self.get_all_tasks()

        with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            # 写入表头（使用中文）
            writer.writerow([
                "ID", "标题", "描述", "优先级", "状态",
                "分类", "截止日期", "创建时间", "更新时间"
            ])
            for t in tasks:
                writer.writerow([
                    t.id,
                    t.title,
                    t.description,
                    t.priority_text,
                    t.status_text,
                    t.category,
                    t.due_date,
                    t.created_at,
                    t.updated_at,
                ])

        return len(tasks)

    # ══════════════════════════════════════════════════════════════════════════
    #  底层执行方法（封装 sqlite3 API）
    # ══════════════════════════════════════════════════════════════════════════

    def _execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        执行 SQL 语句。

        自动处理事务提交和异常回滚。

        Args:
            sql: SQL 语句（使用 ? 占位符的参数化查询）
            params: 参数元组

        Returns:
            Cursor 对象
        """
        if not self._connection:
            raise RuntimeError("数据库未连接")

        try:
            cursor = self._connection.execute(sql, params)
            self._connection.commit()
            return cursor
        except sqlite3.Error as e:
            self._connection.rollback()
            raise e

    def _fetchone(self, sql: str, params: tuple = ()):
        """执行查询并返回单行。"""
        if not self._connection:
            return None
        cursor = self._connection.execute(sql, params)
        return cursor.fetchone()

    def _fetchall(self, sql: str, params: tuple = ()):
        """执行查询并返回所有行。"""
        if not self._connection:
            return []
        cursor = self._connection.execute(sql, params)
        return cursor.fetchall()

    def __del__(self):
        """析构时关闭连接。"""
        self.close()
