import sqlite3
from PyQt5.QtWidgets import QMainWindow, QTableView, QMessageBox, QWidget, QInputDialog, QPushButton,\
    QHBoxLayout, QVBoxLayout, QGroupBox
from PyQt5.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery
from PyQt5.QtCore import Qt


class DbOp(QSqlDatabase):
    def __init__(self):
        super().__init__()
        self.db = ''
        self.model = ''

    def database_creator(self, text):
        # 创建连接数据库
        self.db = self.addDatabase('QSQLITE')  # 1，加载驱动
        self.db.setDatabaseName(f'{text}.db')  # 2，设置数据库的名称，或访问已经存在的数据库
        return self.db.open()  # 打开数据库

    def table_creator(self, text):
        querry = QSqlQuery()
        querry.exec_(f"create table if not exists {text} (id int primary key,class int,score float)")

    def check_table(self, table_name):
        list_table = self.db.tables()
        if table_name in list_table:
            return 1
        else:
            return 0

    def data_show(self, table_name):
        # 1,建立模型类Qsqtablemodel
        self.model = QSqlTableModel()
        # 2,表与模型类建立联系
        self.model.setTable(table_name)
        # 3,表的更改时否同步到数据库
        self.model.setEditStrategy(QSqlTableModel.OnFieldChange)
        # 4,设置表的标题行
        self.model.setHeaderData(0, Qt.Horizontal, '学号')
        self.model.setHeaderData(1, Qt.Horizontal, '班级')
        self.model.setHeaderData(2, Qt.Horizontal, '成绩')
        # 5,模型类查询
        self.model.select()
        # 6,模型类加载到Qtableview显示
        return self.model

    def data_add(self):
        row = self.model.rowCount()
        self.model.insertRow(row)
        self.model.submit()

    def data_del(self, row):
        self.model.removeRow(row)
        self.model.submit()

    def data_close(self):
        self.db.close()


class sqlDemo(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.dbop = DbOp()
        self.table_name = ''

    def initUI(self):
        self.setWindowTitle('正在对成绩数据库进行操作')
        self.resize(800, 400)
        widget = QWidget()
        self.setCentralWidget(widget)
        layout = QHBoxLayout()
        widget.setLayout(layout)

        # 左边
        box = QGroupBox('功能菜单')
        boxlayout = QVBoxLayout()
        box.setLayout(boxlayout)
        # 添加数据库按钮
        self.b1 = QPushButton('选择第次成绩库接入')
        boxlayout.addWidget(self.b1)
        self.b1.clicked.connect(self.create_db)
        self.b11 = QPushButton('创建考试项目')
        boxlayout.addWidget(self.b11)
        self.b11.setEnabled(False)
        self.b11.clicked.connect(self.create_table)
        self.b11.clicked.connect(self.create_table)
        self.b2 = QPushButton('进入单次考试项目')
        boxlayout.addWidget(self.b2)
        self.b2.setEnabled(False)
        self.b2.clicked.connect(self.show_db)
        self.b3 = QPushButton('添加/确认成绩编辑栏')
        boxlayout.addWidget(self.b3)
        self.b3.setEnabled(False)
        self.b3.clicked.connect(self.add_db)
        self.b4 = QPushButton('删除最后一行')
        boxlayout.addWidget(self.b4)
        self.b4.setEnabled(False)
        self.b4.clicked.connect(self.del_db)
        self.b5 = QPushButton('保存并退出编辑')
        boxlayout.addWidget(self.b5)
        self.b5.setEnabled(False)
        self.b5.clicked.connect(self.exit_db)

        layout.addWidget(box)

        # 右边
        self.tableview = QTableView()
        layout.addWidget(self.tableview)
        layout.setStretchFactor(box, 1)
        layout.setStretchFactor(self.tableview, 3)

    def create_db(self):
        text, ok = QInputDialog.getText(self, '添加中', '输入需要接入成绩库的考试第次')
        if ok:
            try:
                tt = int(text)
                goaldb = f'data/scoredb_time{tt}'
                try:
                    wuyongcon = sqlite3.connect('data/text_name.db')
                    wuyongcon.cursor().execute(f"INSERT INTO ename (id) values ({tt})")
                    wuyongcon.commit()
                except:
                    wuyong = 0
                fin = self.dbop.database_creator(goaldb)
                if fin:
                    self.b11.setEnabled(True)
                    self.b2.setEnabled(True)
                QMessageBox.about(self, '提示', '成绩数据库连接成功')
            except:
                QMessageBox.critical(self,'连接失败！','请输入正确的整数考试第次')

    def create_table(self):
        text, ok = QInputDialog.getText(self, '添加中', '输入新增的考试项目')
        if ok:
            if(text.replace(' ', '') != ''):
                self.dbop.table_creator(text)
                QMessageBox.about(self, '提示', '考试项目创建成功，若已有该考试也不会覆盖')
            else:
                QMessageBox.critical(self,
                                     '注意！',
                                     '考试名称不能为空，是否重新创建？',
                                     QMessageBox.Ok | QMessageBox.No, QMessageBox.Ok)

    def show_db(self):
        table_name, ok = QInputDialog.getText(self, '进入中', '输入需要进入的的考试项目名称')
        # 判断是否存在输入的表
        isbeing = self.dbop.check_table(table_name)
        # 存在
        if isbeing:
            model = self.dbop.data_show(table_name)
            self.tableview.setModel(model)
            self.table_name = table_name
            self.b3.setEnabled(True)
            self.b4.setEnabled(True)
            self.b5.setEnabled(True)
        # 不存在
        else:
            QMessageBox.critical(self,
                                 '注意！',
                                 '该考试不存在',
                                 QMessageBox.Ok | QMessageBox.No, QMessageBox.Ok)
            self.b3.setEnabled(False)
            self.b4.setEnabled(False)
            self.b5.setEnabled(False)

    def add_db(self):
        self.dbop.data_add()

    def del_db(self):
        row = self.tableview.currentIndex().row()
        self.dbop.data_del(row)

    def exit_db(self):
        self.dbop.data_close()
        # 退出后禁用对应的按键，要求用户从头再接入
        self.b11.setEnabled(False)
        self.b2.setEnabled(False)
        self.b3.setEnabled(False)
        self.b4.setEnabled(False)
        self.b5.setEnabled(False)

#测试该界面时使用
'''app = QApplication([])
SI.trywin = sqlDemo()
SI.trywin.show()
app.exec_()'''