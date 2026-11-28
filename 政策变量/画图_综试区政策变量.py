# -*- coding: utf-8 -*-
"""画政策变量的描述性图：综试区的扩张过程 + 样本覆盖率"""
import pandas as pd, pyreadstat, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文字体（Windows 自带黑体）
for f in ["SimHei", "Microsoft YaHei"]:
    if any(f in x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [f]; break
plt.rcParams["axes.unicode_minus"] = False

BASE = r"E:\教学资料\人工智能开发与应用\261030"
d, _ = pyreadstat.read_dta(BASE + r"\上市公司_财务与数字化转型_综试区_合并.dta")
pol = pd.read_csv(BASE + r"\政策变量\跨境电商综试区_名单与设立年份.csv")

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))

# ---- 左图：综试区数量扩张 -------------------------------------------------
by_year = pol.groupby("设立年份").size()
years = list(range(2014, 2024))
new = [by_year.get(y, 0) for y in years]
cum, c = [], 0
for v in new:
    c += v; cum.append(c)

ax = axes[0]
ax.bar(years, new, color="#BBD3E8", edgecolor="#4A7EBB", label="当年新设数量")
ax2 = ax.twinx()
ax2.plot(years, cum, color="#C0504D", marker="o", lw=2, label="累计数量")
prev = -1
for x, y in zip(years, cum):          # 只在累计数发生变化处标注，避免连续相同值重叠
    if y != prev and y > 0:
        ax2.annotate(str(y), (x, y), textcoords="offset points", xytext=(0, 9),
                     ha="center", fontsize=8, color="#C0504D")
    prev = y
ax.set_xlabel("年份"); ax.set_ylabel("当年新设（个）")
ax2.set_ylabel("累计综试区（个）", color="#C0504D")
ax.set_title("图1  跨境电商综试区的分批扩张（2015—2022，共 165 个）", fontsize=11, pad=10)
ax.set_xticks(years); ax.grid(axis="y", ls="--", alpha=.35)
ax2.set_ylim(0, 195)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8, frameon=False)

# ---- 右图：样本中受政策覆盖的企业占比 --------------------------------------
ax = axes[1]
cov = d.groupby("year").agg(cover=("Post", "mean"), n=("Post", "size"))
cov["cover"] *= 100
ax.plot(cov.index, cov["cover"], color="#4A7EBB", marker="o", ms=4, lw=2)
ax.fill_between(cov.index, 0, cov["cover"], color="#4A7EBB", alpha=.12)
for x, y in zip(cov.index, cov["cover"]):
    if x in (2015, 2016, 2018, 2019, 2020, 2022, 2024):
        ax.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8)
ax.set_xlabel("年份"); ax.set_ylabel("处于政策实施期（Post=1）的企业占比（%）")
ax.set_title("图2  样本企业被综试区政策覆盖的比例", fontsize=11, pad=10)
ax.set_ylim(0, 105); ax.set_xlim(2001, 2024.9); ax.grid(ls="--", alpha=.35)

plt.tight_layout()
plt.savefig(BASE + r"\政策变量\图_综试区政策变量.png", dpi=200, bbox_inches="tight")
print("已保存 图_综试区政策变量.png")
print(cov["cover"].round(2).to_string())
