import sqlite3

import pytest

from managescore import accounts, migrate, sample_data, scores
from managescore.database import open_database
from managescore.errors import UserError


@pytest.fixture
def legacy(tmp_path):
    """按 0.0.2 的格式生成一份旧数据。"""
    directory = tmp_path / "旧 data"
    directory.mkdir()

    def write(name, *statements):
        conn = sqlite3.connect(directory / name)
        with conn:
            for sql, rows in statements:
                conn.execute(sql) if rows is None else conn.executemany(sql, rows)
        conn.close()

    write("registry.sqlite", *[
        statement
        for role in ("学生", "教师")
        for statement in (
            (f"CREATE TABLE {role} (id int primary key, class int, name varchar(30), key text)", None),
            (f"INSERT INTO {role} VALUES (?, ?, ?, ?)", [r[1:] for r in sample_data.USERS if r[0] == role]),
        )
    ])
    write("lcs.db",
          ("CREATE TABLE License (LCS TEXT PRIMARY KEY, CLASS TEXT, STATUS TEXT)", None),
          ("INSERT INTO License VALUES (?, ?, ?)", [(c, k, r) for c, r, k in sample_data.LICENSES]))
    write("text_name.db",
          ("CREATE TABLE ename (id int primary key)", None),
          ("INSERT INTO ename VALUES (?)", [(1,), (2,)]))
    write("scoredb_time1.db",
          ("CREATE TABLE 大学英语 (id int primary key, class int, score float)", None),
          ("INSERT INTO 大学英语 VALUES (?, ?, ?)",
           [(21199178, 211977, 78), (21199179, 211977, 96), (21371001, 213711, None), (None, None, None)]))
    (directory / "scoredb_time2.db").touch()
    (directory / "scoredb_time3.sqlite").touch()
    return directory


def test_migrate(legacy, tmp_path):
    before = {p.name: p.read_bytes() for p in legacy.iterdir()}
    target = tmp_path / "managescore.db"
    assert migrate.migrate(legacy, target) == 2
    assert {p.name: p.read_bytes() for p in legacy.iterdir()} == before

    conn = open_database(target)
    assert accounts.login(conn, "学生", "21199178", "studentA1").class_id == "211977"
    assert accounts.login(conn, "管理员", "admin", "admin123")
    assert scores.list_exams(conn) == [1, 2]
    assert scores.find_result(conn, "21199178", 1, "大学英语") == scores.Result(78.0, 2, 2)
    conn.close()


def test_migrate_never_overwrites(legacy, tmp_path):
    target = tmp_path / "managescore.db"
    target.write_text("keep")
    with pytest.raises(UserError, match="已存在"):
        migrate.migrate(legacy, target)
    assert target.read_text() == "keep"


def test_failed_migration_leaves_no_file(legacy, tmp_path):
    (legacy / "lcs.db").write_text("not a database" * 100)
    with pytest.raises(sqlite3.DatabaseError):
        migrate.migrate(legacy, tmp_path / "managescore.db")
    assert not list(tmp_path.glob("managescore.db*"))


def test_reopening_does_not_reseed(tmp_path):
    path = tmp_path / "managescore.db"
    conn = open_database(path)
    with conn:
        conn.execute("DELETE FROM users WHERE role = '学生'")
    conn.close()
    conn = open_database(path)
    assert {u.role for u in accounts.list_users(conn)} == {"教师"}
    conn.close()
