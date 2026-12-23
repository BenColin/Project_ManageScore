"""账号：登录、注册、修改密码、管理员重置密码。"""

from dataclasses import dataclass

from managescore.errors import UserError
from managescore.passwords import hash_password, verify_password
from managescore.sample_data import DEFAULT_ADMIN_PASSWORD

STUDENT = "学生"
TEACHER = "教师"
ADMIN = "管理员"

# 账号不存在时也做一次同样耗时的校验，避免从响应时间猜出账号是否存在
_DUMMY_HASH = hash_password("")


@dataclass(frozen=True)
class User:
    role: str
    account: str
    class_id: str
    name: str


def _password_hash(conn, role, account):
    row = conn.execute(
        "SELECT password_hash FROM users WHERE role = ? AND account = ?", (role, account)
    ).fetchone()
    return row[0] if row else None


def _check_new_password(password, confirm):
    if not password:
        raise UserError("请输入新密码")
    if password != confirm:
        raise UserError("两次输入的密码不一致")
    if password.isdigit():
        raise UserError("密码不能是纯数字")


def _set_password(conn, role, account, password):
    with conn:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE role = ? AND account = ?",
            (hash_password(password), role, account),
        )


def login(conn, role, account, password) -> User:
    if not account or not password:
        raise UserError("请输入账号和密码")
    stored = _password_hash(conn, role, account)
    if not verify_password(password, stored or _DUMMY_HASH) or stored is None:
        raise UserError("账号、密码或身份不正确")
    row = conn.execute(
        "SELECT role, account, class_id, name FROM users WHERE role = ? AND account = ?",
        (role, account),
    ).fetchone()
    return User(*row)


def register(conn, role, account, name, password, confirm, license_code) -> User:
    if role not in (STUDENT, TEACHER):
        raise UserError("请选择身份")
    if not all((account, name, password, confirm, license_code)):
        raise UserError("请填写所有内容")
    if len(account) != 8 or not (account.isascii() and account.isdigit()):
        raise UserError("学号或教职工号应为 8 位数字")
    _check_new_password(password, confirm)
    row = conn.execute(
        "SELECT class_id FROM licenses WHERE code = ? AND role = ?", (license_code, role)
    ).fetchone()
    if row is None:
        raise UserError("注册码错误，或与所选身份不符")
    if _password_hash(conn, role, account) is not None:
        raise UserError("该账号已注册。忘记密码请联系管理员重置")
    with conn:
        conn.execute(
            "INSERT INTO users VALUES (?, ?, ?, ?, ?)",
            (role, account, row[0], name, hash_password(password)),
        )
    return User(role, account, row[0], name)


def change_password(conn, user, old, new, confirm) -> None:
    if not verify_password(old, _password_hash(conn, user.role, user.account)):
        raise UserError("当前密码不正确")
    _check_new_password(new, confirm)
    _set_password(conn, user.role, user.account, new)


def reset_password(conn, operator, role, account, new, confirm) -> None:
    """管理员为学生或教师设置新密码。"""
    if operator.role != ADMIN:
        raise UserError("只有管理员可以重置密码")
    if role == ADMIN:
        raise UserError("管理员密码请使用“修改密码”更改")
    if _password_hash(conn, role, account) is None:
        raise UserError("账号不存在")
    _check_new_password(new, confirm)
    _set_password(conn, role, account, new)


def list_users(conn) -> list[User]:
    """列出可以重置密码的账号，即全部学生和教师。"""
    rows = conn.execute(
        "SELECT role, account, class_id, name FROM users WHERE role != ? ORDER BY role, account",
        (ADMIN,),
    )
    return [User(*row) for row in rows]


def uses_default_password(conn, admin) -> bool:
    return verify_password(
        DEFAULT_ADMIN_PASSWORD, _password_hash(conn, admin.role, admin.account)
    )
