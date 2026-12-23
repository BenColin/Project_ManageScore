import pytest

from managescore import scores
from managescore.errors import UserError


def test_result_includes_rank(conn):
    assert scores.find_result(conn, "21199178", 1, "大学英语") == scores.Result(78.0, 3, 3)
    assert scores.find_result(conn, "21371001", 1, "信息技术") is None


def test_ties_share_a_rank(conn):
    scores.save_scores(
        conn, 1, "信息技术",
        [("21199178", "", "90"), ("21199179", "", "90"), ("21371001", "", "80")],
    )
    assert [row.rank for row in scores.ranking(conn, 1, "信息技术")] == [1, 1, 3]


def test_statistics(conn):
    assert scores.exam_averages(conn, 1) == [("大学英语", pytest.approx(85.1667, abs=1e-3)), ("信息技术", 96.0)]
    assert scores.subject_trend(conn, "大学英语") == [(1, pytest.approx(85.1667, abs=1e-3)), (3, 81.0)]
    assert scores.student_trend(conn, "21199178", "大学英语") == [(1, 78.0), (3, 81.0)]
    assert scores.student_exam_scores(conn, "21371001", 1) == [("大学英语", 81.5)]


def test_unknown_exam_is_empty_and_creates_nothing(conn):
    assert scores.exam_averages(conn, 99) == []
    assert scores.list_exams(conn) == [1, 2, 3]


def test_add_exam_and_subject(conn):
    scores.add_exam(conn, 4)
    assert scores.add_subject(conn, 4, " 高等数学 ") == "高等数学"
    assert scores.list_subjects(conn, 4) == ["高等数学"]
    for action in (
        lambda: scores.add_exam(conn, 4),
        lambda: scores.add_exam(conn, 0),
        lambda: scores.add_subject(conn, 4, "高等数学"),
        lambda: scores.add_subject(conn, 4, "  "),
    ):
        with pytest.raises(UserError):
            action()


def test_subject_names_are_not_sql(conn):
    name = 'x"; DROP TABLE users; --'
    scores.add_subject(conn, 1, name)
    scores.save_scores(conn, 1, name, [("21199178", "211977", "60")])
    assert scores.find_result(conn, "21199178", 1, name).score == 60
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 6


@pytest.mark.parametrize("bad_row", [
    ("21199179", "", "abc"),
    ("21199179", "", ""),
    ("21199179", "", "-1"),
    ("21199179", "", "nan"),
    ("123", "", "60"),
    ("21199178", "", "60"),                # 学号重复
])
def test_invalid_rows_leave_scores_unchanged(conn, bad_row):
    before = scores.ranking(conn, 1, "大学英语")
    with pytest.raises(UserError, match="第 2 行"):
        scores.save_scores(conn, 1, "大学英语", [("21199178", "", "60"), bad_row])
    assert scores.ranking(conn, 1, "大学英语") == before


@pytest.mark.parametrize("value, text", [(78.0, "78"), (81.5, "81.5"), (100.0, "100"), (85.1667, "85.17"), (0.0, "0")])
def test_format_score(value, text):
    assert scores.format_score(value) == text
