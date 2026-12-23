"""管理员端：查看账号、重置密码。"""

from PyQt5.QtWidgets import QDialog, QMessageBox

from managescore import accounts
from managescore.ui.main_window import MainWindow
from managescore.ui.widgets import PasswordDialog, fill_row, filter_rows, set_column_widths


class AdminWindow(MainWindow):
    def __init__(self, conn, user):
        super().__init__(conn, user, "admin", "账号管理")
        self._users = accounts.list_users(conn)
        self.table.setRowCount(len(self._users))
        for row, listed in enumerate(self._users):
            fill_row(self.table, row, (listed.role, listed.account, listed.name, listed.class_id))
        set_column_widths(self.table, (120, 180, 180))
        self.search.textChanged.connect(self._filter)
        self.search.setFocus()
        self.table.itemSelectionChanged.connect(self._update_button)
        self.table.doubleClicked.connect(self._reset)
        self.resetButton.clicked.connect(self._reset)
        self._update_notice()

    def _update_notice(self):
        self.notice.setVisible(accounts.uses_default_password(self.conn, self.user))

    def _update_button(self):
        self.resetButton.setEnabled(bool(self.table.selectedItems()))

    def _filter(self, text):
        self.table.clearSelection()
        filter_rows(self.table, text.strip(), columns=(1, 2))

    def _reset(self):
        target = self._users[self.table.currentRow()]
        title = f"重置{target.role} {target.name}（{target.account}）的密码"
        dialog = PasswordDialog(
            self, "重置密码",
            lambda _, new, confirm: accounts.reset_password(
                self.conn, self.user, target.role, target.account, new, confirm
            ),
            ask_current=False,
        )
        dialog.setWindowTitle(title)
        if dialog.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "重置密码", f"{target.name}（{target.account}）的密码已重置。")

    def change_password(self):
        if super().change_password():
            self._update_notice()
