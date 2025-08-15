# 学生成绩管理系统

北航本科21级大学计算机基础课程设计项目，一个基于PyQt5开发的学生成绩管理系统，支持学生和教师两种角色，提供成绩录入、查询、统计和可视化功能。

！！！本项目只应在安全的本地环境运行，不建议在其他未知环境运行，数据库文件无加密，安全措施几乎为零，可能会导致数据泄露。

## 功能特性

### 学生功能
- 成绩查询：查看个人各科成绩
- 成绩统计：查看历次考试成绩趋势
- 成绩可视化：生成个人成绩图表
- 模拟考试功能

### 教师功能
- 成绩录入：录入学生各科成绩
- 成绩导出：导出班级成绩数据
- 学生管理：查看和管理学生信息
- 统计分析：查看班级成绩统计和可视化图表
- 动态成绩录入系统

### 系统特性
- 基于SQLite数据库存储
- 支持多次考试成绩管理
- 自动生成成绩统计图表
- 用户注册和登录验证
- 许可证验证系统

## 项目结构

```
Project_ManageScore/
├── mainloop.py          # 主程序入口
├── otherapp.py          # 成绩处理和图表生成模块
├── otherlog.py          # 用户登录验证模块
├── studio.py            # 动态成绩录入系统
├── lib/
│   └── shared_section.py # 全局变量和类定义
├── uipackage/           # UI界面文件
│   ├── lgGUI.ui         # 登录界面
│   ├── rgGUI.ui         # 注册界面
│   ├── stumain.ui       # 学生主界面
│   └── tchmain.ui       # 教师主界面
├── data/                # 数据库文件
│   ├── registry.sqlite  # 用户注册信息
│   ├── lcs.db          # 许可证数据库
│   ├── text_name.db    # 文本名称数据库
│   └── scoredb_time*.db # 各次考试成绩数据库
├── datapicture/         # 生成的统计图表
├── img/                 # 图标资源
└── README.md
```

## 环境要求

- Python 3.6+
- PyQt5
- SQLite3
- matplotlib
- numpy

## 安装说明

1. 克隆项目到本地：
```bash
git clone <repository-url>
cd Project_ManageScore
```

2. 安装依赖库：
```bash
pip install -r requirements.txt
```

## 运行说明

### 方式一：直接运行（推荐用于体验）

本项目提供了完全封装好的Windows可执行版本，位于 `ManageScore（exe打包）/` 目录中：

1. 进入 `ManageScore（exe打包）/` 目录
2. 双击运行 `mainloop.exe`
3. 无需安装任何依赖，可直接体验完整功能

### 方式二：源码运行（推荐用于开发）

1. 确保所有依赖库已正确安装
2. 运行主程序：
```bash
python mainloop.py
```

### 首次使用说明

无论使用哪种方式，首次使用都需要注册账户：

1. 注册账户：
   - 选择身份（学生/教师）
   - 输入学号/工号、班级、姓名和密码
   - 输入有效的许可证码

2. 登录系统：
   - 选择身份类型
   - 输入账号和密码
   - 点击登录进入相应界面

## 使用说明

### 数据存储
- 注册表（registry）和注册码（license）存储在 `data` 文件夹中
- 程序生成的成绩统计图会即时弹出显示，同时保存在 `datapicture` 文件夹中

### 主要模块
- `mainloop.py`：程序主入口，包含登录、学生主界面、教师主界面等类
- `otherlog.py` 和 `otherapp.py`：包含各个主要功能的子程序
- `studio.py`：动态成绩录入系统的子程序
- `lib/shared_section.py`：存储全局类和变量

## 开发说明

本项目采用前后端分离的设计模式：
- UI界面使用Qt Designer设计，保存为.ui文件
- 业务逻辑在Python代码中实现
- 使用uic.loadUi()动态加载UI界面

## 程序许可注册码

本程序需要有效的许可注册码才能正常使用。许可注册码信息存储在 `data/lcs.db` 中，这是程序运行时的验证机制。

## 开源许可证

本项目采用 MIT License 开源许可证。详见 [LICENSE](LICENSE) 文件。

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 联系方式

如有问题或建议，请通过GitHub Issues联系。