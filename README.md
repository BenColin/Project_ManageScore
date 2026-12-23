# 学生成绩管理系统

北航本科 21 级大学计算机基础课程设计项目。桌面程序，用 PyQt5 编写，数据存在本地 SQLite 文件中。

## 功能

| 身份 | 可以做什么 |
| --- | --- |
| 学生 | 查询单科成绩和排名；查看一次考试的各科成绩图、一个科目的历次成绩图；导出全部成绩 |
| 教师 | 查看一次考试的成绩排名，按学号或姓名筛选；查看各科平均分图、历次平均分图；导出成绩表；新建考试和科目，录入成绩 |
| 管理员 | 查看全部学生和教师账号，重置他们的密码 |

所有用户都可以用当前密码修改自己的密码。导出文件为 Excel 格式，电脑上不需要安装 Excel。图表在窗口中显示，同时保存到 `datapicture` 文件夹，同名图片会被覆盖。

## 界面

截图中的姓名、账号和成绩都是样例数据。

| 登录 | 学生端 |
| --- | --- |
| ![登录窗口，选择身份后输入账号和密码](docs/screenshots/login.png) | ![学生端，显示单科成绩和排名](docs/screenshots/student.png) |

| 教师端 | 录入成绩 |
| --- | --- |
| ![教师端，显示一次考试的成绩排名](docs/screenshots/teacher.png) | ![录入成绩窗口，可编辑学号、班级和成绩](docs/screenshots/score-editor.png) |

| 管理员端 | 各科平均分图 |
| --- | --- |
| ![管理员端，列出用户账号并可重置密码](docs/screenshots/admin.png) | ![第1次考试各科平均分柱状图](docs/screenshots/chart.png) |

## 下载运行

在 [Releases](https://github.com/BenColin/Project_ManageScore/releases) 下载，仅支持 Windows。

| 版本 | 说明 |
| --- | --- |
| 0.1.0 | 重构版，单个 exe，双击运行 |
| 0.0.2 | 重构前的原始版本，解压后运行 `mainloop.exe` |

0.1.0 首次启动时会在 exe 旁边新建 `data` 文件夹，写入默认管理员和下面的样例数据。

## 样例账号

以下账号、密码和注册码都是公开的测试样例，可用于体验和安全测试时核对结果。

| 身份 | 账号 | 密码 |
| --- | --- | --- |
| 管理员 | admin | admin123 |
| 教师 | 21191000 | teacherA1 |
| 教师 | 21192000 | teacherB1 |
| 学生 | 21199178 | studentA1 |
| 学生 | 21199179 | studentB1 |
| 学生 | 21371001 | studentC1 |

管理员账号从 0.1.0 开始提供，默认密码未修改时，管理员窗口会显示提醒。

| 注册身份 | 注册码 | 班级 |
| --- | --- | --- |
| 学生 | stucode2022 | 211977 |
| 教师 | tchcode2022 | 211977 |

## 从旧版升级

把 0.1.0 的 exe 放进旧版程序所在的文件夹（与 `data` 文件夹同级）再启动。程序会读取旧的账号、注册码和成绩，生成 `data/managescore.db`，旧文件不会被修改。旧密码可以继续使用。

也可以手动迁移：

```bash
python -m managescore.migrate <旧 data 目录> <新数据库路径>
```

## 安全说明

0.1.0 用 scrypt 哈希保存密码，数据库查询全部使用参数。注册不能覆盖已有账号。

数据库文件没有加密，能读取 `data` 文件夹的人就能看到姓名和成绩。请只在可信的电脑上使用。保存真实数据前，先修改管理员密码，并重置样例账号的密码。

0.0.2 保留了以下缺陷，可作为安全测试练习：

- 密码明文保存在 `data/registry.sqlite`
- 登录、注册和成绩查询直接拼接 SQL，在账号框注入可以绕过密码
- 持有注册码的人可以通过重新注册覆盖同身份账号的密码

## 从源码运行

需要 conda。

```bash
git clone https://github.com/BenColin/Project_ManageScore.git
cd Project_ManageScore
conda env create -f environment.yml
conda activate managescore
python mainloop.py
```

PyQt5 请使用 `environment.yml` 指定的 conda-forge 版本。用 pip 安装的 PyQt5 在 Windows 上捆绑 Qt 5.15.2，在开发用的 Windows 11（内部版本 26300）上启动时会随机崩溃。

数据库使用 Python 自带的 `sqlite3`，不需要另外安装。

运行测试和打包：

```bash
python -m pytest
python -m PyInstaller managescore.spec --distpath release
```

## 项目结构

```
mainloop.py              启动程序
managescore/
  app.py                 打开数据库，切换窗口
  database.py            建表，写入样例数据
  sample_data.py         样例账号、注册码和成绩
  accounts.py            登录、注册、修改和重置密码
  passwords.py           密码哈希
  scores.py              成绩查询、统计和录入
  charts.py              图表
  exports.py             Excel 导出
  migrate.py             旧版数据迁移
  paths.py               数据和资源目录
  ui/                    窗口代码
    forms/*.ui           窗口布局，可用 Qt Designer 编辑
    style.qss            颜色和控件样式
tests/                   测试
docs/screenshots/        README 中的截图
managescore.spec         PyInstaller 打包配置
```

设置环境变量 `MANAGESCORE_HOME` 可以把 `data` 和 `datapicture` 放到其他位置。

## 许可证

[MIT License](LICENSE)
