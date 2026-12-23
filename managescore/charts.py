"""成绩图表。每个函数返回一个 Figure，由界面展示和保存。"""

import re

import matplotlib
from matplotlib.figure import Figure

from managescore.scores import format_score

BLUE = "#0174ab"
INK = "#1c2b36"
MUTED = "#5b6e7b"
GRID = "#dfe7ec"
LABEL_BOX = {"facecolor": "white", "edgecolor": "none", "pad": 1}  # 避免网格线穿过数值

matplotlib.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "SimHei",
    *matplotlib.rcParams["font.sans-serif"],
]
matplotlib.rcParams["axes.unicode_minus"] = False


def _axes(title, width):
    figure = Figure(figsize=(width, 4.8), dpi=100, layout="constrained")
    figure.get_layout_engine().set(w_pad=0.2, h_pad=0.2)
    axes = figure.subplots()
    axes.set_title(title, loc="left", fontsize=14, fontweight="bold", color=INK, pad=14)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.spines["bottom"].set_color(MUTED)
    axes.tick_params(colors=MUTED, length=0, labelsize=10)
    axes.yaxis.grid(True, color=GRID, linewidth=1)
    axes.set_axisbelow(True)
    return figure, axes


def bar_chart(title, data) -> Figure:
    """各科成绩柱状图，data 为 [(科目, 分数)]。"""
    labels, values = zip(*data)
    figure, axes = _axes(title, max(6.0, 1.3 * len(data) + 2))
    bars = axes.bar(labels, values, width=0.45, color=BLUE)
    axes.bar_label(bars, [format_score(v) for v in values], padding=4, color=INK, fontsize=11, bbox=LABEL_BOX)
    axes.set_xlim(-0.8, len(data) - 0.2)
    axes.set_ylim(0, max(100, max(values)) * 1.08)
    axes.tick_params(axis="x", labelcolor=INK, labelsize=11)
    return figure


def line_chart(title, data) -> Figure:
    """历次考试折线图，data 为 [(考试第次, 分数)]，横轴按真实第次留出间隔。"""
    exams, values = zip(*data)
    figure, axes = _axes(title, max(6.0, 0.9 * len(data) + 3))
    axes.plot(exams, values, color=BLUE, linewidth=2, marker="o", markersize=8)
    for exam, value in data:
        axes.annotate(
            format_score(value), (exam, value), xytext=(0, 10), textcoords="offset points",
            ha="center", color=INK, fontsize=11, bbox=LABEL_BOX,
        )
    axes.set_xlim(min(exams) - 0.5, max(exams) + 0.5)
    axes.set_ylim(0, max(100, max(values)) * 1.08)
    axes.set_xticks(exams, [f"第{exam}次" for exam in exams])
    axes.tick_params(axis="x", labelcolor=INK, labelsize=11)
    return figure


def save_chart(figure, directory, name):
    """以图表名保存 PNG，同名文件会被覆盖。"""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (re.sub(r'[\\/:*?"<>|]', "_", name) + ".png")
    figure.savefig(path, dpi=150)
    return path
