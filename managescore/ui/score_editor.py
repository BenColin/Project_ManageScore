"""教师录入成绩的对话框。修改只在点击“保存成绩”后写入。"""

from PyQt5.QtCore import QSignalBlocker
from PyQt5.QtWidgets import QDialog, QInputDialog, QMessageBox

from managescore import scores
from managescore.errors import UserError
from managescore.ui.widgets import fill_row, load_form, set_column_widths


class ScoreEditor(QDialog):
    def __init__(self, parent, conn, exam=None, subject=None):
        super().__init__(parent)
        self._conn = conn
        self._dirty = False
        self.current = (exam, subject)
        load_form(self, "score_editor")
        set_column_widths(self.table, (200, 200))
        self.exam.activated.connect(lambda _: self._switch(self.exam.currentData(), None))
        self.subject.activated.connect(lambda _: self._switch(self.current[0], self.subject.currentText()))
        self.addExamButton.clicked.connect(self._add_exam)
        self.addSubjectButton.clicked.connect(self._add_subject)
        self.addRowButton.clicked.connect(self._add_row)
        self.deleteRowButton.clicked.connect(self._delete_rows)
        self.saveButton.clicked.connect(self._save)
        self.table.itemChanged.connect(self._mark_dirty)
        self._load(exam, subject)

    def _load(self, exam, subject):
        """显示指定考试和科目；科目为空时选第一个。"""
        exams = scores.list_exams(self._conn)
        subjects = scores.list_subjects(self._conn, exam)
        if subject not in subjects:
            subject = subjects[0] if subjects else None
        self.current = (exam, subject)
        with QSignalBlocker(self.exam), QSignalBlocker(self.subject), QSignalBlocker(self.table):
            self.exam.clear()
            for number in exams:
                self.exam.addItem(f"第{number}次考试", number)
            self.exam.setCurrentIndex(exams.index(exam) if exam in exams else -1)
            self.subject.clear()
            self.subject.addItems(subjects)
            self.subject.setCurrentIndex(subjects.index(subject) if subject else -1)
            rows = scores.ranking(self._conn, exam, subject)
            self.table.setRowCount(len(rows))
            for index, row in enumerate(rows):
                fill_row(self.table, index, (row.student, row.class_id, scores.format_score(row.score)))
        self._dirty = False
        self.subject.setEnabled(bool(subjects))
        self.addSubjectButton.setEnabled(exam is not None)
        for widget in (self.table, self.addRowButton, self.deleteRowButton, self.saveButton):
            widget.setEnabled(subject is not None)
        self._say("" if subject else "请先新建科目" if exam is not None else "请先新建考试")

    def _say(self, text, error=False):
        self.message.setText(text)
        self.message.setProperty("kind", "error" if error else "muted")
        self.message.style().polish(self.message)

    def _mark_dirty(self):
        self._dirty = True
        self._say("有未保存的修改")

    def _can_leave(self) -> bool:
        """有未保存的修改时询问用户，返回是否可以离开当前表。"""
        if not self._dirty:
            return True
        box = QMessageBox(QMessageBox.Question, "录入成绩", "当前成绩有未保存的修改，要保存吗？", parent=self)
        save = box.addButton("保存成绩", QMessageBox.AcceptRole)
        discard = box.addButton("放弃修改", QMessageBox.DestructiveRole)
        box.setEscapeButton(box.addButton("继续编辑", QMessageBox.RejectRole))
        box.exec_()
        if box.clickedButton() is save:
            return self._save()
        return box.clickedButton() is discard

    def _switch(self, exam, subject):
        if (exam, subject) == self.current:
            return
        if self._can_leave():
            self._load(exam, subject)
            return
        with QSignalBlocker(self.exam), QSignalBlocker(self.subject):
            self.exam.setCurrentIndex(self.exam.findData(self.current[0]))
            self.subject.setCurrentIndex(self.subject.findText(self.current[1]))

    def _add_exam(self):
        if not self._can_leave():
            return
        following = max(scores.list_exams(self._conn), default=0) + 1
        number, ok = QInputDialog.getInt(self, "新建考试", "第几次考试", following, 1, 9999)
        if ok:
            self._create(lambda: scores.add_exam(self._conn, number), lambda _: (number, None))

    def _add_subject(self):
        if not self._can_leave():
            return
        exam = self.current[0]
        name, ok = QInputDialog.getText(self, "新建科目", f"第{exam}次考试的科目名称")
        if ok:
            self._create(lambda: scores.add_subject(self._conn, exam, name), lambda added: (exam, added))

    def _create(self, action, target):
        try:
            created = action()
        except UserError as error:
            self._load(*self.current)
            self._say(str(error), error=True)
        else:
            self._load(*target(created))

    def _add_row(self):
        row = self.table.rowCount()
        with QSignalBlocker(self.table):
            self.table.insertRow(row)
            fill_row(self.table, row, ("", "", ""))
        self.table.setCurrentCell(row, 0)
        self.table.editItem(self.table.item(row, 0))

    def _delete_rows(self):
        rows = {index.row() for index in self.table.selectedIndexes()}
        if not rows:
            self._say("请先选中要删除的行")
            return
        for row in sorted(rows, reverse=True):
            self.table.removeRow(row)
        self._mark_dirty()

    def _save(self) -> bool:
        rows = []
        for row in reversed(range(self.table.rowCount())):
            values = tuple(self.table.item(row, column).text() for column in range(3))
            if any(value.strip() for value in values):
                rows.insert(0, values)
            else:
                self.table.removeRow(row)  # 空行不保存，先移除以保证提示的行号对应
        try:
            scores.save_scores(self._conn, *self.current, rows)
        except UserError as error:
            self._say(str(error), error=True)
            return False
        self._load(*self.current)
        self._say(f"已保存 {len(rows)} 条成绩")
        return True

    def reject(self):
        if self._can_leave():
            super().reject()
