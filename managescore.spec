# 在项目根目录执行：
#   conda activate managescore
#   python -m PyInstaller managescore.spec --distpath release --noconfirm
# 必须先激活环境，否则找不到 Library/bin 中的 Qt 和 SQLite 动态库，打出的 exe 无法启动。
import sys
from pathlib import Path

ROOT = Path(SPECPATH)
sys.path.insert(0, str(ROOT))
from managescore import __version__

analysis = Analysis(
    [str(ROOT / "mainloop.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "managescore" / "ui" / name), f"managescore/ui/{name}") for name in ("forms", "img")]
    + [(str(ROOT / "managescore" / "ui" / "style.qss"), "managescore/ui")],
    excludes=["tkinter"],
)
exe = EXE(
    PYZ(analysis.pure),
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    name=f"ManageScore-{__version__}",
    icon=str(ROOT / "managescore" / "ui" / "img" / "app.png"),
    console=False,
    upx=False,
)
