from PyQt5 import uic
from PyQt5.QtWidgets import QMessageBox, QApplication, QInputDialog
import sqlite3, sys

from lib.shared_section import SI
import otherlog, otherapp, studio


class LogIn:

    def __init__(self):
        # 实时加载ui界面，实现前后端分离
        self.ui = uic.loadUi("uipackage/lgGUI.ui")
        # 连接按键（信号）与实例（槽）
        self.ui.btn_lgi.clicked.connect(self.lgi)
        self.ui.btn_fgp.clicked.connect(self.fgp)
        self.ui.btn_rg.clicked.connect(self.rg)


    def lgi(self):
        # 获取界面中如文本框等内容。
        # 后面定义界面类里面，按键连接到的实例中第一部分往往是这个
        account = self.ui.ledt_act.text()
        password = self.ui.ledt_psw.text()
        logstatus = self.ui.logstatus.currentText()
        # 按照子函数输出来验证是否登陆成功
        kk, msg = otherlog.check(logstatus, account, password)
        if kk == 0:
            QMessageBox.warning(self.ui, '登录失败', msg)
        else:
            # 分别登入符合身份信息的ui界面
            if logstatus == '学生':
                SI.nowuser = account
                QMessageBox.about(self.ui, '温馨提示', f'欢迎登录，学生{kk}')
                # 将定义的学生ui主窗口类存到全局变量中再展示，教师中同理
                SI.stumain = StuMain()
                SI.stumain.ui.show()
            elif logstatus == '教师':
                SI.nowuser = account
                QMessageBox.about(self.ui, '温馨提示', f'欢迎登录，教师{kk}')
                SI.tchmain = TchMain()
                SI.tchmain.ui.show()
            # 清空登陆界面中的密码框，同时隐藏，为登出时重返该界面做准备
            self.ui.ledt_psw.setText('')
            self.ui.hide()

    def fgp(self):
        QMessageBox.about(self.ui, '温馨提示', '请使用注册功能来覆盖旧密码即可')

    def rg(self):
        # 将定义好的注册窗口类存到全局变量中再展示，主窗口等注册成功后再show出
        SI.rgwin = Rgwin()
        SI.rgwin.ui.show()
        self.ui.hide()


class StuMain:

    def __init__(self):
        # 实时加载ui界面，并连接按键（信号）与实例（槽）
        self.ui = uic.loadUi("uipackage/stumain.ui")
        self.ui.btn_search.clicked.connect(self.search)
        self.ui.btn_fkemu.clicked.connect(self.fkemu)
        self.ui.btn_ftime.clicked.connect(self.ftime)
        self.ui.btn_outall.clicked.connect(self.outall)
        self.ui.btn_quit.clicked.connect(self.sign_out)

    def search(self):
        # 获取界面中如文本框等内容。
        skemu = self.ui.ledt_skemu.text()
        stime = self.ui.ledt_stime.text()
        # 使用try尝试规范化数据后接入数据库中查找。否则(except)判定为非法信息，弹窗提示
        try:
            stime = int(stime)
            conn1 = sqlite3.connect(f'data/scoredb_time{stime}.db')
            cus = conn1.cursor()
            allrefdata = list(cus.execute(f"select score from {skemu}"))
            refdata = list(cus.execute(f"select score from {skemu} where id =='{SI.nowuser}'"))
            conn1.close()
            # 若查找出为空，则从else中提示你也妹考这场试
            if refdata:
                # 对成绩列表进行排序，来获得所查成绩的排名
                allrefdata.sort(reverse=True)
                prank = allrefdata.index(refdata[0])+1
                QMessageBox.about(self.ui, '查询结果',
                                  f'{refdata[0][0]}\n您在第{stime}次{skemu}考试中得分为{refdata[0][0]}\n排名第{prank}')
                # 查询成功后清空查询框里的内容，之后还有很多类似的不再介绍，用于优化用户体验
                self.ui.ledt_skemu.setText('')
                self.ui.ledt_stime.setText('')
            else:
                QMessageBox.warning(self.ui, '查询失败', '您未参加过该项考试')
        except:
            QMessageBox.warning(self.ui, '查询失败', '该考试项目不存在')

    def outall(self):
        # 使用QInputDialog来获取信息（当ui界面上没那么多地方摆现成的文本框时）
        # 有getText()获取单行文本和getMutilineText()获取多行文本两种方法
        # 其命名类似QMessageBox,返回值是  获取的文本,用户的选择（Y/N）
        road2, ok = QInputDialog.getText(self.ui, '导出中', '请输入文件导出地址')
        if ok:
            outjudge = otherapp.stu_out_score(SI.nowuser, road2)
            if outjudge == 233:
                QMessageBox.warning(self.ui, '导出失败', '路径有误，请正确输入')
            else:
                QMessageBox.about(self.ui, '导出成功', '请到对应位置查看')

    # 先获取（并标准化）信息，再用功能子函数(otherapp)处理，最后向用户反馈情况，后面大多都是这样
    def fkemu(self):
        f2kemu = self.ui.f2_kemu.text()
        cd, fmsg = otherapp.stukemu_out(SI.nowuser, f2kemu)
        if cd == 0:
            QMessageBox.about(self.ui, '导出成功', fmsg)
            self.ui.f2_kemu.setText('')
        else:
            QMessageBox.warning(self.ui, '导出失败', fmsg)

    def ftime(self):
        f2time = self.ui.f2_time.text()
        try:
            f2time = int(f2time)
            otherapp.stutime_out(SI.nowuser, f2time)
            QMessageBox.about(self.ui, '导出成功',
                              '所弹出图片也将同步保存至根目录文件夹datapicture中\n若已有同名图片，则会覆盖更新')
            self.ui.f2_time.setText('')
        except:
            QMessageBox.warning(self.ui, '导出失败', '请输入正确的考试第次')

    def sign_out(self):
        # 登出：即将原先隐藏的登录界面show出来，并关闭当前界面（而不是hide）
        SI.logwin.ui.show()
        SI.stumain.ui.close()


class TchMain:

    def __init__(self):
        self.ui = uic.loadUi('uipackage/tchmain.ui')
        self.ui.scorein.clicked.connect(self.scorein)
        self.ui.scoreout.clicked.connect(self.scoreout)
        self.ui.btn_referstu.clicked.connect(self.referstu)
        self.ui.btn_vkemu.clicked.connect(self.vskemu)
        self.ui.btn_vtime.clicked.connect(self.vstime)
        self.ui.btn_quit.clicked.connect(self.sign_out)

    def scorein(self):
        # 接入对应子程序中，并展示成绩录入的ui界面
        SI.trywin = studio.sqlDemo()
        SI.trywin.show()

    def scoreout(self):
        text, ok = QInputDialog.getMultiLineText(self.ui, '导出中',
                                                 '请在第一行输入要导出的考试第次,\n回车后在第二行输入存储路径')
        if ok:
            textlist = list(text.split('\n'))
            if len(textlist) == 2:
                ti, road1 = textlist[0], textlist[1]
                kk2, msg = otherapp.tch_out_score(ti, road1)
                if kk2 == 0:
                    QMessageBox.about(self.ui, '导出成功', msg)
                else:
                    QMessageBox.warning(self.ui, '导出失败', msg)
            else:
                QMessageBox.warning(self.ui, '导出失败', '请按照格式输入查询')

    def referstu(self):
        try:
            refact = int(self.ui.refact.text())
            reftime = int(self.ui.reftime.text())
            refkemu = self.ui.refkemu.text()
            conn1 = sqlite3.connect(f'data/scoredb_time{reftime}.db')
            cus = conn1.cursor()
            try:
                refdata = list(cus.execute(f"select * from {refkemu} where id =='{refact}' "))
                conn1.close()
                if refdata:
                    refout = refdata[0][2]
                    QMessageBox.about(self.ui, '查询结果', f'{refout}\n学号为{refact}的同学\n在第{reftime}次的{refkemu}中得分为{refout}')
                else:
                    QMessageBox.warning(self.ui, '查询失败', '对应成绩库中没有查找到该学号的学生成绩')
                self.ui.refact.setText('')
                self.ui.refkemu.setText('')
                self.ui.reftime.setText('')
            except:
                QMessageBox.warning(self.ui, '查询失败', '该第次的考试项目中不存在该科目')
        except:
            QMessageBox.warning(self.ui, '查询失败', '请正确输入学号和考试第次来查询')

    def vskemu(self):
        vkemu = self.ui.vkemu.text()
        kk3, msg = otherapp.tchkemu_out(vkemu)
        if kk3 == 0:
            QMessageBox.about(self.ui, '导出成功', msg)
        else:
            QMessageBox.warning(self.ui, '导出失败', msg)
        self.ui.vkemu.setText('')

    def vstime(self):
        vtime = self.ui.vtime.text()
        kk4, msg = otherapp.tchtime_out(vtime)
        if kk4 == 0:
            QMessageBox.about(self.ui, '导出成功', msg)
        else:
            QMessageBox.warning(self.ui, '导出失败', msg)
        self.ui.vtime.setText('')


    def sign_out(self):
        SI.logwin.ui.show()
        SI.tchmain.ui.close()


class Rgwin :

    def __init__(self):
        # 从文件中加载UI定义，并连接按键（信号）与实例（槽）
        self.ui = uic.loadUi("uipackage/rgGUI.ui")
        self.ui.btn_rgnow.clicked.connect(self.rgnow)

    def rgnow(self):
        newact = self.ui.newact.text()
        newpsw = self.ui.newpsw.text()
        newpswc = self.ui.newpswc.text()
        newname = self.ui.newname.text()
        lcs = self.ui.lcs.text()
        status = self.ui.status.currentText()
        # 确认注册码与身份符合
        kk1, nclass = otherlog.lcsjudge(status, lcs)
        # 对于多种非法信息的情形，都有对应的提示
        if newact == '' or newpsw == '' or newpswc == '' or status == '' or lcs == '':
            QMessageBox.warning(self.ui, '注册失败', '请注意信息不要漏填')
        elif newpsw != newpswc:
            QMessageBox.warning(self.ui, '注册失败', '请在确认密码中保持前后一致')
        elif kk1 == 0:
            QMessageBox.warning(self.ui, '注册失败', '注册码错误或与身份不一致')
        elif newpsw.isdigit():
            QMessageBox.warning(self.ui, '注册失败', '密码不能是纯数字')
        elif len(newact) != 8 or not newact.isdigit():
            QMessageBox.warning(self.ui, '注册失败', '请正确输入八位有效学号或教职工号')
        else:
            otherlog.regis(status, newact, nclass, newname, newpsw)
            QMessageBox.about(self.ui, '注册成功', '若账号重复，则会覆盖为新的密码，现可单击返回登录界面')
            SI.rgwin.ui.close()
            SI.logwin.ui.show()


# GUI开始运行
app = QApplication(sys.argv)
SI.logwin = LogIn()
SI.logwin.ui.show()
app.exec_()