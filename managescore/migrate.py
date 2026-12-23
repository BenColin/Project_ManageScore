"""把 0.0.2 及更早版本的数据迁移到新数据库，旧文件只读不改。

程序启动时若发现旧数据而没有新数据库，会自动迁移；也可以手动执行：
    python -m managescore.migrate <旧 data 目录> <新数据库路径>
"""

import re
import sqlite3
import sys
from pathlib import Path

from managescore import database
from managescore.errors import UserError
from managescore.passwords import hash_password

_SCORE_FILE = re.compile(r"scoredb_time(\d+)\.db")


def has_legacy_data(directory) -> bool:
    return (Path(directory) / "registry.sqlite").is_file()


def _read(path, query):
    conn = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        return conn.execute(query).fetchall()
    finally:
        conn.close()


def _tables(path):
    return [row[0] for row in _read(path, "SELECT name FROM sqlite_master WHERE type = 'table'")]


def _text(value) -> str:
    return "" if value is None else str(value)


def _copy(source, conn) -> int:
    """复制全部旧数据，返回跳过的不完整成绩行数。"""
    for role in ("学生", "教师"):
        rows = _read(source / "registry.sqlite", f'SELECT id, class, name, key FROM "{role}"')
        conn.executemany(
            "INSERT INTO users VALUES (?, ?, ?, ?, ?)",
            [(role, _text(i), _text(c), _text(n), hash_password(_text(k))) for i, c, n, k in rows],
        )
    licenses = source / "lcs.db"
    if licenses.is_file():
        rows = _read(licenses, "SELECT LCS, STATUS, CLASS FROM License")
        conn.executemany("INSERT INTO licenses VALUES (?, ?, ?)", rows)
    exams = source / "text_name.db"
    if exams.is_file():
        rows = _read(exams, "SELECT id FROM ename WHERE id IS NOT NULL")
        conn.executemany("INSERT OR IGNORE INTO exams VALUES (?)", rows)

    skipped = 0
    for path in sorted(source.iterdir()):
        match = _SCORE_FILE.fullmatch(path.name)
        if not match:
            continue
        exam = int(match[1])
        conn.execute("INSERT OR IGNORE INTO exams VALUES (?)", (exam,))
        for subject in _tables(path):
            conn.execute("INSERT OR IGNORE INTO subjects VALUES (?, ?)", (exam, subject))
            quoted = subject.replace('"', '""')
            rows = _read(path, f'SELECT id, class, score FROM "{quoted}" ORDER BY rowid')
            valid = [r for r in rows if r[0] is not None and isinstance(r[2], (int, float))]
            skipped += len(rows) - len(valid)
            database.add_scores(conn, [(exam, subject, _text(i), _text(c), s) for i, c, s in valid])
    return skipped


def migrate(source, target) -> int:
    """迁移到尚不存在的 target。先写临时文件，成功后再改名，中途失败不留半成品。"""
    source, target = Path(source), Path(target)
    if not has_legacy_data(source):
        raise UserError(f"{source} 中没有旧版数据（缺少 registry.sqlite）")
    if target.exists():
        raise UserError(f"{target} 已存在，未做任何改动")
    partial = target.with_name(target.name + ".partial")
    partial.unlink(missing_ok=True)
    conn = database.connect(partial)
    try:
        with conn:
            database.add_default_admin(conn)
            skipped = _copy(source, conn)
            database.mark_initialized(conn)
    except BaseException:
        conn.close()
        partial.unlink()
        raise
    conn.close()
    partial.rename(target)
    return skipped


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        skipped_rows = migrate(sys.argv[1], sys.argv[2])
    except UserError as error:
        sys.exit(str(error))
    print(f"迁移完成：{sys.argv[2]}，跳过 {skipped_rows} 行不完整的成绩")
