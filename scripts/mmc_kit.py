#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "openpyxl>=3.1",
#   "pymupdf>=1.24",
# ]
# ///
"""CLI utility toolkit for the 7-stage mathematical modeling competition workflow.

All subcommands are read-only on existing inputs, write detailed outputs to
target files/directories, and emit concise status summaries to stdout.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path
from typing import Any


CN_NUMS = [
    "",
    "一",
    "二",
    "三",
    "四",
    "五",
    "六",
    "七",
    "八",
    "九",
    "十",
]


def _q_label(idx: int) -> str:
    if 1 <= idx <= 10:
        return f"问题{CN_NUMS[idx]}"
    return f"问题{idx}"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_if_allowed(path: Path, content: str, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def cmd_init_workspace(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    n_q = args.questions
    title = args.title or "数学建模竞赛赛题"
    force = args.force

    dirs = [
        root / "01 数据" / "cleaned",
        root / "02 题目和任务拆解",
    ]
    for i in range(1, n_q + 1):
        qdir = root / f"{i + 2:02d} {_q_label(i)}"
        dirs.extend([
            qdir / "01 代码",
            qdir / "02 结果",
            qdir / "03 论文使用的图和表",
        ])

    paper_idx = n_q + 3
    review_idx = n_q + 4
    paper_dir = root / f"{paper_idx:02d} 论文"
    review_dir = root / f"{review_idx:02d} 评审"
    dirs.extend([
        paper_dir / "01 模板",
        paper_dir / "02 实验结论库",
        paper_dir / "03 论文latex文稿",
        paper_dir / "04 PDF 成稿",
        review_dir,
    ])

    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    agents_md = f"""# 项目协作约定（{title}）

## 核心原则

- **原始数据只读**：`01 数据/` 下的官方原始文件严禁覆盖或直接编辑；任何结构修复均由脚本读取原件后输出至 `01 数据/cleaned/` 并附带审计报告。
- **计算与论文图表解耦**：求解/实验脚本写入 `02 结果/`；各题 `q*_paper_assets.py` 仅读取 `02 结果/` 并生成 `03 论文使用的图和表/` 中的定稿图表。
- **单一事实源**：`{paper_idx:02d} 论文/02 实验结论库/`（含 `00_总控口径与跨题核对账本.md`）为论文数值与图表口径的唯一事实源，禁止跨口径拼凑或手改 `.tex` 表格数字。
- **独立复核与环境卫生**：每题须配套独立读盘校验脚本 `verify_q*.py`；代码仅使用基于 `Path(__file__)` 的相对路径，运行 Python 统一设置 `PYTHONDONTWRITEBYTECODE=1`。
- **交付与匿名规范**：`{paper_idx:02d} 论文/04 PDF 成稿/` 仅保留最终纯 PDF 成稿；正文、图表与代码注释严禁残留参赛队编号、学校或个人身份信息。
"""

    ssot_readme = f"""# {title}——论文实验结论库

> 本目录为 `{paper_idx:02d} 论文/03 论文latex文稿/` 的**单一事实源（Single Source of Truth）**。

## 一、文件清单

- [00_总控口径与跨题核对账本.md](./00_总控口径与跨题核对账本.md)
""" + "\n".join(
        f"- [0{i}_{_q_label(i)}_核心结论.md](./0{i}_{_q_label(i)}_核心结论.md)"
        for i in range(1, n_q + 1)
    ) + """

## 二、全论文选用图表总清单（严格控制配额）

| 编号 | 所在目录 (`03 论文使用的图和表/`) | 对应题号与章节 | 核心展示内容 |
| :--- | :--- | :--- | :--- |
| 图 1 | 待填写 | 待填写 | 待填写 |
| 表 1 | 待填写 | 待填写 | 待填写 |

## 三、写作用料红线

1. 一题一主模型，其余敏感性/消融/对比实验作为稳健性背书。
2. 正面呈现负结果、不可行边界与治理成本，保持客观克制。
3. 严禁在正文中使用内部实验代号或代码变量名。
"""

    ledger_md = """# 总控口径与跨题核对账本

## 1. 权威数据入口与审计事实

- **原始只读数据**：`01 数据/<原始文件名>`（SHA-256: `待填写`）
- **清洗后唯一计算入口**：`01 数据/cleaned/<清洗版文件名>`（SHA-256: `待填写`）
- **全局核心常量**：`待锁定`

## 2. 跨题核心数字核对清单

| 核对维度 | 最终采信权威值 | 上游来源与校验脚本 | 状态 |
| :--- | :--- | :--- | :--- |
| 示例：总样本数 / 可行实体数 | 待填写 | `clean_data.py` | 待核对 |
"""

    written = 0
    for target, content in [
        (root / "AGENTS.md", agents_md),
        (paper_dir / "02 实验结论库" / "README.md", ssot_readme),
        (paper_dir / "02 实验结论库" / "00_总控口径与跨题核对账本.md", ledger_md),
    ]:
        if _write_if_allowed(target, content, force):
            written += 1

    print(f"Workspace initialized at: {root}")
    print(f"Created {len(dirs)} directories ({n_q} problems, paper={paper_dir.name}, review={review_dir.name}); wrote {written} starter docs.")
    return 0


def cmd_init_task_table(args: argparse.Namespace) -> int:
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n_q = args.questions
    max_figs = args.max_figs
    max_tables = args.max_tables

    matrix_headers = [
        "模块编号",
        "所属问题",
        "模块分类",
        "任务名称与核心方法",
        "输入依赖",
        "输出文件(02 结果)",
        "正文图表归属",
        "独立校验项",
        "状态",
    ]
    matrix_rows: list[list[str]] = [
        ["D-01", "数据体检", "明面必备", "原始数据法医级审计与清洗(仅读原件)", "01 数据/原始数据", "01 数据/cleaned/data_cleaning_audit.{json,md}", "清洗对照表(不编号)", "SHA-256+跨表总量对齐", "待开始"],
    ]
    for i in range(1, n_q + 1):
        ql = _q_label(i)
        matrix_rows.extend([
            [f"Q{i}-1", ql, "明面必备", f"{ql} 主模型构建与核心求解", "cleaned/ 与上游结果", f"{i+2:02d} {ql}/02 结果/core_summary.json", f"图{min(i, max_figs)} / 表{min(2*i-1, max_tables)}", "约束可行性+目标值复算", "待开始"],
            [f"Q{i}-2", ql, "拓展实验", f"{ql} 稳健性/敏感性/算法对照实验", f"{i+2:02d} {ql}/02 结果/", f"{i+2:02d} {ql}/02 结果/robustness_benchmark.csv", "正文一句话稳健性背书或子图", "多种子/多口径一致率", "待开始"],
            [f"Q{i}-3", ql, "独立校验", f"{ql} 独立读盘复算与TeX转义核查", f"{i+2:02d} {ql}/02 结果/ & 03 论文使用的图和表/", f"{i+2:02d} {ql}/02 结果/verification_report.json", "无", "all_passed == true", "待开始"],
        ])

    if out_path.suffix.lower() == ".csv":
        with out_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(matrix_headers)
            writer.writerows(matrix_rows)
        print(f"Task breakdown CSV written to: {out_path} ({len(matrix_rows)} rows)")
        return 0

    try:
        import openpyxl
        from openpyxl.styles import Alignment, Font, PatternFill
    except ImportError:
        sys.stderr.write("ERROR: openpyxl is required for .xlsx output. Use .csv or install openpyxl.\n")
        return 2

    wb = openpyxl.Workbook()
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    # Sheet 1: Rules & quotas
    ws1 = wb.active
    ws1.title = "01_总规则与图表配额"
    ws1.append(["类别", "控制项", "约束标准", "责任脚本/阶段", "核验方式"])
    rules_rows = [
        ["篇幅与模板", "正文页数上限", "16–20 页（摘要 ≤ 1 页，严格套用官方模板）", "Stage 6 & 7", "render-pdf + 视觉审阅"],
        ["图表配额", "编号图总数上限", f"≤ {max_figs} 张（建议多子图组合）", "Stage 4 & 5", "audit-paper"],
        ["图表配额", "编号表总数上限", f"≤ {max_tables} 张（booktabs 精简三线表）", "Stage 4 & 5", "audit-paper"],
        ["语言与规范", "图表与术语规范", "全中文呈现；首次术语中文(英文)；禁内部代号", "Stage 5 & 6", "audit-paper"],
        ["引用规范", "参考文献要求", "按赛题配额补齐并统一上标引用格式", "Stage 6", "audit-paper"],
        ["数据口径", "单一事实源", "所有数值溯源至 02 实验结论库与 00_总控账本", "Stage 2 & 6", "跨题核对子代理"],
        ["匿名与交付", "纯 PDF 与脱敏", "04 PDF 成稿 仅留 PDF；零身份占位符", "Stage 6 & 7", "audit-paper + 终审"],
    ]
    for r in rules_rows:
        ws1.append(r)

    # Sheet 2: Task matrix
    ws2 = wb.create_sheet("02_分题任务与实验矩阵")
    ws2.append(matrix_headers)
    for r in matrix_rows:
        ws2.append(r)

    # Sheet 3: Audit tracker
    ws3 = wb.create_sheet("03_评审与收口台账")
    ws3.append(["轮次/轨道", "评审对象", "P0硬伤数", "P1重要数", "P2次要数", "处理策略", "复核状态", "备注"])
    ws3.append(["Round 1 代码评审", "Q1–QN 代码与跨题对账", 0, 0, 0, "全清 P0/P1", "待执行", "并行分题只读子代理"])
    ws3.append(["Round 2 代码复审", "修改后全量重跑与回归检查", 0, 0, 0, "确认 P0=0 且冻结 P2", "待执行", "仅做高精度定点修复"])
    ws3.append(["PDF 视觉巡检", "render-pdf 分页 PNG 检查", 0, 0, 0, "溢出/越节/重叠清零", "待执行", "由轻量视觉子代理返回纯文本"])

    for ws in (ws1, ws2, ws3):
        ws.freeze_panes = "A2"
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        for col in ws.columns:
            max_len = max((len(str(c.value or "")) for c in col), default=10)
            ws.column_dimensions[col[0].column_letter].width = min(max(max_len * 1.35, 12), 42)

    wb.save(out_path)
    print(f"Task breakdown workbook written to: {out_path} (3 sheets, {len(matrix_rows)} task rows)")
    return 0


def _infer_type(v: Any) -> str:
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return "empty"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, float):
        if math.isnan(v):
            return "empty"
        return "float"
    s = str(v).strip()
    try:
        float(s)
        return "num_str"
    except ValueError:
        return "str"


def _to_float(v: Any) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        if isinstance(v, float) and math.isnan(v):
            return None
        return float(v)
    try:
        return float(str(v).strip())
    except ValueError:
        return None


def cmd_audit_excel(args: argparse.Namespace) -> int:
    try:
        import openpyxl
    except ImportError:
        sys.stderr.write("ERROR: openpyxl is required for audit-excel.\n")
        return 2

    in_path = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not in_path.exists():
        sys.stderr.write(f"ERROR: Input Excel file not found: {in_path}\n")
        return 2

    sha256 = _sha256(in_path)
    wb = openpyxl.load_workbook(in_path, read_only=True, data_only=True)

    sheets_report: list[dict[str, Any]] = []
    all_anomalies: list[dict[str, Any]] = []
    summary_text_blobs: list[tuple[str, str]] = []
    sheet_numeric_sums: list[dict[str, Any]] = []

    numeric_header_hints = (
        "负载", "续航", "精度", "成本", "价格", "预算", "面积", "任务量",
        "人力", "自由度", "阈值", "评分", "得分", "台数", "上限", "下限",
        "经度", "纬度", "kg", "mm", "万元", "(h)", "m²",
    )

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        raw_rows = list(ws.iter_rows(values_only=True))
        non_empty_rows = [(idx + 1, list(r)) for idx, r in enumerate(raw_rows) if any(c is not None and str(c).strip() != "" for c in r)]

        if not non_empty_rows:
            sheets_report.append({
                "sheet": sheet_name,
                "row_count": 0,
                "col_count": 0,
                "header_row": None,
                "anomalies": ["Empty worksheet"],
            })
            continue

        # Detect banner row above actual header row
        first_idx, first_vals = non_empty_rows[0]
        first_nn = sum(1 for c in first_vals if c is not None and str(c).strip() != "")
        header_pos = 0
        banner_title = None
        if len(non_empty_rows) >= 2:
            sec_idx, sec_vals = non_empty_rows[1]
            sec_nn = sum(1 for c in sec_vals if c is not None and str(c).strip() != "")
            if first_nn <= 2 and sec_nn >= 3:
                header_pos = 1
                banner_title = " | ".join(str(c).strip() for c in first_vals if c is not None and str(c).strip() != "")

        header_row_num, header_raw = non_empty_rows[header_pos]
        max_cols = max(len(r) for _, r in non_empty_rows[header_pos:])
        headers = [
            str(header_raw[c]).strip() if c < len(header_raw) and header_raw[c] is not None else f"COL_{c+1}"
            for c in range(max_cols)
        ]
        # Trim trailing completely empty columns
        while max_cols > 0 and headers[max_cols - 1].startswith("COL_") and all(
            (max_cols - 1 >= len(r) or r[max_cols - 1] is None or str(r[max_cols - 1]).strip() == "")
            for _, r in non_empty_rows[header_pos + 1:]
        ):
            max_cols -= 1
            headers.pop()

        data_rows = [r for _, r in non_empty_rows[header_pos + 1:]]

        # Collect prose from summary/description sheets for cross-reconciliation hints
        if any(k in sheet_name for k in ("说明", "summary", "README", "说明表")):
            for _, r in non_empty_rows:
                line = " | ".join(str(c).strip() for c in r if c is not None and str(c).strip() != "")
                summary_text_blobs.append((sheet_name, line))

        sheet_anomalies: list[dict[str, Any]] = []
        col_summaries: list[dict[str, Any]] = []

        # Duplicate / blank headers
        seen_headers: dict[str, int] = {}
        for c_idx, h in enumerate(headers):
            if h.startswith("COL_"):
                sheet_anomalies.append({
                    "sheet": sheet_name,
                    "column": h,
                    "col_index": c_idx + 1,
                    "severity": "P1",
                    "reason": "Blank header cell with non-empty data below",
                })
            if h in seen_headers:
                sheet_anomalies.append({
                    "sheet": sheet_name,
                    "column": h,
                    "col_index": c_idx + 1,
                    "severity": "P1",
                    "reason": f"Duplicate header name (first at col {seen_headers[h]})",
                })
            else:
                seen_headers[h] = c_idx + 1

        col_numeric_stats: dict[str, dict[str, Any]] = {}
        for c_idx, h in enumerate(headers):
            vals = [r[c_idx] if c_idx < len(r) else None for r in data_rows]
            type_counts: dict[str, int] = {}
            nums: list[float] = []
            neg_count = 0
            sentinel_m1 = 0
            for v in vals:
                t = _infer_type(v)
                type_counts[t] = type_counts.get(t, 0) + 1
                fv = _to_float(v)
                if fv is not None:
                    nums.append(fv)
                    if fv < 0:
                        neg_count += 1
                    if fv == -1.0:
                        sentinel_m1 += 1

            col_info: dict[str, Any] = {
                "col_index": c_idx + 1,
                "header": h.replace("\n", " "),
                "non_empty": len(vals) - type_counts.get("empty", 0),
                "empty_count": type_counts.get("empty", 0),
                "type_counts": type_counts,
                "negative_count": neg_count,
                "sentinel_minus1_count": sentinel_m1,
            }
            if nums:
                col_info.update({
                    "min": round(min(nums), 6),
                    "median": round(statistics.median(nums), 6),
                    "max": round(max(nums), 6),
                    "sum": round(sum(nums), 6),
                })
                col_numeric_stats[h] = col_info
                sheet_numeric_sums.append({
                    "sheet": sheet_name,
                    "header": h.replace("\n", " "),
                    "sum": round(sum(nums), 6),
                    "count": len(nums),
                })
            col_summaries.append(col_info)

            h_flat = h.replace("\n", " ")
            str_count = type_counts.get("str", 0)
            num_count = len(nums)

            # Heuristic 1: numeric-named column contains strings
            if any(k in h_flat.lower() for k in numeric_header_hints) and str_count > 0 and num_count == 0:
                sheet_anomalies.append({
                    "sheet": sheet_name,
                    "column": h_flat,
                    "col_index": c_idx + 1,
                    "severity": "P0",
                    "reason": f"Numeric/unit header '{h_flat}' contains only strings ({str_count} rows) — possible column shift",
                })
            elif any(k in h_flat.lower() for k in numeric_header_hints) and str_count > 0 and num_count > 0:
                sheet_anomalies.append({
                    "sheet": sheet_name,
                    "column": h_flat,
                    "col_index": c_idx + 1,
                    "severity": "P1",
                    "reason": f"Mixed types in numeric-named column '{h_flat}': {num_count} numeric vs {str_count} string",
                })

            # Heuristic 2: domain/range checks suggestive of header shift
            if nums:
                mn, md, mx = min(nums), statistics.median(nums), max(nums)
                if "定位精度" in h_flat and "mm" in h_flat.lower() and md > 5.0:
                    sheet_anomalies.append({
                        "sheet": sheet_name,
                        "column": h_flat,
                        "col_index": c_idx + 1,
                        "severity": "P1",
                        "reason": f"Precision(mm) median={md} is unusually coarse (>5mm) — verify column alignment/units",
                    })
                if "适配分阈值" in h_flat and mx <= 2.0:
                    sheet_anomalies.append({
                        "sheet": sheet_name,
                        "column": h_flat,
                        "col_index": c_idx + 1,
                        "severity": "P1",
                        "reason": f"Match threshold max={mx} (looks like 0-1 ratio or shifted column; verify against 0-100 score scale)",
                    })
                if "泛化分" in h_flat and mx <= 25.0 and len(nums) >= 5:
                    sheet_anomalies.append({
                        "sheet": sheet_name,
                        "column": h_flat,
                        "col_index": c_idx + 1,
                        "severity": "P1",
                        "reason": f"Intelligence/generalization score max={mx} is unusually low (<=25) — check for column shift",
                    })
                if ("台数上限" in h_flat or "数量上限" in h_flat) and md > 20:
                    sheet_anomalies.append({
                        "sheet": sheet_name,
                        "column": h_flat,
                        "col_index": c_idx + 1,
                        "severity": "P1",
                        "reason": f"Per-site unit cap median={md} exceeds typical small-site fleet size — verify column alignment",
                    })

        # Heuristic 3: per-site cap >> labor comparison when both exist
        labor_key = next((k for k in col_numeric_stats if "人力" in k), None)
        cap_key = next((k for k in col_numeric_stats if "台数上限" in k), None)
        if labor_key and cap_key:
            l_med = col_numeric_stats[labor_key]["median"]
            c_med = col_numeric_stats[cap_key]["median"]
            if l_med > 0 and c_med > 3 * l_med:
                sheet_anomalies.append({
                    "sheet": sheet_name,
                    "column": cap_key.replace("\n", " "),
                    "col_index": col_numeric_stats[cap_key]["col_index"],
                    "severity": "P0",
                    "reason": f"Site unit cap median ({c_med}) > 3x replaceable labor median ({l_med}) — strong signal of shifted headers",
                })

        all_anomalies.extend(sheet_anomalies)
        sheets_report.append({
            "sheet": sheet_name,
            "banner_title": banner_title,
            "header_row": header_row_num,
            "data_rows": len(data_rows),
            "col_count": max_cols,
            "columns": col_summaries,
            "anomalies": sheet_anomalies,
        })

    # Heuristic 4: Extract integer totals mentioned in summary sheets and match against column sums
    reconciled_matches: list[dict[str, Any]] = []
    blob_text = "\n".join(line for _, line in summary_text_blobs)
    mentioned_nums = set()
    for m in re.findall(r"(?<![A-Za-z0-9.])(\d{3,6}(?:\.\d+)?)", blob_text):
        try:
            mentioned_nums.add(round(float(m), 2))
        except ValueError:
            pass
    for item in sheet_numeric_sums:
        s_val = round(float(item["sum"]), 2)
        if s_val in mentioned_nums and s_val >= 100:
            reconciled_matches.append({
                "sheet": item["sheet"],
                "header": item["header"],
                "column_sum": s_val,
                "matched_summary_number": s_val,
            })

    report = {
        "input_file": str(in_path),
        "sha256": sha256,
        "sheet_count": len(wb.sheetnames),
        "anomaly_count": len(all_anomalies),
        "anomalies": all_anomalies,
        "summary_reconciliation_hits": reconciled_matches,
        "sheets": sheets_report,
    }

    json_out = out_dir / "excel_audit.json"
    md_out = out_dir / "excel_audit.md"
    json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# 原始 Excel 数据法医级体检报告",
        "",
        f"- **源文件（只读）**：`{in_path.name}`",
        f"- **SHA-256**：`{sha256}`",
        f"- **工作表数量**：`{len(wb.sheetnames)}`",
        f"- **检出潜在异常数**：`{len(all_anomalies)}`",
        "",
        "## 一、异常与错位预警清单",
        "",
    ]
    if all_anomalies:
        md_lines.append("| 严重度 | 工作表 | 列号 | 列名 | 异常线索 |")
        md_lines.append("| :---: | :--- | ---: | :--- | :--- |")
        for a in all_anomalies:
            md_lines.append(f"| {a['severity']} | {a['sheet']} | {a['col_index']} | {a['column']} | {a['reason']} |")
    else:
        md_lines.append("未触发结构或语义异常预警（仍建议人工抽检核心单位与交叉总量）。")

    md_lines.extend(["", "## 二、各表规模与字段概览", "", "| 工作表 | 表头行 | 数据行数 | 列数 | 含`-1`哨兵列数 |", "| :--- | ---: | ---: | ---: | ---: |"])
    for s in sheets_report:
        m1_cols = sum(1 for c in s.get("columns", []) if c.get("sentinel_minus1_count", 0) > 0)
        md_lines.append(f"| {s['sheet']} | {s.get('header_row')} | {s.get('data_rows', 0)} | {s.get('col_count', 0)} | {m1_cols} |")

    if reconciled_matches:
        md_lines.extend(["", "## 三、与说明表数值自动对账命中项", ""])
        for m in reconciled_matches:
            md_lines.append(f"- `{m['sheet']}` 列 `{m['header']}` 求和 = `{m['column_sum']}`（与说明页数字一致）")

    md_out.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Excel audit finished: {len(wb.sheetnames)} sheets, {len(all_anomalies)} anomaly flags.")
    print(f"Reports written to: {json_out} and {md_out}")
    return 0


def _strip_tex_comments(text: str) -> str:
    out_lines = []
    for line in text.splitlines():
        # Strip unescaped % comments
        cleaned = re.sub(r"(?<!\\)%.*$", "", line)
        out_lines.append(cleaned)
    return "\n".join(out_lines)


def cmd_audit_paper(args: argparse.Namespace) -> int:
    tex_path = Path(args.tex).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not tex_path.exists():
        sys.stderr.write(f"ERROR: TeX file not found: {tex_path}\n")
        return 2

    raw_tex = tex_path.read_text(encoding="utf-8")
    tex = _strip_tex_comments(raw_tex)

    fig_count = len(re.findall(r"\\begin\{figure\*?\}", tex))
    table_count = len(re.findall(r"\\begin\{table\*?\}", tex))

    assets_root = Path(args.assets_dir).resolve() if args.assets_dir else tex_path.parent

    # Check \includegraphics and \input paths
    broken_graphics: list[str] = []
    checked_graphics: list[str] = []
    for g in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex):
        g_clean = g.strip()
        checked_graphics.append(g_clean)
        cand1 = (tex_path.parent / g_clean).resolve()
        cand2 = (assets_root / g_clean).resolve()
        if not cand1.exists() and not cand2.exists():
            # Also try adding .pdf/.png if extension omitted
            found_ext = any((tex_path.parent / f"{g_clean}{ext}").exists() for ext in (".pdf", ".png", ".jpg", ".eps"))
            if not found_ext:
                broken_graphics.append(g_clean)

    broken_inputs: list[str] = []
    unescaped_percent_hits: list[dict[str, Any]] = []
    checked_inputs: list[str] = []
    for inp in re.findall(r"\\input\{([^}]+)\}", tex):
        inp_clean = inp.strip()
        checked_inputs.append(inp_clean)
        cand = (tex_path.parent / inp_clean).resolve()
        if not cand.exists() and not cand.with_suffix(".tex").exists():
            broken_inputs.append(inp_clean)
            continue
        target_f = cand if cand.exists() else cand.with_suffix(".tex")
        if target_f.suffix.lower() == ".tex":
            for ln, line in enumerate(target_f.read_text(encoding="utf-8").splitlines(), 1):
                stripped = line.lstrip()
                if stripped.startswith("%"):
                    continue
                # Inside tabular data rows (or any line containing '&' or '\\'), unescaped % breaks the row!
                if ("&" in line or r"\\" in line) and re.search(r"(?<!\\)%", line):
                    # Check if % appears before a trailing inline comment after \\
                    before_eol = line.split(r"\\")[0] if r"\\" in line else line
                    if re.search(r"(?<!\\)%", before_eol):
                        unescaped_percent_hits.append({
                            "file": str(target_f),
                            "line": ln,
                            "snippet": line.strip()[:120],
                        })

    # Citations check
    cite_cmds = re.findall(r"(\\[a-zA-Z]*cite[a-zA-Z]*)\{([^}]+)\}", tex)
    cite_cmd_counts: dict[str, int] = {}
    cited_keys: list[str] = []
    for cmd, keys_str in cite_cmds:
        cite_cmd_counts[cmd] = cite_cmd_counts.get(cmd, 0) + 1
        for k in keys_str.split(","):
            ks = k.strip()
            if ks:
                cited_keys.append(ks)
    cited_set = set(cited_keys)

    bib_keys: set[str] = set()
    bib_files_checked: list[str] = []
    for bib_ref in re.findall(r"\\(?:bibliography|addbibresource)\{([^}]+)\}", tex):
        for b in bib_ref.split(","):
            b = b.strip()
            b_path = (tex_path.parent / (b if b.endswith(".bib") else f"{b}.bib")).resolve()
            if b_path.exists():
                bib_files_checked.append(str(b_path))
                bib_txt = b_path.read_text(encoding="utf-8")
                bib_keys.update(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib_txt))
    bib_keys.update(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", tex))

    missing_bib_keys = sorted(cited_set - bib_keys) if bib_keys else []
    uncited_bib_keys = sorted(bib_keys - cited_set) if bib_keys else []

    # Strip prose safely to check placeholders and internal experiment codes
    prose = tex
    if r"\begin{document}" in prose:
        prose = prose.split(r"\begin{document}", 1)[1]
    # Remove display math environments, code listings, TikZ diagrams, file paths, labels, refs, cites, inline math, and LaTeX commands
    prose_clean = re.sub(
        r"\\begin\{(?:equation|align|gather|multline|flalign|lstlisting|verbatim|minted|tikzpicture)\*?\}[\s\S]*?\\end\{(?:equation|align|gather|multline|flalign|lstlisting|verbatim|minted|tikzpicture)\*?\}",
        " ",
        prose,
    )
    prose_clean = re.sub(r"\\\[[\s\S]*?\\\]", " ", prose_clean)
    prose_clean = re.sub(r"\\(?:includegraphics|input|label|ref|eqref|bibliography|addbibresource|[a-zA-Z]*cite[a-zA-Z]*)(?:\[[^\]]*\])?\{[^}]*\}", " ", prose_clean)
    prose_clean = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$\n]+\$", " ", prose_clean)
    prose_clean = re.sub(r"\\[a-zA-Z@]+\*?", " ", prose_clean)

    placeholders = sorted(set(re.findall(r"(?:TODO|TBD|待填写|待补充|参赛队号|XXX|学校名称)", prose_clean)))

    ban_patterns = [
        r"\bQ[1-9]-\d+\b",
        r"\bCF\d+\b",
        r"\bGOV-\d+\b",
        r"\b(?:low_cost|mid_risk_compromise|coverage_preferred|task_balanced|all_passed|max_violation)\b",
        r"\b(?:[a-z]{2,}_[a-z0-9_]+|[a-z0-9]+_[a-z]{2,})\b",
    ]
    if args.extra_ban_tokens:
        for tok in args.extra_ban_tokens.split(","):
            tok = tok.strip()
            if tok:
                ban_patterns.append(r"\b" + re.escape(tok) + r"\b")

    jargon_hits: list[dict[str, Any]] = []
    for ln, line in enumerate(prose_clean.splitlines(), 1):
        for pat in ban_patterns:
            for m in re.finditer(pat, line):
                jargon_hits.append({
                    "token": m.group(0),
                    "approx_doc_line": ln,
                    "context": line.strip()[:100],
                })
    # Deduplicate by (token, context)
    seen_jargon: set[tuple[str, str]] = set()
    unique_jargon: list[dict[str, Any]] = []
    for item in jargon_hits:
        key = (item["token"], item["context"])
        if key not in seen_jargon:
            seen_jargon.add(key)
            unique_jargon.append(item)

    quota_issues: list[str] = []
    if fig_count > args.max_figs:
        quota_issues.append(f"Numbered figures ({fig_count}) exceed cap ({args.max_figs})")
    if table_count > args.max_tables:
        quota_issues.append(f"Numbered tables ({table_count}) exceed cap ({args.max_tables})")

    report = {
        "tex_file": str(tex_path),
        "figures_count": fig_count,
        "max_figs": args.max_figs,
        "tables_count": table_count,
        "max_tables": args.max_tables,
        "quota_issues": quota_issues,
        "checked_graphics_count": len(checked_graphics),
        "broken_graphics": broken_graphics,
        "checked_inputs_count": len(checked_inputs),
        "broken_inputs": broken_inputs,
        "unescaped_percent_in_tables": unescaped_percent_hits,
        "citation_commands": cite_cmd_counts,
        "cited_keys_count": len(cited_set),
        "bib_keys_count": len(bib_keys),
        "missing_bib_keys": missing_bib_keys,
        "uncited_bib_keys": uncited_bib_keys,
        "placeholder_hits": placeholders,
        "internal_jargon_hits": unique_jargon[:80],
    }

    json_out = out_dir / "paper_audit.json"
    md_out = out_dir / "paper_audit.md"
    json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# LaTeX 论文静态质量审计报告",
        "",
        f"- **目标文稿**：`{tex_path}`",
        f"- **编号图配额**：`{fig_count} / {args.max_figs}`",
        f"- **编号表配额**：`{table_count} / {args.max_tables}`",
        f"- **引用条目统计**：正文中引用 `{len(cited_set)}` 条，文献库共 `{len(bib_keys)}` 条，引用命令分布 `{cite_cmd_counts}`",
        "",
        "## 检查结果汇总",
        "",
        f"- 配额越界：{len(quota_issues)} 项",
        f"- 断链图片：{len(broken_graphics)} 项",
        f"- 断链表格输入：{len(broken_inputs)} 项",
        f"- 表格未转义 `%`：{len(unescaped_percent_hits)} 处",
        f"- 缺失文献键：{len(missing_bib_keys)} 个；未引用文献键：{len(uncited_bib_keys)} 个",
        f"- 模板占位符残留：{len(placeholders)} 项 ({placeholders})",
        f"- 疑似内部实验代号/蛇形变量泄露：{len(unique_jargon)} 处",
    ]
    if unique_jargon:
        md_lines.extend(["", "## 疑似内部代号/变量名明细（前 25 项）", ""])
        for h in unique_jargon[:25]:
            md_lines.append(f"- `{h['token']}`: `{h['context']}`")

    md_out.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(
        f"Paper audit finished: figs={fig_count}/{args.max_figs}, tables={table_count}/{args.max_tables}, "
        f"broken_assets={len(broken_graphics)+len(broken_inputs)}, unescaped_%={len(unescaped_percent_hits)}, "
        f"jargon_hits={len(unique_jargon)}"
    )
    print(f"Reports written to: {json_out} and {md_out}")
    return 0


def _parse_page_spec(spec: str, total_pages: int) -> list[int]:
    spec = spec.strip().lower()
    if spec == "all":
        return list(range(1, total_pages + 1))
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            start, end = int(a), int(b)
            for p in range(max(1, start), min(total_pages, end) + 1):
                pages.add(p)
        else:
            p = int(part)
            if 1 <= p <= total_pages:
                pages.add(p)
    return sorted(pages)


def cmd_render_pdf(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not pdf_path.exists():
        sys.stderr.write(f"ERROR: PDF file not found: {pdf_path}\n")
        return 2

    dpi = args.dpi
    rendered_files: list[str] = []
    total_pages = 0

    try:
        import fitz  # PyMuPDF
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        selected = _parse_page_spec(args.pages, total_pages)
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        for pno in selected:
            page = doc[pno - 1]
            pix = page.get_pixmap(matrix=mat, alpha=False)
            out_png = out_dir / f"page-{pno:02d}.png"
            pix.save(str(out_png))
            rendered_files.append(str(out_png))
        engine = "pymupdf"
    except ImportError:
        pdftoppm_bin = shutil.which("pdftoppm")
        if not pdftoppm_bin:
            sys.stderr.write("ERROR: Neither pymupdf (fitz) nor pdftoppm is available.\n")
            return 2
        pdfinfo_bin = shutil.which("pdfinfo")
        if pdfinfo_bin:
            info = subprocess.check_output([pdfinfo_bin, str(pdf_path)], text=True)
            m = re.search(r"Pages:\s+(\d+)", info)
            if m:
                total_pages = int(m.group(1))
        if args.pages.strip().lower() == "all":
            prefix = out_dir / "page"
            subprocess.run([pdftoppm_bin, "-png", "-r", str(dpi), str(pdf_path), str(prefix)], check=True)
            rendered_files = sorted(str(p) for p in out_dir.glob("page-*.png"))
            total_pages = total_pages or len(rendered_files)
            selected = list(range(1, total_pages + 1))
        else:
            if total_pages == 0:
                total_pages = 999
            selected = _parse_page_spec(args.pages, total_pages)
            for pno in selected:
                prefix = out_dir / f"tmp_p{pno:02d}"
                subprocess.run(
                    [pdftoppm_bin, "-png", "-r", str(dpi), "-f", str(pno), "-l", str(pno), str(pdf_path), str(prefix)],
                    check=True,
                )
                generated = sorted(out_dir.glob(f"tmp_p{pno:02d}*.png"))
                if generated:
                    target = out_dir / f"page-{pno:02d}.png"
                    generated[0].replace(target)
                    rendered_files.append(str(target))
        engine = "pdftoppm"

    batch_size = 9
    batches = []
    for i in range(0, len(rendered_files), batch_size):
        chunk = rendered_files[i:i + batch_size]
        batches.append({
            "batch": len(batches) + 1,
            "count": len(chunk),
            "first": Path(chunk[0]).name,
            "last": Path(chunk[-1]).name,
            "files": chunk,
        })

    manifest = {
        "source_pdf": str(pdf_path),
        "engine": engine,
        "dpi": dpi,
        "total_pages": total_pages,
        "rendered_count": len(rendered_files),
        "rendered_files": rendered_files,
        "suggested_subagent_batches": batches,
    }
    manifest_path = out_dir / "render_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rendered {len(rendered_files)} pages ({engine}, {dpi} DPI) to: {out_dir}")
    print(f"Manifest written to: {manifest_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Math Modeling Competition 7-Stage Toolkit")
    sub = p.add_subparsers(dest="command", required=True)

    p_ws = sub.add_parser("init-workspace", help="Create standard competition directory layout & ledgers")
    p_ws.add_argument("--root", required=True, help="Target workspace root directory")
    p_ws.add_argument("--questions", type=int, required=True, help="Number of competition sub-questions")
    p_ws.add_argument("--title", default="", help="Competition problem title")
    p_ws.add_argument("--force", action="store_true", help="Overwrite existing starter markdown ledgers")
    p_ws.set_defaults(func=cmd_init_workspace)

    p_tt = sub.add_parser("init-task-table", help="Generate starter task-breakdown workbook (.xlsx or .csv)")
    p_tt.add_argument("--out", required=True, help="Output .xlsx or .csv path")
    p_tt.add_argument("--questions", type=int, required=True, help="Number of competition sub-questions")
    p_tt.add_argument("--max-figs", type=int, default=5, help="Whole-paper figure cap")
    p_tt.add_argument("--max-tables", type=int, default=8, help="Whole-paper table cap")
    p_tt.set_defaults(func=cmd_init_task_table)

    p_ex = sub.add_parser("audit-excel", help="Read-only forensic scan on raw competition Excel data")
    p_ex.add_argument("--input", required=True, help="Raw input .xlsx path")
    p_ex.add_argument("--out-dir", required=True, help="Output directory for excel_audit.{json,md}")
    p_ex.set_defaults(func=cmd_audit_excel)

    p_pa = sub.add_parser("audit-paper", help="Static quality & quota audit on LaTeX manuscript")
    p_pa.add_argument("--tex", required=True, help="Path to main.tex")
    p_pa.add_argument("--out-dir", required=True, help="Output directory for paper_audit.{json,md}")
    p_pa.add_argument("--assets-dir", default="", help="Optional base directory for relative assets")
    p_pa.add_argument("--max-figs", type=int, default=5, help="Maximum numbered figures")
    p_pa.add_argument("--max-tables", type=int, default=8, help="Maximum numbered tables")
    p_pa.add_argument("--extra-ban-tokens", default="", help="Comma-separated internal tokens banned from prose")
    p_pa.set_defaults(func=cmd_audit_paper)

    p_pdf = sub.add_parser("render-pdf", help="Render PDF pages to PNGs for visual subagent audit")
    p_pdf.add_argument("--pdf", required=True, help="Path to compiled PDF")
    p_pdf.add_argument("--out-dir", required=True, help="Output directory for PNG pages & render_manifest.json")
    p_pdf.add_argument("--dpi", type=int, default=150, help="Rendering DPI (default: 150)")
    p_pdf.add_argument("--pages", default="all", help="Pages to render: 'all', '1-5', or '3,7,11'")
    p_pdf.set_defaults(func=cmd_render_pdf)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
