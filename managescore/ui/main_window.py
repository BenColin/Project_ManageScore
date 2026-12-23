"""学生端、教师端、管理员端共用的部分。"""

from PyQt5.QtCore import QSignalBlocker, pyqtSignal
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QWidget

from managescore import charts, paths, scores
from managescore.errors import UserError
from managescore.ui.widgets import ChartDialog, change_own_password, icon, load_form


class MainWindow(QWidget):
    logged_out = pyqtSignal()

    def __init__(self, conn, user, form, title):
        super().__init__()
        self.conn, self.user = conn, user
        load_form(self, form)
        self.setWindowIcon(icon(form))
        self.header.set_user(title, user)
        self.header.logout_requested.connect(self.logged_out)
        self.header.password_requested.connect(self.change_password)

    def change_password(self):
        return change_own_password(self, self.conn, self.user)


class ScoreWindow(MainWindow):
    """带“考试 / 科目”选择框的窗口。子类实现 show_selection() 响应选择变化。"""

    def __init__(self, conn, user, form, title):
        super().__init__(conn, user, form, title)
        self.exam.currentIndexChanged.connect(self._exam_changed)
        self.subject.currentIndexChanged.connect(lambda _: self.show_selection())
        self.exam.setFocus()

    @property
    def selection(self):
        """(考试第次, 科目)，没有可选项时对应位置为 None。"""
        return self.exam.currentData(), self.subject.currentText() or None

    def reload(self, exam=None, subject=None):
        """重新读取考试和科目，尽量选中指定项，默认选中最近一次有科目的考试。"""
        exams = scores.list_exams(self.conn)
        if exam not in exams:
            exam = next((n for n in reversed(exams) if scores.list_subjects(self.conn, n)), None)
        with QSignalBlocker(self.exam):
            self.exam.clear()
            for number in exams:
                self.exam.addItem(f"第{number}次考试", number)
            self.exam.setCurrentIndex(exams.index(exam) if exam in exams else -1)
        self._exam_changed(subject=subject)

    def _exam_changed(self, _index=None, subject=None):
        exam = self.exam.currentData()
        subject = subject or self.subject.currentText()
        subjects = scores.list_subjects(self.conn, exam) if exam is not None else []
        with QSignalBlocker(self.subject):
            self.subject.clear()
            self.subject.addItems(subjects)
            self.subject.setCurrentIndex(max(self.subject.findText(subject), 0) if subjects else -1)
        self.subject.setEnabled(bool(subjects))
        self.show_selection()

    def show_selection(self):
        raise NotImplementedError

    def show_chart(self, draw, title, data, file_name):
        figure = draw(title, data)
        try:
            path = charts.save_chart(figure, paths.picture_dir(), file_name)
        except OSError as error:
            QMessageBox.warning(self, "保存图表", f"图表无法保存：{error}")
            return
        ChartDialog(self, title, figure, path).exec_()

    def export(self, export, default_name):
        path, _ = QFileDialog.getSaveFileName(self, "导出成绩", default_name, "Excel 工作簿 (*.xlsx)")
        if not path:
            return
        try:
            export(path)
        except UserError as error:
            QMessageBox.warning(self, "导出成绩", str(error))
        else:
            QMessageBox.information(self, "导出成绩", f"已导出到 {path}")
