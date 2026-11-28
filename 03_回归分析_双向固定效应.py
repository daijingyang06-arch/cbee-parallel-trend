# -*- coding: utf-8 -*-
"""
====================================================================
脚本名称：03_回归分析_双向固定效应.py
数据文件：上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta
研究主题：公司治理 → 企业绩效（双向固定效应面板回归）
被解释变量：ROA（总资产净利润率）
解释变量：Top1、Top1²、Indep、Dual、Mshare（治理变量）
控制变量：Size、Lev、Growth、ListAge、SOE
固定效应：公司（stkcd）+ 年份（year）；个体聚类稳健标准误
====================================================================

【怎么运行？】在本文件所在文件夹地址栏输入 cmd 回车，执行：
    python 03_回归分析_双向固定效应.py

【依赖】pandas、pyreadstat（读 .dta）、statsmodels、linearmodels、matplotlib
"""

import os
import sys

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from linearmodels.panel import PanelOLS

# ---------------- 中文字体 ----------------
for _f in ("Microsoft YaHei", "SimHei", "SimSun"):
    if any(x.name == _f for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [_f]
        break
plt.rcParams["axes.unicode_minus"] = False

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# ---------------- 路径 ----------------
数据文件夹 = os.path.dirname(os.path.abspath(__file__))
数据路径 = os.path.join(数据文件夹, "上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta")
输出文件夹 = os.path.join(数据文件夹, "回归结果")
os.makedirs(输出文件夹, exist_ok=True)


def 读数据():
    import pyreadstat
    df, meta = pyreadstat.read_dta(数据路径)
    print("【读取】成功读入", df.shape[0], "行 ×", df.shape[1], "列")
    return df


def 准备变量(df):
    """构造回归所需变量，并做必要的清洗。"""
    d = df[["stkcd", "year", "ROA", "Top1", "Indep", "Dual", "Mshare",
            "Size", "Lev", "Growth", "ListAge", "SOE"]].copy()

    # 数值化（防止 .dta 里被读成 object）
    for c in d.columns:
        d[c] = pd.to_numeric(d[c], errors="coerce")

    # 构造 Top1 的平方项（检验股权集中度与绩效的倒 U 型关系）
    d["Top1sq"] = d["Top1"] ** 2

    print("【变量】构造 Top1² 完成。")
    return d


def 缺失统计(d):
    print("\n【缺失】各变量缺失情况：")
    miss = d.isna().sum()
    print(miss[miss > 0].to_string() if (miss > 0).any() else "  无缺失")


def 回归(d):
    # 解释变量（含平方项）与全部自变量
    X_cols = ["Top1", "Top1sq", "Indep", "Dual", "Mshare"]
    ctrl_cols = ["Size", "Lev", "Growth", "ListAge", "SOE"]

    # 删除缺失，做面板索引
    model_df = d[["stkcd", "year", "ROA"] + X_cols + ctrl_cols].dropna().copy()
    panel = model_df.set_index(["stkcd", "year"])
    print("\n【样本】回归样本", panel.shape[0], "行，",
          panel.index.get_level_values(0).nunique(), "家公司，",
          panel.index.get_level_values(1).nunique(), "年")

    y = panel["ROA"]

    # 模型1：只放治理变量（不加控制变量）
    # 模型2：治理变量 + 控制变量（完整模型）
    m1 = PanelOLS(y, panel[X_cols], entity_effects=True, time_effects=True,
                  drop_absorbed=True).fit(cov_type="clustered", cluster_entity=True)
    m2 = PanelOLS(y, panel[X_cols + ctrl_cols], entity_effects=True, time_effects=True,
                  drop_absorbed=True).fit(cov_type="clustered", cluster_entity=True)

    return m1, m2, X_cols, ctrl_cols


def 打印摘要(m, 标题):
    print("\n" + "=" * 78)
    print("  " + 标题)
    print("=" * 78)
    print(m.summary)
    print(f"  组内R²={m.rsquared_within:.4f}  整体R²={m.rsquared:.4f}  "
          f"样本N={m.nobs}")


def 汇总表(m, 输出名):
    tbl = pd.DataFrame({
        "变量": m.params.index,
        "系数": m.params.values,
        "标准误": m.std_errors.values,
        "t值": m.tstats.values,
        "p值": m.pvalues.values,
        "95%下限": m.conf_int()["lower"].values,
        "95%上限": m.conf_int()["upper"].values,
    })
    tbl["显著性"] = tbl["p值"].apply(
        lambda p: "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
    )
    # 变量中文名
    名 = {"Top1": "第一大股东持股", "Top1sq": "第一大股东持股²",
          "Indep": "独立董事占比", "Dual": "两职合一", "Mshare": "管理层持股",
          "Size": "公司规模", "Lev": "资产负债率", "Growth": "营收增长率",
          "ListAge": "上市年限", "SOE": "产权性质"}
    tbl["变量含义"] = tbl["变量"].map(名).fillna(tbl["变量"])
    tbl.to_csv(os.path.join(输出文件夹, 输出名), index=False, encoding="utf-8-sig")
    print(f"  系数表已保存：{os.path.join(输出文件夹, 输出名)}")
    return tbl


def 森林图(tbl, 输出名, 标题):
    fig, ax = plt.subplots(figsize=(8, 1.5 + 0.5 * len(tbl)), dpi=160)
    ypos = np.arange(len(tbl))[::-1]
    ax.errorbar(tbl["系数"], ypos,
                xerr=[tbl["系数"] - tbl["95%下限"], tbl["95%上限"] - tbl["系数"]],
                fmt="o", color="#2b6cb0", ecolor="#4a5568", elinewidth=1.4,
                capsize=3.5, markersize=6, zorder=3)
    ax.axvline(0, color="#c53030", lw=1, ls="--", zorder=1)
    ax.set_yticks(ypos)
    ax.set_yticklabels(tbl["变量含义"])
    ax.set_xlabel("系数估计值（95% 置信区间）")
    ax.set_title(标题, fontsize=12, pad=12)
    ax.grid(axis="x", ls=":", alpha=0.5, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(输出文件夹, 输出名), bbox_inches="tight")
    print(f"  系数图已保存：{os.path.join(输出文件夹, 输出名)}")


def 结论(tbl):
    print("\n" + "-" * 78)
    print("结论速览：")
    for _, r in tbl.iterrows():
        direction = "正向" if r["系数"] > 0 else "负向"
        if r["p值"] < 0.01:
            sig = "显著"
        elif r["p值"] < 0.05:
            sig = "显著"
        elif r["p值"] < 0.1:
            sig = "边际显著"
        else:
            sig = "不显著"
        print(f"  {r['变量含义']:<14} {direction} {r['系数']:+.4f}（{sig}, p={r['p值']:.3f}）")


def main():
    df = 读数据()
    d = 准备变量(df)
    缺失统计(d)
    m1, m2, X_cols, ctrl_cols = 回归(d)

    打印摘要(m1, "模型1：治理变量（无控制变量）")
    打印摘要(m2, "模型2：治理变量 + 控制变量（完整模型）")

    t1 = 汇总表(m1, "模型1_系数表.csv")
    t2 = 汇总表(m2, "模型2_系数表.csv")
    森林图(t1, "模型1_系数森林图.png", "模型1：治理变量对 ROA 的影响")
    森林图(t2, "模型2_系数森林图.png", "模型2：治理变量（含控制变量）对 ROA 的影响")

    print("\n========== 完整模型（模型2）结论 ==========")
    结论(t2)
    print("\n全部完成！结果文件在：", 输出文件夹)


if __name__ == "__main__":
    main()
