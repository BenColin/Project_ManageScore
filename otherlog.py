import sqlite3


def lcsjudge(status, lcs):
    conn = sqlite3.connect('data/lcs.db')
    cus = conn.cursor()
    jdata = list(cus.execute(f"SELECT * FROM License WHERE LCS == '{lcs}'"))
    if jdata:
        if status == jdata[0][2]:
            return 1, jdata[0][1]
        else:
            return 0, 233
    else:
        return 0, 0


def regis(status, act, cls, name, psw):# 注册/更新用户信息
    con = sqlite3.connect('data/registry.sqlite')
    cus = con.cursor()
    Data = list(cus.execute(f"SELECT * FROM {status} WHERE id == {act}"))
    if Data:
        cus.execute(
            f"UPDATE {status} SET CLASS = {cls},name='{name}',key = '{psw}' WHERE id == '{act}'")
    else:
        cus.execute(
            f"INSERT INTO {status} (id, class, name, key) values ({act}, {cls}, '{name}', '{psw}')")
    con.commit()
    return 0


def check(status, logact, logpsw):
    con = sqlite3.connect('data/registry.sqlite')
    cus = con.cursor()
    a = list(cus.execute(f'SELECT * from {status} where id == {logact}'))
    if a:
        if a[0][3] == logpsw:
            kk = a[0][2]
            msg = '登录成功'
        else:
            kk = 0
            msg = '密码错误'
    else:
        kk = 0
        msg = '请检察账户及身份信息是否正确'
    return kk, msg

'''status, logact, logpsw = input().split()
print(check(status, logact, logpsw))'''