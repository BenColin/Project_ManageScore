"""登录和注册窗口。"""

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QMessageBox, QWidget

from managescore import accounts
from managescore.errors import UserError
from managescore.ui.widgets import icon, load_form


class LoginWindow(QWidget):
    logged_in = pyqtSignal(object)
    register_requested = pyqtSignal()

    def __init__(self, conn):
        super().__init__()
        self._conn = conn
        load_form(self, "login")
        self.setWindowIcon(icon("app"))
        self.brandIcon.setPixmap(icon("login").pixmap(85, 85))
        self.loginButton.clicked.connect(self._login)
        self.account.returnPressed.connect(self._login)
        self.password.returnPressed.connect(self._login)
        self.registerButton.clicked.connect(self.register_requested)
        self.forgotButton.clicked.connect(self._forgot)
        self.role.currentTextChanged.connect(self._update_hint)
        self.account.setFocus()

    def _update_hint(self, role):
        self.account.setPlaceholderText("管理员账号" if role == accounts.ADMIN else "学号或教职工号")

    def _login(self):
        try:
            user = accounts.login(
                self._conn, self.role.currentText(), self.account.text().strip(), self.password.text()
            )
        except UserError as error:
            self.error.setText(str(error))
            return
        self.logged_in.emit(user)

    def _forgot(self):
        QMessageBox.information(self, "忘记密码", "请联系管理员重置密码。重置后用新密码登录，再自行修改。")


class RegisterWindow(QWidget):
    registered = pyqtSignal(object)
    back_requested = pyqtSignal()

    def __init__(self, conn):
        super().__init__()
        self._conn = conn
        load_form(self, "register")
        self.setWindowIcon(icon("register"))
        self.submitButton.clicked.connect(self._register)
        self.license.returnPressed.connect(self._register)
        self.backButton.clicked.connect(self.back_requested)
        self.account.setFocus()

    def _register(self):
        try:
            user = accounts.register(
                self._conn, self.role.currentText(), self.account.text().strip(),
                self.name.text().strip(), self.password.text(), self.confirm.text(),
                self.license.text().strip(),
            )
        except UserError as error:
            self.error.setText(str(error))
            return
        QMessageBox.information(self, "注册账号", f"注册成功，请用账号 {user.account} 登录。")
        self.registered.emit(user)
