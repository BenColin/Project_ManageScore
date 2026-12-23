"""程序入口：准备数据库，并在登录、注册和各主窗口之间切换。"""

import sys
import traceback

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QMessageBox

from managescore import accounts, database, migrate, paths
from managescore.ui.admin import AdminWindow
from managescore.ui.login import LoginWindow, RegisterWindow
from managescore.ui.student import StudentWindow
from managescore.ui.teacher import TeacherWindow

_MAIN_WINDOWS = {
    accounts.STUDENT: StudentWindow,
    accounts.TEACHER: TeacherWindow,
    accounts.ADMIN: AdminWindow,
}


class Navigator:
    """同一时间只显示一个窗口。"""

    def __init__(self, conn):
        self._conn = conn
        self.window = None

    def _show(self, window):
        previous, self.window = self.window, window
        window.show()
        if previous:
            previous.close()
            previous.deleteLater()

    def show_login(self, user=None):
        window = LoginWindow(self._conn)
        window.logged_in.connect(self.show_main)
        window.register_requested.connect(self.show_register)
        if user:
            window.role.setCurrentText(user.role)
            window.account.setText(user.account)
            window.password.setFocus()
        self._show(window)

    def show_register(self):
        window = RegisterWindow(self._conn)
        window.registered.connect(self.show_login)
        window.back_requested.connect(self.show_login)
        self._show(window)

    def show_main(self, user):
        window = _MAIN_WINDOWS[user.role](self._conn, user)
        window.logged_out.connect(self.show_login)
        self._show(window)


def open_app_database():
    """打开数据库；若旁边只有旧版数据，先迁移。"""
    path = paths.database_path()
    if not path.exists() and migrate.has_legacy_data(path.parent):
        migrate.migrate(path.parent, path)
    return database.open_database(path)


def _report_exception(kind, error, trace):
    """界面回调中的意外错误：提示用户，而不是让 PyQt5 直接终止进程。"""
    details = "".join(traceback.format_exception(kind, error, trace))
    if sys.stderr:
        sys.stderr.write(details)
    box = QMessageBox(QMessageBox.Critical, "程序出错", f"操作没有完成：{error}")
    box.setDetailedText(details)
    box.exec_()


def create_app(argv) -> QApplication:
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(argv)
    app.setStyle("Fusion")
    style = (paths.UI_DIR / "style.qss").read_text(encoding="utf-8")
    app.setStyleSheet(style.replace("@UI@", paths.UI_DIR.as_posix()))
    return app


def main() -> int:
    app = create_app(sys.argv)
    sys.excepthook = _report_exception
    try:
        conn = open_app_database()
    except Exception as error:
        QMessageBox.critical(None, "无法打开数据库", f"{paths.database_path()}\n{error}")
        return 1
    navigator = Navigator(conn)
    navigator.show_login()
    code = app.exec_()
    conn.close()
    return code
