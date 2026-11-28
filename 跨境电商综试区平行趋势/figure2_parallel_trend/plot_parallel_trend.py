# -*- coding: utf-8 -*-
"""
复刻：图2  跨境电商综试区企业出口规模平行趋势
（事件研究法 / 动态 DID 系数图，横轴=政策前后相对年份，纵轴=政策效应）

运行：python plot_parallel_trend.py
输出：图2_跨境电商综试区企业出口规模平行趋势.png / .pdf
"""

import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

# ------------------------------------------------------------------ 全局样式
mpl.rcParams["axes.unicode_minus"] = False
# Times New Roman 排数字、宋体排汉字（matplotlib>=3.6 支持逐字回退）
mpl.rcParams["font.family"] = ["Times New Roman", "SimSun"]
mpl.rcParams["font.size"] = 11
mpl.rcParams["mathtext.fontset"] = "stix"

SIMHEI = FontProperties(fname=r"C:\Windows\Fonts\simhei.ttf")

# 原图配色：暗青灰色折线 + 近黑色圆点 + 深灰误差棒
C_LINE = "#31474E"
C_DOT = "#1A1A1A"
C_ERR = "#3A3A3A"
C_AXIS = "#33403F"

# ------------------------------------------------------------------ 读取数据
df = pd.read_csv("data_event_study.csv")
x = df["event_time"].to_numpy()
y = df["coef"].to_numpy()
lo = df["ci_low"].to_numpy()
hi = df["ci_high"].to_numpy()

fig, ax = plt.subplots(figsize=(6.6, 5.15))
fig.subplots_adjust(left=0.145, right=0.965, top=0.965, bottom=0.185)

# ------------------------------------------------------------------ 参考线
ax.axhline(0, color=C_AXIS, lw=1.1, zorder=1)                    # 水平零线
ax.axvline(0, color=C_AXIS, lw=1.1, ls=(0, (1.5, 2.2)), zorder=1)  # 政策时点虚线（点线）

# ------------------------------------------------------------------ 置信区间 + 折线
ax.errorbar(
    x, y, yerr=[y - lo, hi - y],
    fmt="none", ecolor=C_ERR, elinewidth=1.0,
    capsize=3.2, capthick=1.0, zorder=2,
)
ax.plot(x, y, color=C_LINE, lw=1.05, zorder=3,
        solid_capstyle="round", solid_joinstyle="round")
ax.plot(x, y, "o", ms=5.0, mfc=C_DOT, mec=C_DOT, mew=0.6, zorder=4)

# ------------------------------------------------------------------ 坐标轴
ax.set_xlim(-8.6, 5.55)
ax.set_ylim(-0.235, 0.645)

ax.set_xticks(range(-8, 6))
ax.set_xticklabels([f"{i}" for i in range(-8, 6)])
ax.set_yticks([-0.2, 0.0, 0.2, 0.4, 0.6])
ax.set_yticklabels(["-0.2", "0", "0.2", "0.4", "0.6"], rotation=90, va="center")

ax.tick_params(axis="both", which="major", direction="out", length=3.6,
               width=1.0, color=C_AXIS, labelsize=11, pad=4)

for s in ax.spines.values():
    s.set_linewidth(1.05)
    s.set_color(C_AXIS)
    s.set_zorder(5)

ax.set_xlabel("政策前后", fontsize=12.5, labelpad=2)
ax.set_ylabel("政策效应", fontsize=12.5, labelpad=8)
ax.grid(False)

# ------------------------------------------------------------------ 图题（置于图下方，中文期刊体例）
fig.text(0.555, 0.045, "图 2  跨境电商综试区企业出口规模平行趋势",
         ha="center", va="center", fontsize=13.5, fontproperties=SIMHEI)

fig.savefig("图2_跨境电商综试区企业出口规模平行趋势.png", dpi=600,
            facecolor="white", bbox_inches="tight", pad_inches=0.05)
fig.savefig("图2_跨境电商综试区企业出口规模平行趋势.pdf",
            facecolor="white", bbox_inches="tight", pad_inches=0.05)
print("done:", x.tolist())
