import pytest

from managescore import accounts, sample_data
from managescore.accounts import ADMIN, STUDENT, TEACHER
from managescore.errors import UserError


@pytest.fixture
def admin(conn):
    return accounts.login(
        conn, ADMIN, sample_data.DEFAULT_ADMIN_ACCOUNT, sample_data.DEFAULT_ADMIN_PASSWORD
    )


def register(conn, **changes):
    form = {
        "role": STUDENT, "account": "21190001", "name": "新同学",
        "password": "abc123", "confirm": "abc123", "license_code": "stucode2022",
    }
    return accounts.register(conn, **{**form, **changes})


@pytest.mark.parametrize("role, account, _class, name, password", sample_data.USERS)
def test_sample_accounts_can_log_in(conn, role, account, _class, name, password):
    assert accounts.login(conn, role, account, password).name == name


@pytest.mark.parametrize("role, account, password", [
    (STUDENT, "21199178", "wrong"),
    (TEACHER, "21199178", "studentA1"),      # 身份不符
    (STUDENT, "", ""),
    (STUDENT, "abc", "x"),
    (STUDENT, "0 union select 1,1,'injected','pw'", "pw"),
    (STUDENT, "' OR '1'='1", "x"),
    ("学生 --", "21199178", "studentA1"),
])
def test_bad_logins_are_rejected(conn, role, account, password):
    with pytest.raises(UserError):
        accounts.login(conn, role, account, password)


def test_passwords_are_not_stored_in_plain_text(conn, tmp_path):
    content = (tmp_path / "data" / "managescore.db").read_bytes()
    for *_, password in sample_data.USERS:
        assert password.encode() not in content


def test_register_then_log_in(conn):
    assert register(conn).class_id == "211977"
    assert accounts.login(conn, STUDENT, "21190001", "abc123").name == "新同学"


@pytest.mark.parametrize("changes", [
    {"name": ""},
    {"account": "123"},
    {"account": "２１１９０００１"},          # 全角数字
    {"confirm": "different"},
    {"password": "123456", "confirm": "123456"},
    {"license_code": "wrong"},
    {"license_code": "tchcode2022"},           # 教师注册码
    {"role": ADMIN},
])
def test_invalid_registrations_are_rejected(conn, changes):
    with pytest.raises(UserError):
        register(conn, **changes)


def test_register_cannot_overwrite_an_existing_account(conn):
    with pytest.raises(UserError, match="已注册"):
        register(conn, account="21199178")
    assert accounts.login(conn, STUDENT, "21199178", "studentA1")


def test_change_password_requires_the_current_one(conn):
    user = accounts.login(conn, STUDENT, "21199178", "studentA1")
    with pytest.raises(UserError, match="当前密码"):
        accounts.change_password(conn, user, "wrong", "new123", "new123")
    accounts.change_password(conn, user, "studentA1", "new123", "new123")
    assert accounts.login(conn, STUDENT, "21199178", "new123")
    with pytest.raises(UserError):
        accounts.login(conn, STUDENT, "21199178", "studentA1")


def test_admin_resets_a_password(conn, admin):
    accounts.reset_password(conn, admin, TEACHER, "21191000", "reset1", "reset1")
    assert accounts.login(conn, TEACHER, "21191000", "reset1")
    assert accounts.login(conn, TEACHER, "21192000", "teacherB1")


def test_only_admin_can_reset(conn, admin):
    teacher = accounts.login(conn, TEACHER, "21191000", "teacherA1")
    with pytest.raises(UserError, match="管理员"):
        accounts.reset_password(conn, teacher, STUDENT, "21199178", "reset1", "reset1")
    with pytest.raises(UserError):
        accounts.reset_password(conn, admin, ADMIN, "admin", "reset1", "reset1")
    with pytest.raises(UserError, match="不存在"):
        accounts.reset_password(conn, admin, STUDENT, "99999999", "reset1", "reset1")


def test_default_admin_password_is_detected(conn, admin):
    assert accounts.uses_default_password(conn, admin)
    accounts.change_password(conn, admin, "admin123", "changed1", "changed1")
    assert not accounts.uses_default_password(conn, admin)


def test_admin_is_not_listed_for_reset(conn):
    assert {u.role for u in accounts.list_users(conn)} == {STUDENT, TEACHER}
