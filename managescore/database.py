"""SQLite 数据库：建表、首次写入样例数据、打开连接。"""

import sqlite3
from pathlib import Path

from managescore import sample_data
from managescore.passwords import hash_password

SCHEMA_VERSION = 1

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    role          TEXT NOT NULL CHECK (role IN ('学生', '教师', '管理员')),
    account       TEXT NOT NULL,
    class_id      TEXT NOT NULL DEFAULT '',
    name          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    PRIMARY KEY (role, account)
);
CREATE TABLE IF NOT EXISTS licenses (
    code     TEXT PRIMARY KEY,
    role     TEXT NOT NULL CHECK (role IN ('学生', '教师')),
    class_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS exams (
    number INTEGER PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS subjects (
    exam INTEGER NOT NULL REFERENCES exams (number),
    name TEXT NOT NULL,
    PRIMARY KEY (exam, name)
);
CREATE TABLE IF NOT EXISTS scores (
    exam     INTEGER NOT NULL,
    subject  TEXT NOT NULL,
    student  TEXT NOT NULL,
    class_id TEXT NOT NULL DEFAULT '',
    score    REAL NOT NULL,
    PRIMARY KEY (exam, subject, student),
    FOREIGN KEY (exam, subject) REFERENCES subjects (exam, name)
);
"""


def connect(path) -> sqlite3.Connection:
    """打开数据库并确保表结构存在，不写入任何数据。"""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_SCHEMA)
    return conn


def is_initialized(conn) -> bool:
    return conn.execute("PRAGMA user_version").fetchone()[0] >= SCHEMA_VERSION


def mark_initialized(conn) -> None:
    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def add_default_admin(conn) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO users VALUES ('管理员', ?, '', '系统管理员', ?)",
        (
            sample_data.DEFAULT_ADMIN_ACCOUNT,
            hash_password(sample_data.DEFAULT_ADMIN_PASSWORD),
        ),
    )


def add_scores(conn, rows) -> None:
    """写入 (考试第次, 科目, 学号, 班级, 成绩)，按需补建考试和科目。"""
    rows = list(rows)
    conn.executemany("INSERT OR IGNORE INTO exams VALUES (?)", [(r[0],) for r in rows])
    conn.executemany("INSERT OR IGNORE INTO subjects VALUES (?, ?)", [r[:2] for r in rows])
    conn.executemany("INSERT INTO scores VALUES (?, ?, ?, ?, ?)", rows)


def _add_sample_data(conn) -> None:
    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?)",
        [(*row[:4], hash_password(row[4])) for row in sample_data.USERS],
    )
    conn.executemany("INSERT INTO licenses VALUES (?, ?, ?)", sample_data.LICENSES)
    conn.executemany("INSERT INTO exams VALUES (?)", [(n,) for n in sample_data.EXAMS])
    add_scores(conn, sample_data.SCORES)


def open_database(path) -> sqlite3.Connection:
    """打开数据库；第一次打开时写入默认管理员和样例数据。"""
    conn = connect(path)
    if not is_initialized(conn):
        with conn:
            add_default_admin(conn)
            _add_sample_data(conn)
            mark_initialized(conn)
    return conn
