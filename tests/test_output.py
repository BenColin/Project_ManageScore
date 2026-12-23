import pytest
from openpyxl import load_workbook

from managescore import charts, exports, scores
from managescore.errors import UserError


def test_export_exam(conn, tmp_path):
    path = tmp_path / "exam.xlsx"
    exports.export_exam(conn, 1, path)
    book = load_workbook(path)
    assert book.sheetnames == ["大学英语", "信息技术"]
    rows = list(book["信息技术"].values)
    assert rows[0][:4] == ("科目", "信息技术", "平均分", 96)
    assert rows[1][:4] == ("方差", 16, "标准差", 4)
    assert rows[4] == (1, 21199179, "学生乙", 211977, 100)


def test_export_student_skips_exams_not_taken(conn, tmp_path):
    path = tmp_path / "student.xlsx"
    exports.export_student(conn, "21199178", path)
    book = load_workbook(path)
    assert book.sheetnames == ["第1次考试", "第3次考试"]
    assert list(book["第1次考试"].values)[1] == ("大学英语", 78, 3, 3)


def test_export_without_scores_or_with_bad_path(conn, tmp_path):
    with pytest.raises(UserError):
        exports.export_exam(conn, 2, tmp_path / "x.xlsx")
    with pytest.raises(UserError):
        exports.export_student(conn, "99999999", tmp_path / "x.xlsx")
    with pytest.raises(UserError, match="无法写入"):
        exports.export_exam(conn, 1, tmp_path / "missing" / "x.xlsx")


def test_awkward_subject_names_export_as_text(conn, tmp_path):
    name = "=1+1/[a]" + "长" * 40
    scores.add_subject(conn, 2, name)
    scores.save_scores(conn, 2, name, [("21199178", "", "60")])
    exports.export_exam(conn, 2, tmp_path / "x.xlsx")
    sheet = load_workbook(tmp_path / "x.xlsx").active
    assert (sheet["B1"].value, sheet["B1"].data_type) == (name, "s")


def test_charts_are_saved_with_safe_names(conn, tmp_path):
    bar = charts.bar_chart("第1次考试各科平均分", scores.exam_averages(conn, 1))
    line = charts.line_chart("历次大学英语平均分", scores.subject_trend(conn, "大学英语"))
    single = charts.bar_chart("一科", scores.student_exam_scores(conn, "21371001", 1))
    for figure, name in ((bar, "柱状图"), (line, "a/b:c"), (single, "一科")):
        path = charts.save_chart(figure, tmp_path / "pictures", name)
        assert path.parent == tmp_path / "pictures" and path.stat().st_size > 5000
