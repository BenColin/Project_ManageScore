"""学生端。"""

from managescore import charts, exports, scores
from managescore.ui.main_window import ScoreWindow


class StudentWindow(ScoreWindow):
    def __init__(self, conn, user):
        super().__init__(conn, user, "student", "我的成绩")
        self.examChartButton.clicked.connect(self._show_exam_chart)
        self.trendChartButton.clicked.connect(self._show_trend_chart)
        self.exportButton.clicked.connect(self._export)
        taken = [n for n in scores.list_exams(conn) if self._exam_scores(n)]
        self.exportButton.setEnabled(bool(taken))
        self.reload(exam=taken[-1] if taken else None)

    def _exam_scores(self, exam):
        return scores.student_exam_scores(self.conn, self.user.account, exam)

    def _trend(self, subject):
        return scores.student_trend(self.conn, self.user.account, subject)

    def show_selection(self):
        exam, subject = self.selection
        self.examChartButton.setEnabled(bool(self._exam_scores(exam)))
        self.trendChartButton.setEnabled(bool(self._trend(subject)))
        if exam is None:
            self.sheet.show_message("成绩单", "还没有考试")
        elif subject is None:
            self.sheet.show_message(f"第{exam}次考试", "这次考试还没有录入科目")
        else:
            title = f"第{exam}次考试  {subject}"
            result = scores.find_result(self.conn, self.user.account, exam, subject)
            if result:
                note = f"排名第 {result.rank}，共 {result.total} 人参加"
                self.sheet.show_score(title, scores.format_score(result.score), note)
            else:
                self.sheet.show_message(title, "没有你的成绩，可能是未参加或尚未录入")

    def _show_exam_chart(self):
        exam, _ = self.selection
        self.show_chart(
            charts.bar_chart, f"第{exam}次考试各科成绩", self._exam_scores(exam),
            f"学生{self.user.account}第{exam}次考试各科成绩柱状图",
        )

    def _show_trend_chart(self):
        _, subject = self.selection
        self.show_chart(
            charts.line_chart, f"历次{subject}考试成绩", self._trend(subject),
            f"学生{self.user.account}历次{subject}考试成绩折线图",
        )

    def _export(self):
        self.export(
            lambda path: exports.export_student(self.conn, self.user.account, path),
            f"{self.user.account}成绩总览.xlsx",
        )
