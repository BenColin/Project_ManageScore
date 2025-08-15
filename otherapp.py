import numpy as xw
import sqlite3, matplotlib
import matplotlib.pyplot as plt
import numpy as np


def tchtime_out(vt):
    try:
        vt = int(vt)
        db = sqlite3.connect(f'data/scoredb_time{vt}.db')
        cus = db.cursor()
        allkemu = list(cus.execute('SELECT name from sqlite_master where type= "table"'))
        kemunum = len(allkemu)
        datalis, nlis = [], []
        #遍历出平均分
        for i in range(kemunum):
            bianlikemu = str(allkemu[i]).replace('(', '').replace(')', '').replace(',', '')
            rowlis = list(cus.execute(f'SELECT * from {bianlikemu}'))
            for j in range(len(rowlis)):
                rowlis[j] = rowlis[j][2]
            datalis.append(sum(rowlis)/len(rowlis))
            nlis.append(bianlikemu)
        # 字体设置
        matplotlib.rcParams['font.sans-serif'] = ['SimHei']
        matplotlib.rcParams['axes.unicode_minus'] = False
        # 画图设置格式
        plt.figure(figsize=(2*kemunum+1, 9))
        plt.bar(range(kemunum), datalis)
        # 设置标签，显示平均分
        for i in range(len(datalis)):
            plt.text(x=i - 0.05, y=datalis[i] + 0.2, s='%.2f'%datalis[i])
        plt.xticks(range(kemunum), allkemu)
        plt.xlabel('科目')
        plt.ylabel('成绩')
        plt.title(f'第{vt}次考试各科平均分')
        # 保存与展示
        plt.savefig(f'datapicture/第{vt}次考试各科平均分柱状图.png')
        plt.show()
        return 0, '所弹出图片也将同步保存至根目录文件夹datapicture中\n若已有同名图片，则会覆盖更新'
    except:
        return 233, '数据库中不存在该第次的考试'


def stutime_out(siid, ft):
    db = sqlite3.connect(f'data/scoredb_time{ft}.db')
    cus = db.cursor()
    allkemu = list(cus.execute('SELECT name from sqlite_master where type= "table"'))
    kemunum = len(allkemu)
    datalis, lis2 = [], []
    for i in allkemu:
        bianlikemu = str(i).replace('(', '').replace(')', '').replace(',', '')
        datalis += list(cus.execute(f'SELECT * from {bianlikemu} where id== {siid}'))
        lis2.append([bianlikemu])
    # 将获取的各科成绩条目数字化
    for i in range(kemunum):
        datalis[i] = datalis[i][2]
    # 字体设置
    matplotlib.rcParams['font.sans-serif'] = ['SimHei']
    matplotlib.rcParams['axes.unicode_minus'] = False
    # 画图设置格式
    plt.figure(figsize=(2*kemunum+1, 9))
    plt.bar(range(kemunum), datalis)
    # 设置标签
    plt.xticks(range(kemunum), allkemu)
    plt.xlabel('科目')
    plt.ylabel('成绩')
    plt.title(f'第{ft}次考试各科成绩')
    # 保存
    plt.savefig(f'datapicture/学生{siid}第{ft}次考试各科成绩柱状图.png')
    plt.show()
    return 0


def tchkemu_out(fk):
    kcon = sqlite3.connect('data/text_name.db')
    kcus = kcon.cursor()
    b = list(kcus.execute('SELECT id from ename'))
    datalis, tlis = [], []
    for j in b:
        j = str(j).replace('(', '').replace(')', '').replace(',', '')
        con = sqlite3.connect(f'data/scoredb_time{j}.db')
        cus = con.cursor()
        try:
            rowlis = list(cus.execute(f'SELECT * from {fk}'))
            for j in range(len(rowlis)):
                rowlis[j] = rowlis[j][2]
            datalis.append(sum(rowlis) / len(rowlis))
            tlis.append(j)
        finally:
            continue
    if datalis:#若为空，则输出异常
        # 字体设置
        matplotlib.rcParams['font.sans-serif'] = ['SimHei']
        matplotlib.rcParams['axes.unicode_minus'] = False
        # 画图设置格式
        plt.figure(figsize=(2*len(tlis)+1, 8))
        # "g" 表示绿色，marksize用来设置'D'菱形的大小
        plt.plot(tlis, datalis, "g", marker='D', markersize=5, label="得分状况")
        # 绘制坐标轴标签
        plt.xlabel("考试第次（已剔除考试未办的异常状况）")
        plt.ylabel("成绩")
        plt.title(f'历次{fk}考试平均分')
        # 显示图例
        plt.legend(loc="lower right")
        # 调用 text()在图像上绘制注释文本
        # x1、y1表示文本所处坐标位置，ha参数控制水平对齐方式, va控制垂直对齐方式，str(y1)表示要绘制的文本
        for x1, y1 in zip(tlis, datalis):
            plt.text(x1, y1, '%.2f'%y1, ha='center', va='bottom', fontsize=10)
        # 保存与展示
        plt.savefig(f'datapicture/历次{fk}考试平均分折线图.png')
        plt.show()
        return 0, '所弹出图片也将同步保存至根目录文件夹datapicture中\n若已有同名图片，则会覆盖更新'
    else:
        return 233, '成绩库中未能查询到相关考试的情况'


def stukemu_out(siid, fk):
    kcon = sqlite3.connect('data/text_name.db')
    kcus = kcon.cursor()
    b = list(kcus.execute('SELECT id from ename'))
    datalis, tlis = [], []
    for j in b:
        j = str(j).replace('(', '').replace(')', '').replace(',', '')
        con = sqlite3.connect(f'data/scoredb_time{j}.db')
        cus = con.cursor()
        try:
            dataadd = list(cus.execute(f'SELECT * from {fk} where id== {siid}'))
            if dataadd:#该科在某次成绩为空时，不加入折线图分析
                datalis += dataadd
                tlis += [j]
        finally:
            continue
    if datalis:#若为空，则输出异常
        for j in range(len(datalis)):#调整datalis
            datalis[j] = datalis[j][2]
        # 字体设置
        matplotlib.rcParams['font.sans-serif'] = ['SimHei']
        matplotlib.rcParams['axes.unicode_minus'] = False
        # 画图设置格式
        plt.figure(figsize=(2*len(tlis)+1, 8))
        # "g" 表示绿色，marksize用来设置'D'菱形的大小
        plt.plot(tlis, datalis, "g", marker='D', markersize=5, label="得分状况")
        # 绘制坐标轴标签
        plt.xlabel("考试第次（已剔除学生缺考和考试未办的异常状况）")
        plt.ylabel("成绩")
        plt.title(f'历次{fk}考试成绩')
        # 显示图例
        plt.legend(loc="lower right")
        # 调用 text()在图像上绘制注释文本
        # x1、y1表示文本所处坐标位置，ha参数控制水平对齐方式, va控制垂直对齐方式，str(y1)表示要绘制的文本
        for x1, y1 in zip(tlis, datalis):
            plt.text(x1, y1, str(y1), ha='center', va='bottom', fontsize=10)
        # 保存与展示
        plt.savefig(f'datapicture/学生{siid}历次{fk}考试成绩折线图.png')
        plt.show()
        return 0, '弹出图片也将保存至根目录文件夹datapicture中\n若已有同名图片，则会覆盖更新'
    else:
        return 233, '成绩库中未能查询到相关考试或是您未参加相关考试'


def stu_out_score(siid, road2):
    scon = sqlite3.connect('data/text_name.db')
    scus = scon.cursor()
    b = list(scus.execute('SELECT id from ename'))
    app = xw.App(visible=False, add_book=False)
    wb = app.books.add()
    for k in b:
        k = str(k).replace('(', '').replace(')', '').replace(',', '')
        sht = wb.sheets.add(f'第{k}次考试')
        con = sqlite3.connect(f'data/scoredb_time{k}.db')
        cus = con.cursor()
        allkemu = list(cus.execute('SELECT name from sqlite_master where type= "table"'))
        lis1, lis2 = [], []
        for i in allkemu:
            bianlikemu = str(i).replace('(', '').replace(')', '').replace(',', '')
            lis1 += list(cus.execute(f'SELECT * from {bianlikemu} where id== {siid}'))
            lis2.append([bianlikemu])
        sht.range('a2').expand('table').value = lis1
        sht.range('d2').expand('table').value = lis2
        sht.range('a1').value = '学号'
        sht.range('b1').value = '班级'
        sht.range('c1').value = '成绩'
        sht.range('d1').value = '科目'
    groad = f'{road2}\{siid}成绩总览.xlsx'
    try:
        wb.save(r'{}'.format(groad))
        wb.close()
        app.quit()
        return 0
    except:
        wb.close()
        app.quit()
        return 233


def tch_out_score(ti, road0):
    try:
        ti = int(ti)
        conn1 = sqlite3.connect(f'data/scoredb_time{ti}.db')
        cus = conn1.cursor()
        allkemu = list(cus.execute('SELECT name from sqlite_master where type= "table"'))
        app = xw.App(visible=False, add_book=False)
        wb = app.books.add()
        #以下是分科处理，录入不同表单
        for i in allkemu:
            refkemu = str(i).replace('(', '').replace(')', '').replace(',', '')
            refdata = list(cus.execute(f"select * from {refkemu}"))
            refdata.sort(key=lambda x: -x[2])#排名
            sumscore = []
            for j in refdata:
                sumscore.append(j[2])
            avscore = sum(sumscore)/len(refdata)
            var = np.var(sumscore)
            std = np.std(sumscore, ddof=1)
            sht = wb.sheets.add()
            sht.range('a1').value = '科目'
            sht.range('b1').value = refkemu
            sht.range('c1').value = '平均分'
            sht.range('d1').value = avscore
            sht.range('a2').value = '方差'
            sht.range('b2').value = var
            sht.range('c2').value = '标准差'
            sht.range('d2').value = std
            sht.range('a4').value = '学号'
            sht.range('b4').value = '班级'
            sht.range('c4').value = '成绩'
            sht.range('d4').value = '排名'
            sht.range('a5').expand('table').value = refdata
            sht.range('d5').expand('table').value = [[i+1] for i in range(len(refdata))]#
        groad = f'{road0}\第{ti}次成绩情况总览.xlsx'
        try:
            wb.save(groad)
            wb.close()
            app.quit()
            return 0, f'成绩文件已导出至{road0},若有重复则已经覆盖更新'
        except:
            wb.close()
            app.quit()
            return 233, '路径有误或存在重复文件，请输入有效路径'
    except:
        return 233, '数据库中不存在该第次考试'


