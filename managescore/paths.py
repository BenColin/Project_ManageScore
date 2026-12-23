"""程序用到的目录。

资源文件（界面、图标）随程序分发；数据和图表写在程序旁边，
打包成单个 exe 后也是如此，因此不能用 exe 解压出的临时目录。
"""

import os
import sys
from pathlib import Path

UI_DIR = Path(__file__).resolve().parent / "ui"


def home_dir() -> Path:
    override = os.environ.get("MANAGESCORE_HOME")
    if override:
        return Path(override)
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def database_path() -> Path:
    return home_dir() / "data" / "managescore.db"


def picture_dir() -> Path:
    return home_dir() / "datapicture"
