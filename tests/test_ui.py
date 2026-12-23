"""在无界面的 offscreen 平台上走一遍主要操作。"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PyQt5.QtWidgets import QFileDialog, QInputDialog, QMessageBox

from managescore import accounts, app, scores
from managescore.ui import main_window
from managescore.ui.admin import AdminWindow
from managescore.ui.login import LoginWindow, RegisterWindow
from managescore.ui.score_editor import ScoreEditor
from managescore.ui.student import StudentWindow
from managescore.ui.teacher import TeacherWindow
from managescore.ui.widgets import PasswordDialog


@pytest.fixture(scope="session")
def qt():
    return app.create_app(["test"])


@pytest.fixture
def navigator(qt, conn, monkeypatch, tmp_path):
    monkeypatch.setenv("MANAGESCORE_HOME", str(tmp_path))
    for name in ("information", "warning"):
        monkeypatch.setattr(QMessageBox, name, lambda *args: None)
    navigator = app.Navigator(conn)
    navigator.show_login()
    yield navigator
    navigator.window.close()


def log_in(navigator, role, account, password):
    window = navigator.window
    window.role.setCurrentText(role)
    window.account.setText(account)
    window.password.setText(password)
    window.loginButton.click()
    return navigator.window


@pytest.mark.parametrize("role, account, password, expected", [
    ("学生", "21199178", "studentA1", StudentWindow),
    ("教师", "21191000", "teacherA1", TeacherWindow),
    ("管理员", "admin", "admin123", AdminWindow),
])
def test_each_role_gets_its_window_and_can_log_out(navigator, role, account, password, expected):
    window = log_in(navigator, role, account, password)
    assert type(window) is expected
    window.header.logout_requested.emit()
    assert type(navigator.window) is LoginWindow


def test_failed_login_stays_on_the_login_window(navigator):
    window = log_in(navigator, "学生", "' OR 1=1 --", "x")
    assert type(window) is LoginWindow and window.error.text()


def test_register_returns_to_login_with_the_account_filled_in(navigator):
    navigator.window.registerButton.click()
    form = navigator.window
    assert type(form) is RegisterWindow
    form.submitButton.click()
    assert form.error.text() == "请填写所有内容"
    for field, text in (("account", "21190001"), ("name", "新同学"), ("password", "abc123"),
                        ("confirm", "abc123"), ("license", "stucode2022")):
        getattr(form, field).setText(text)
    form.submitButton.click()
    assert navigator.window.account.text() == "21190001"
    assert type(log_in(navigator, "学生", "21190001", "abc123")) is StudentWindow


def test_student_sees_score_and_missing_exam(navigator):
    window = log_in(navigator, "学生", "21371001", "studentC1")
    assert window.selection == (1, "大学英语")
    assert window.sheet.accessibleName() == "第1次考试  大学英语 81.5 排名第 2，共 3 人参加"
    window.exam.setCurrentIndex(1)
    assert window.selection == (2, None) and not window.subject.isEnabled()
    window.exam.setCurrentIndex(2)
    assert "没有你的成绩" in window.sheet.accessibleName()
    assert not window.examChartButton.isEnabled() and window.trendChartButton.isEnabled()


def test_charts_and_exports_from_the_windows(navigator, monkeypatch, tmp_path):
    shown = []
    monkeypatch.setattr(main_window.ChartDialog, "exec_", lambda self: shown.append(self.windowTitle()))
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args: (str(tmp_path / args[2]), ""))
    for login in (("学生", "21199178", "studentA1"), ("教师", "21191000", "teacherA1")):
        window = log_in(navigator, *login)
        window.exam.setCurrentIndex(0)
        window.examChartButton.click()
        window.trendChartButton.click()
        window.exportButton.click()
        window.header.logout_requested.emit()
    assert shown == ["第1次考试各科成绩", "历次大学英语考试成绩", "第1次考试各科平均分", "历次大学英语考试平均分"]
    assert len(list((tmp_path / "datapicture").glob("*.png"))) == 4
    assert {p.name for p in tmp_path.glob("*.xlsx")} == {"21199178成绩总览.xlsx", "第1次成绩情况总览.xlsx"}


def test_teacher_filters_students(navigator):
    window = log_in(navigator, "教师", "21191000", "teacherA1")
    window.exam.setCurrentIndex(0)
    window.search.setText("学生丙")
    assert [window.table.isRowHidden(row) for row in range(3)] == [True, False, True]
    window.search.setText("nobody")
    assert "没有" in window.summary.text()


def test_teacher_enters_scores(qt, conn, monkeypatch):
    editor = ScoreEditor(None, conn, 1, "信息技术")
    monkeypatch.setattr(QInputDialog, "getInt", lambda *args: (4, True))
    monkeypatch.setattr(QInputDialog, "getText", lambda *args: ("高等数学", True))
    editor.addExamButton.click()
    assert editor.current == (4, None) and not editor.saveButton.isEnabled()
    editor.addSubjectButton.click()
    assert editor.current == (4, "高等数学")

    editor.addRowButton.click()
    editor.addRowButton.click()
    for column, text in enumerate(("21199178", "211977", "abc")):
        editor.table.item(1, column).setText(text)
    editor.saveButton.click()
    assert editor.message.text() == "第 1 行：成绩应为数字"
    assert scores.ranking(conn, 4, "高等数学") == []
    editor.table.item(0, 2).setText("88")
    editor.saveButton.click()
    assert editor.message.text() == "已保存 1 条成绩"
    assert scores.find_result(conn, "21199178", 4, "高等数学").score == 88


def test_unsaved_scores_are_not_lost_silently(qt, conn, monkeypatch):
    editor = ScoreEditor(None, conn, 1, "大学英语")
    editor.table.item(0, 2).setText("10")
    monkeypatch.setattr(ScoreEditor, "_can_leave", lambda self: not self._dirty)
    editor.subject.setCurrentText("信息技术")
    editor.subject.activated.emit(1)
    assert editor.current == (1, "大学英语") and editor.subject.currentText() == "大学英语"
    assert editor.table.item(0, 2).text() == "10"


def test_admin_resets_password(navigator, conn, monkeypatch):
    window = log_in(navigator, "管理员", "admin", "admin123")
    assert not window.notice.isHidden() and not window.resetButton.isEnabled()

    def fill_in(dialog):
        dialog.new.setText("reset1")
        dialog.confirm.setText("typo")
        dialog.accept()
        assert dialog.error.text() == "两次输入的密码不一致"
        dialog.confirm.setText("reset1")
        dialog.accept()
        return dialog.result()

    monkeypatch.setattr(PasswordDialog, "exec_", fill_in)
    window.table.selectRow(1)
    window.resetButton.click()
    assert accounts.login(conn, "学生", "21199179", "reset1")


def test_admin_changes_default_password(navigator, conn, monkeypatch):
    window = log_in(navigator, "管理员", "admin", "admin123")

    def fill_in(dialog):
        for field, text in ((dialog.current, "admin123"), (dialog.new, "better1"), (dialog.confirm, "better1")):
            field.setText(text)
        dialog.accept()
        return dialog.result()

    monkeypatch.setattr(PasswordDialog, "exec_", fill_in)
    window.header.password_requested.emit()
    assert window.notice.isHidden()
    assert accounts.login(conn, "管理员", "admin", "better1")
