# -*- coding: utf-8 -*-
"""
脚本名称：02_生成描述性统计表_doc.py
目    标：把主要变量的描述性统计结果绘制成 Word 文档中的「三线表」
排版要求：
    - 表头、变量名、统计量名一律使用中文
    - 三线表：上下两条线较粗，中间一条线较细（学术论文标准格式）
    - 数据保留 4 位小数
    - 标题用黑体、居中
    - 其他中文（表格内容）用楷体
"""

import pandas as pd
import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------- 0. 读取数据并计算描述统计 ----------
数据文件夹 = os.path.dirname(os.path.abspath(__file__))
数据路径 = os.path.join(数据文件夹, "上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta")
df = pd.read_stata(数据路径)

# 主要变量及其中文名称
变量 = ["Size", "Lev", "ROA", "ROE", "ATO", "Cashflow", "Growth",
        "TobinQ", "Board", "Indep", "Top1", "INST"]
中文名 = {
    "Size": "公司规模", "Lev": "资产负债率", "ROA": "总资产收益率",
    "ROE": "净资产收益率", "ATO": "总资产周转率", "Cashflow": "现金流",
    "Growth": "成长性", "TobinQ": "托宾Q", "Board": "董事会规模",
    "Indep": "独立董事比例", "Top1": "第一大股东持股比例", "INST": "机构投资者持股比例",
}

# 描述统计：样本量、均值、标准差、最小值、中位数、最大值
描述 = df[变量].describe().T[["count", "mean", "std", "min", "50%", "max"]]
描述 = 描述.rename(columns={"50%": "median"})
描述 = 描述.round(4)  # 保留 4 位小数

# ---------- 1. 创建 Word 文档 ----------
doc = Document()

# 设置正文默认字体为楷体（含中文字体）
style = doc.styles["Normal"]
style.font.name = "楷体"
style.font.size = Pt(10.5)  # 五号字
style.element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")

# ---------- 2. 标题（黑体、居中） ----------
标题 = doc.add_paragraph()
标题.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = 标题.add_run("表1 主要变量的描述性统计")
run.font.name = "黑体"
run.font.size = Pt(14)
run.font.bold = True
run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

# 表头说明行（居中、楷体，作为表内注释）
注释 = doc.add_paragraph()
注释.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = 注释.add_run("样本量   均值   标准差   最小值   中位数   最大值")
r.font.name = "楷体"
r.font.size = Pt(10.5)
r._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")

# ---------- 3. 构建表格 ----------
# 列：变量名 + 6 个统计量，共 7 列；行：表头 1 行 + 12 个变量
def 设置垂直居中(单元格):
    """让单元格内容在垂直方向上也居中"""
    tcPr = 单元格._tc.get_or_add_tcPr()
    vAlign = OxmlElement("w:vAlign")
    vAlign.set(qn("w:val"), "center")
    tcPr.append(vAlign)


表格 = doc.add_table(rows=1, cols=7)
表格.alignment = WD_TABLE_ALIGNMENT.CENTER

# 表头
表头 = ["变量", "样本量", "均值", "标准差", "最小值", "中位数", "最大值"]
for i, 名 in enumerate(表头):
    单元格 = 表格.rows[0].cells[i]
    单元格.text = 名
    p = 单元格.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = p.runs[0]
    rr.font.name = "楷体"
    rr.font.size = Pt(10.5)
    rr.font.bold = True
    rr._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")
    设置垂直居中(单元格)

# 数据行
for var in 变量:
    行 = 表格.add_row().cells
    数据 = 描述.loc[var]
    行[0].text = 中文名[var]
    行[1].text = f"{int(数据['count'])}"
    行[2].text = f"{数据['mean']:.4f}"
    行[3].text = f"{数据['std']:.4f}"
    行[4].text = f"{数据['min']:.4f}"
    行[5].text = f"{数据['median']:.4f}"
    行[6].text = f"{数据['max']:.4f}"
    for 单元格 in 行:
        p = 单元格.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = p.runs[0]
        rr.font.name = "楷体"
        rr.font.size = Pt(10.5)
        rr._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")
        设置垂直居中(单元格)


# ---------- 4. 设置三线表边框 ----------
# 原理：Word 表格默认全边框，三线表需要「去掉所有框线，只保留三条横线」。
# 上边线、下边线较粗，表头下方的中间线较细。

def 设置边框(表格):
    tbl = 表格._tbl
    tblPr = tbl.tblPr
    # 去掉表格默认的全部边框
    tblBorders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "auto")
        tblBorders.append(el)
    tblPr.append(tblBorders)

设置边框(表格)


def 设置单元格上下边框(单元格, 上=None, 下=None):
    """给指定单元格加上边框线，上/下参数传 (粗细, 是否显示)。

    关键点：一个单元格的 tcPr 里只能有一个 <w:tcBorders>，上下边线必须
    放进同一个 tcBorders 里。所以这里先查找是否已存在 tcBorders，
    存在就复用、不存在才新建，避免出现多个 tcBorders 互相覆盖。
    """
    tcPr = 单元格._tc.get_or_add_tcPr()
    # 复用已有的 tcBorders（若存在），否则新建一个
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    if 上:
        sz, val = 上
        el = OxmlElement("w:top")
        el.set(qn("w:val"), val)   # single = 实线
        el.set(qn("w:sz"), str(sz))  # 线宽，单位 1/8 磅
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        tcBorders.append(el)
    if 下:
        sz, val = 下
        el = OxmlElement("w:bottom")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        tcBorders.append(el)


# 上边线（粗，1.5 磅 = 12）与下边线（粗），中间线（细，0.75 磅 = 6）
粗线 = (12, "single")
细线 = (6, "single")

首行 = 表格.rows[0]
末行 = 表格.rows[-1]

# 第一行每个单元格：上边线粗 + 下边线细（表头与数据之间的线），一次调用同时设置
for c in 首行.cells:
    设置单元格上下边框(c, 上=粗线, 下=细线)

# 最后一行每个单元格：下边线粗
for c in 末行.cells:
    设置单元格上下边框(c, 下=粗线)


# ---------- 5. 表注 ----------
表注 = doc.add_paragraph()
r = 表注.add_run("注：数据来源于上市公司面板数据（2001—2024 年），已剔除金融行业与 ST/PT 样本，并对连续变量进行缩尾处理。")
r.font.name = "楷体"
r.font.size = Pt(9)
r._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")

# ---------- 6. 保存 ----------
输出路径 = os.path.join(数据文件夹, "主要变量描述性统计表.docx")
doc.save(输出路径)
print("已生成文档：", 输出路径)
