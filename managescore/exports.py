"""导出 Excel 成绩表。"""

import re
import statistics

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from managescore import scores
from managescore.errors import UserError

_HEADER_FONT = Font(bold=True, color="FFFFFF")
_HEADER_FILL = PatternFill("solid", fgColor="0174AB")
_LABEL_FONT = Font(bold=True)


def _number(text):
    """学号、班级能无损转成整数时按数字写入，与旧版导出一致。"""
    return int(text) if text.isascii() and text.isdigit() and str(int(text)) == text else text


def _write_row(sheet, row, values, font=None, fill=None):
    for column, value in enumerate(values, start=1):
        cell = sheet.cell(row, column, value)
        if isinstance(value, str):
            cell.data_type = "s"  # 以 = 开头的文本不当作公式
        cell.alignment = Alignment(horizontal="center")
        if font:
            cell.font = font
        if fill:
            cell.fill = fill


def _add_sheet(workbook, title):
    sheet = workbook.create_sheet(re.sub(r"[\\/*?:\[\]]", "_", title)[:31])
    for column in "ABCDE":
        sheet.column_dimensions[column].width = 14
    return sheet


def _save(workbook, path):
    try:
        workbook.save(path)
    except OSError as error:
        raise UserError("无法写入该文件。请确认位置可用，且文件没有在 Excel 中打开") from error


def export_student(conn, student, path) -> None:
    """导出某学生的全部成绩，每次考试一张表。"""
    workbook = Workbook()
    workbook.remove(workbook.active)
    for exam in scores.list_exams(conn):
        taken = [
            (subject, scores.find_result(conn, student, exam, subject))
            for subject in scores.list_subjects(conn, exam)
        ]
        taken = [(subject, result) for subject, result in taken if result]
        if not taken:
            continue
        sheet = _add_sheet(workbook, f"第{exam}次考试")
        _write_row(sheet, 1, ["科目", "成绩", "排名", "参加人数"], _HEADER_FONT, _HEADER_FILL)
        for row, (subject, result) in enumerate(taken, start=2):
            _write_row(sheet, row, [subject, result.score, result.rank, result.total])
        sheet.freeze_panes = "A2"
    if not workbook.sheetnames:
        raise UserError("还没有可以导出的成绩")
    _save(workbook, path)


def export_exam(conn, exam, path) -> None:
    """导出一次考试的全部成绩，每个科目一张表。"""
    workbook = Workbook()
    workbook.remove(workbook.active)
    for subject in scores.list_subjects(conn, exam):
        table = scores.ranking(conn, exam, subject)
        if not table:
            continue
        values = [row.score for row in table]
        sheet = _add_sheet(workbook, subject)
        _write_row(sheet, 1, ["科目", subject, "平均分", round(statistics.fmean(values), 2)])
        _write_row(
            sheet, 2,
            ["方差", round(statistics.pvariance(values), 2),
             "标准差", round(statistics.pstdev(values), 2)],
        )
        for cell in ("A1", "C1", "A2", "C2"):
            sheet[cell].font = _LABEL_FONT
        _write_row(sheet, 4, ["排名", "学号", "姓名", "班级", "成绩"], _HEADER_FONT, _HEADER_FILL)
        for index, row in enumerate(table, start=5):
            _write_row(
                sheet, index,
                [row.rank, _number(row.student), row.name, _number(row.class_id), row.score],
            )
        sheet.freeze_panes = "A5"
    if not workbook.sheetnames:
        raise UserError(f"第 {exam} 次考试还没有成绩")
    _save(workbook, path)
