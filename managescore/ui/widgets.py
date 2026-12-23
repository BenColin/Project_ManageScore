"""各窗口共用的控件和对话框。"""

from PyQt5 import uic
from PyQt5.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QFontMetricsF, QIcon, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import (
    QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton,
    QTableWidgetItem, QVBoxLayout, QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

from managescore import accounts, paths
from managescore.errors import UserError

RED_PEN = QColor("#c4302b")
RED_PEN_FONTS = ["Segoe Print", "Ink Free", "KaiTi"]


def load_form(widget, name):
    uic.loadUi(str(paths.UI_DIR / "forms" / f"{name}.ui"), widget)


def icon(name) -> QIcon:
    return QIcon(str(paths.UI_DIR / "img" / f"{name}.png"))


def red_pen_font(point_size) -> QFont:
    font = QFont()
    font.setFamilies(RED_PEN_FONTS)
    font.setPointSizeF(point_size)
    font.setBold(True)
    return font


def set_column_widths(table, widths):
    table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    for column, width in enumerate(widths):
        table.setColumnWidth(column, width)


def fill_row(table, row, values):
    for column, value in enumerate(values):
        table.setItem(row, column, QTableWidgetItem(str(value)))


def filter_rows(table, text, columns) -> int:
    """只显示指定列包含 text 的行，返回显示的行数。"""
    shown = 0
    for row in range(table.rowCount()):
        match = any(text in table.item(row, column).text() for column in columns)
        table.setRowHidden(row, not match)
        shown += match
    return shown


class HeaderBar(QWidget):
    """窗口顶部：标题、当前用户、修改密码、登出。"""

    password_requested = pyqtSignal()
    logout_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground)
        self._title = QLabel(objectName="headerTitle")
        self._user = QLabel()
        password = QPushButton("修改密码", clicked=self.password_requested)
        logout = QPushButton("登出", clicked=self.logout_requested)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 12, 28, 12)
        layout.setSpacing(10)
        layout.addWidget(self._title)
        layout.addStretch(1)
        layout.addWidget(self._user)
        layout.addSpacing(8)
        layout.addWidget(password)
        layout.addWidget(logout)

    def set_user(self, title, user):
        self._title.setText(title)
        self._user.setText(f"{user.name}（{user.account}）")


class ScoreSheet(QWidget):
    """成绩单：像老师批改一样，用红笔写出分数并画两道横线。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._title = self._score = self._note = ""

    def show_score(self, title, score, note):
        self._title, self._score, self._note = title, score, note
        self._refresh()

    def show_message(self, title, message):
        self._title, self._score, self._note = title, "", message
        self._refresh()

    def _refresh(self):
        self.setAccessibleName(" ".join(filter(None, (self._title, self._score, self._note))))
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        area = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setPen(QColor("#c3d1da"))
        painter.setBrush(Qt.white)
        painter.drawRect(area)

        title_font = QFont(self.font())
        title_font.setPointSizeF(13)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.setPen(QColor("#1c2b36"))
        painter.drawText(area.adjusted(28, 22, -28, 0), Qt.AlignTop | Qt.TextWordWrap, self._title)

        note_font = QFont(self.font())
        note_font.setPointSizeF(11)
        if not self._score:
            painter.setFont(note_font)
            painter.setPen(QColor("#5b6e7b"))
            painter.drawText(area.adjusted(28, 40, -28, 0), Qt.AlignCenter | Qt.TextWordWrap, self._note)
            return

        center = area.center()
        font = red_pen_font(76)
        width = QFontMetricsF(font).horizontalAdvance(self._score)
        painter.setFont(font)
        painter.setPen(RED_PEN)
        painter.drawText(QRectF(area.left(), center.y() - 110, area.width(), 160), Qt.AlignCenter, self._score)
        self._draw_underlines(painter, center.x(), center.y() + 44, max(width * 1.15, 120))

        painter.setFont(note_font)
        painter.setPen(QColor("#1c2b36"))
        painter.drawText(QRectF(area.left(), center.y() + 80, area.width(), 40), Qt.AlignCenter, self._note)

    @staticmethod
    def _draw_underlines(painter, x, y, width):
        painter.setBrush(Qt.NoBrush)
        for offset, shrink, thickness in ((0, 0, 3.4), (11, 10, 2.8)):
            left, right = x - width / 2 + shrink, x + width / 2 - shrink / 2
            path = QPainterPath(QPointF(left, y + offset + 3))
            path.quadTo(QPointF(x, y + offset - 5), QPointF(right, y + offset - 2))
            painter.setPen(QPen(RED_PEN, thickness, Qt.SolidLine, Qt.RoundCap))
            painter.drawPath(path)


class PasswordDialog(QDialog):
    """设置新密码。submit(当前密码, 新密码, 确认) 抛出 UserError 时留在对话框内提示。"""

    def __init__(self, parent, title, submit, ask_current):
        super().__init__(parent)
        self._submit = submit
        self.setWindowTitle(title)
        self.setMinimumWidth(380)
        self.current, self.new, self.confirm = (QLineEdit(echoMode=QLineEdit.Password) for _ in range(3))
        self.new.setPlaceholderText("不能是纯数字")
        self.error = QLabel(wordWrap=True)
        self.error.setProperty("kind", "error")

        form = QFormLayout()
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(12)
        if ask_current:
            form.addRow("当前密码", self.current)
        form.addRow("新密码", self.new)
        form.addRow("确认新密码", self.confirm)

        save = QPushButton(title, default=True, clicked=self.accept)
        save.setProperty("kind", "primary")
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(QPushButton("取消", autoDefault=False, clicked=self.reject))
        buttons.addWidget(save)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)
        layout.addLayout(form)
        layout.addWidget(self.error)
        layout.addLayout(buttons)

    def accept(self):
        try:
            self._submit(self.current.text(), self.new.text(), self.confirm.text())
        except UserError as error:
            self.error.setText(str(error))
            return
        super().accept()


class ChartDialog(QDialog):
    def __init__(self, parent, title, figure, saved_path):
        super().__init__(parent)
        self.setWindowTitle(title)
        canvas = FigureCanvasQTAgg(figure)
        width, height = figure.get_size_inches() * 100
        self.resize(int(min(width, 1200)) + 40, int(height) + 100)
        saved = QLabel(f"已保存到 {saved_path}", wordWrap=True)
        saved.setProperty("kind", "muted")
        saved.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(12)
        layout.addWidget(canvas, 1)
        layout.addWidget(saved)


def change_own_password(parent, conn, user) -> bool:
    dialog = PasswordDialog(
        parent, "修改密码",
        lambda *passwords: accounts.change_password(conn, user, *passwords),
        ask_current=True,
    )
    if dialog.exec_() != QDialog.Accepted:
        return False
    QMessageBox.information(parent, "修改密码", "密码已修改，下次登录请使用新密码。")
    return True
