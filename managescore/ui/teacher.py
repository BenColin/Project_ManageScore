"""教师端。"""

import statistics

from PyQt5.QtGui import QBrush

from managescore import charts, exports, scores
from managescore.ui.main_window import ScoreWindow
from managescore.ui.score_editor import ScoreEditor
from managescore.ui.widgets import RED_PEN, fill_row, filter_rows, red_pen_font, set_column_widths


class TeacherWindow(ScoreWindow):
    def __init__(self, conn, user):
        super().__init__(conn, user, "teacher", "成绩管理")
        self.examChartButton.clicked.connect(self._show_exam_chart)
        self.trendChartButton.clicked.connect(self._show_trend_chart)
        self.exportButton.clicked.connect(self._export)
        self.editButton.clicked.connect(self._edit)
        self.search.textChanged.connect(self._filter)
        set_column_widths(self.table, (70, 130, 130, 120))
        self.reload()

    def show_selection(self):
        exam, subject = self.selection
        averages = scores.exam_averages(self.conn, exam)
        self.examChartButton.setEnabled(bool(averages))
        self.exportButton.setEnabled(bool(averages))
        self.trendChartButton.setEnabled(bool(scores.subject_trend(self.conn, subject)))

        rows = scores.ranking(self.conn, exam, subject)
        self.table.setRowCount(len(rows))
        for index, row in enumerate(rows):
            values = (row.rank, row.student, row.name or "未注册", row.class_id, scores.format_score(row.score))
            fill_row(self.table, index, values)
            cell = self.table.item(index, 4)
            cell.setFont(red_pen_font(13))
            cell.setForeground(QBrush(RED_PEN))
        self.tableTitle.setText(f"第{exam}次考试  {subject or ''}" if exam is not None else "成绩")
        self._summary = (
            f"{len(rows)} 人参加，平均 {scores.format_score(statistics.fmean(r.score for r in rows))} 分"
            if rows else "还没有成绩，点击“录入成绩”添加"
        )
        self._filter()

    def _filter(self):
        text = self.search.text().strip()
        shown = filter_rows(self.table, text, columns=(1, 2))
        if text and self.table.rowCount():
            self.summary.setText(f"找到 {shown} 名学生" if shown else f"这场考试没有“{text}”的成绩")
        else:
            self.summary.setText(self._summary)

    def _show_exam_chart(self):
        exam, _ = self.selection
        title = f"第{exam}次考试各科平均分"
        self.show_chart(charts.bar_chart, title, scores.exam_averages(self.conn, exam), f"{title}柱状图")

    def _show_trend_chart(self):
        _, subject = self.selection
        title = f"历次{subject}考试平均分"
        self.show_chart(charts.line_chart, title, scores.subject_trend(self.conn, subject), f"{title}折线图")

    def _export(self):
        exam, _ = self.selection
        self.export(lambda path: exports.export_exam(self.conn, exam, path), f"第{exam}次成绩情况总览.xlsx")

    def _edit(self):
        editor = ScoreEditor(self, self.conn, *self.selection)
        editor.exec_()
        self.reload(*editor.current)
