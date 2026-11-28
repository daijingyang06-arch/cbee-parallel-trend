# -*- coding: utf-8 -*-
"""
折线图：年度趋势（先用「企业数字化转型程度」做替代变量看效果）
------------------------------------------------------------------
说明：作业里的第一张图要看的是「高管数字化背景」随年份的变化。
      我们数据里暂时没有该变量，这里先用「数字化转型程度」（张永珅版本，
      = 数字化转型无形资产 / 无形资产净额）跑通图的形式；
      高管背景数据到位后，只需把 VAR 换成新变量名，图的结构完全一样。
"""
import pandas as pd, pyreadstat, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

for f in ["SimHei", "Microsoft YaHei"]:
    if any(f in x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [f]; break
plt.rcParams["axes.unicode_minus"] = False

BASE = r"E:\教学资料\人工智能开发与应用\261030"
d, _ = pyreadstat.read_dta(BASE + r"\上市公司_财务与数字化转型_综试区_合并.dta")

VAR = "数字化转型程度"          # ← 换成 "高管数字背景" 即可复用
g = d.groupby("year")[VAR].agg(["mean", "median", "count"]).reset_index()
g = g[g["count"] > 0]

fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))

# ---------- 左：均值 + 中位数 ----------
ax = axes[0]
ax.plot(g["year"], g["mean"], marker="o", ms=4, lw=2, color="#2F5597", label="均值")
ax.plot(g["year"], g["median"], marker="s", ms=3.5, lw=1.8, color="#C0504D",
        ls="--", label="中位数")
ax.axvspan(2013.6, 2014.4, color="#F2C14E", alpha=.18)
ax.annotate("2014 年源数据异常\n（零值占比 61%）", xy=(2014, 0.045), xytext=(2007.5, 0.015),
            fontsize=8, color="#8a6d1f",
            arrowprops=dict(arrowstyle="->", color="#8a6d1f", lw=1))
ax.set_xlabel("年份"); ax.set_ylabel(f"{VAR}（年均值 / 中位数）")
ax.set_title("图A  企业数字化转型程度的年度趋势（2001—2024）", fontsize=11, pad=10)
ax.set_xlim(2000.5, 2024.5); ax.set_ylim(0, 0.16)
ax.grid(ls="--", alpha=.35); ax.legend(frameon=False, fontsize=9, loc="upper left")

# ---------- 右：国企 vs 非国企 ----------
ax = axes[1]
soe = d.groupby(["year", "SOE"])[VAR].mean().unstack()
ax.plot(soe.index, soe[0.0], marker="o", ms=4, lw=2, color="#2F5597", label="非国有企业")
ax.plot(soe.index, soe[1.0], marker="^", ms=4, lw=2, color="#C0504D", label="国有企业")
ax.set_xlabel("年份"); ax.set_ylabel(f"{VAR}（年均值）")
ax.set_title("图B  分产权性质：国企与非国企的对比", fontsize=11, pad=10)
ax.set_xlim(2000.5, 2024.5); ax.set_ylim(0, 0.16)
ax.grid(ls="--", alpha=.35); ax.legend(frameon=False, fontsize=9, loc="upper left")

fig.text(0.5, -0.02, "注：本图为替代变量演示（企业数字化转型程度＝数字化转型无形资产/无形资产净额）。"
                     "「高管数字化背景」数据到位后替换变量，图形结构与解读方式完全相同。",
         ha="center", fontsize=8.5, color="#666")

plt.tight_layout()
plt.savefig(BASE + r"\政策变量\图_趋势折线图_替代变量.png", dpi=200, bbox_inches="tight")
print("saved")
print(g.round(4).to_string(index=False))
