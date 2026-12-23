"""成绩：查询、统计、录入。"""

import math
from dataclasses import dataclass

from managescore.errors import UserError


@dataclass(frozen=True)
class Result:
    score: float
    rank: int
    total: int


@dataclass(frozen=True)
class RankedScore:
    rank: int
    student: str
    name: str
    class_id: str
    score: float


def format_score(score) -> str:
    return f"{score:.2f}".rstrip("0").rstrip(".")


def list_exams(conn) -> list[int]:
    return [row[0] for row in conn.execute("SELECT number FROM exams ORDER BY number")]


def list_subjects(conn, exam) -> list[str]:
    rows = conn.execute("SELECT name FROM subjects WHERE exam = ? ORDER BY rowid", (exam,))
    return [row[0] for row in rows]


def add_exam(conn, number) -> None:
    if number < 1:
        raise UserError("考试第次应为正整数")
    if number in list_exams(conn):
        raise UserError(f"第 {number} 次考试已存在")
    with conn:
        conn.execute("INSERT INTO exams VALUES (?)", (number,))


def add_subject(conn, exam, name) -> str:
    name = name.strip()
    if not name:
        raise UserError("请输入科目名称")
    if name in list_subjects(conn, exam):
        raise UserError(f"第 {exam} 次考试已有科目“{name}”")
    with conn:
        conn.execute("INSERT INTO subjects VALUES (?, ?)", (exam, name))
    return name


def ranking(conn, exam, subject) -> list[RankedScore]:
    """按成绩从高到低排名，同分同名次。"""
    rows = conn.execute(
        """
        SELECT RANK() OVER (ORDER BY s.score DESC), s.student, COALESCE(u.name, ''),
               s.class_id, s.score
        FROM scores s
        LEFT JOIN users u ON u.role = '学生' AND u.account = s.student
        WHERE s.exam = ? AND s.subject = ?
        ORDER BY s.score DESC, s.student
        """,
        (exam, subject),
    )
    return [RankedScore(*row) for row in rows]


def find_result(conn, student, exam, subject) -> Result | None:
    table = ranking(conn, exam, subject)
    for row in table:
        if row.student == student:
            return Result(row.score, row.rank, len(table))
    return None


def student_exam_scores(conn, student, exam) -> list[tuple[str, float]]:
    """某学生在一次考试中的各科成绩，缺考科目不出现。"""
    return conn.execute(
        "SELECT subject, score FROM scores WHERE student = ? AND exam = ? ORDER BY rowid",
        (student, exam),
    ).fetchall()


def student_trend(conn, student, subject) -> list[tuple[int, float]]:
    return conn.execute(
        "SELECT exam, score FROM scores WHERE student = ? AND subject = ? ORDER BY exam",
        (student, subject),
    ).fetchall()


def exam_averages(conn, exam) -> list[tuple[str, float]]:
    return conn.execute(
        "SELECT subject, AVG(score) FROM scores WHERE exam = ? GROUP BY subject ORDER BY MIN(rowid)",
        (exam,),
    ).fetchall()


def subject_trend(conn, subject) -> list[tuple[int, float]]:
    return conn.execute(
        "SELECT exam, AVG(score) FROM scores WHERE subject = ? GROUP BY exam ORDER BY exam",
        (subject,),
    ).fetchall()


def _parse_row(line, student, class_id, score):
    student, class_id = student.strip(), class_id.strip()
    if len(student) != 8 or not (student.isascii() and student.isdigit()):
        raise UserError(f"第 {line} 行：学号应为 8 位数字")
    try:
        value = float(score)
    except ValueError:
        raise UserError(f"第 {line} 行：成绩应为数字") from None
    if not math.isfinite(value) or value < 0:
        raise UserError(f"第 {line} 行：成绩不能为负数")
    return student, class_id, value


def save_scores(conn, exam, subject, rows) -> None:
    """用 rows 中的 (学号, 班级, 成绩) 文本替换该科目的全部成绩。

    先校验全部行再写入，任何一行有误都不会改动已有成绩。
    """
    parsed = [_parse_row(i, *row) for i, row in enumerate(rows, start=1)]
    seen = set()
    for line, (student, _, _) in enumerate(parsed, start=1):
        if student in seen:
            raise UserError(f"第 {line} 行：学号 {student} 重复")
        seen.add(student)
    with conn:
        conn.execute("DELETE FROM scores WHERE exam = ? AND subject = ?", (exam, subject))
        conn.executemany(
            "INSERT INTO scores VALUES (?, ?, ?, ?, ?)",
            [(exam, subject, *row) for row in parsed],
        )
