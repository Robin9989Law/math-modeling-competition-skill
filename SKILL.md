---
name: math-modeling-competition
description: >-
  End-to-end human+AI workflow for mathematical modeling competitions (国赛 CUMCM,
  美赛 MCM/ICM, 数学周报, 华数杯, etc.). Activate when tackling a competition problem
  across problem reading, raw data forensics, cross-question dependency mapping,
  award-winning differentiator planning, task-breakdown matrices, multi-angle
  experimentation with decoupled paper assets and independent verification,
  building a single-source-of-truth experiment conclusion library, writing and
  compiling a competition LaTeX paper under strict figure/table/page quotas, or
  running multi-agent code and visual PDF audits. Do not use for isolated
  textbook exercises, pure software engineering, or non-modeling prose writing.
---

# Math Modeling Competition Workflow (`math-modeling-competition`)

## Overview

This skill codifies a 7-stage human+AI workflow for mathematical modeling competitions: **"exhaustive verified experiments in the back office, razor-sharp selected narrative in the front office, and independent multi-agent auditing before submission."**

It governs the entire lifecycle from prompt parsing and raw data auditing to delivering a verified PDF paper without data drift, solver bugs, layout overflows, or eleventh-hour regressions.

## Dependencies

- **Required**: Python 3.10+ (stdlib supports workspace scaffolding, CSV task tables, and LaTeX static auditing).
- **Optional (recommended)**:
  - `openpyxl` — required for `.xlsx` task-breakdown creation and Excel forensic audits (`python3` or `uv run`).
  - `pdftoppm` (Poppler) or `pymupdf` (`fitz`) — required to render PDF pages into PNGs for visual subagent inspection.
  - `XeLaTeX` / `latexmk` — for compiling Chinese or bilingual LaTeX papers.

## Quick Start

Run `[scripts/mmc_kit.py](./scripts/mmc_kit.py)` with `PYTHONDONTWRITEBYTECODE=1` (all subcommands write full details to disk files and print concise status summaries to stdout):

```bash
# 1. Initialize standard competition folders & control ledgers
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py init-workspace \
  --root "./任务" --questions 4 --title "赛题名称"

# 2. Run read-only forensic audit on official Excel BEFORE writing any model
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py audit-excel \
  --input "./任务/01 数据/原始数据.xlsx" --out-dir "./任务/01 数据/cleaned"

# 3. Generate structured 3-sheet task-breakdown workbook
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py init-task-table \
  --out "./任务/02 题目和任务拆解/任务拆解.xlsx" --questions 4 --max-figs 5 --max-tables 8
```

## Workflow (7-Stage Spine)

Execute the 7 stages sequentially. Do not skip exit gates—especially the raw data forensic audit in Stage 1 and the independent verifier in Stage 5.

### Stage 1: 读题，识别要做的事（含原始数据法医级体检）
- Separate **explicit mandatory deliverables** (named figures, tables, metrics, required algorithms, policy counts) from **implicit competition rules** (page limit, abstract length, citation count/style, template fidelity, anonymization, AI disclosure).
- Treat official data files as **read-only** (record SHA-256) and run `audit-excel` before modeling. Verify header-to-column alignment, unit semantics, sentinel codes (`-1`, `0`, `NaN`), and cross-sheet totals.
- If structural defects exist (e.g., shifted headers), build a reproducible `clean_data.py` outputting a separate `cleaned/` dataset plus an audit report proving zero unauthorized cell edits.
- **Exit gate**: Documented constraint checklist + verified single clean data entry point.
- Guide & templates: [01_problem_audit_and_task_matrix.md](./references/01_problem_audit_and_task_matrix.md)

### Stage 2: 理解题目之间的关系（跨题数据流与总控符号账本）
- Map upstream-to-downstream data flow (which cleaned feasibility graphs, weights, shortlists, or baseline decisions feed later questions).
- Lock a paper-wide **Global Constants & Symbols Ledger** so units, precision, feasible counts, budgets, and notation never drift across sub-problems.
- **Exit gate**: Cross-question I/O contract table + locked symbol/constant definitions.
- Guide & templates: [01_problem_audit_and_task_matrix.md](./references/01_problem_audit_and_task_matrix.md)

### Stage 3: 考虑要出尖需要做的工作（高奖区分度设计）
- Apply **"one primary model per question, multi-angle robustness as evidence, honest disclosure of negative findings."**
- Design targeted differentiators: multi-model consensus + Monte Carlo/Dirichlet perturbation, exact solver vs. metaheuristic benchmarking, counterfactual bottleneck unlocking, fixed-plan vs. re-optimized stress testing, and quantitative infeasibility/governance boundaries.
- **Exit gate**: Each sub-problem has 1 clear primary model + 2–4 high-ROI robustness/differentiator modules.
- Playbook: [01_problem_audit_and_task_matrix.md](./references/01_problem_audit_and_task_matrix.md)

### Stage 4: 写任务分解表格（明面必备 vs 拓展实验 vs 图表配额）
- Populate `任务拆解.xlsx` (via `init-task-table`) distinguishing **论文明面必备** from **后台拓展实验原材料库** and **独立校验项**.
- Pre-allocate the whole-paper **figure/table quota** upfront (typical Chinese contest standard: **≤ 5 multi-panel composite figures, ≤ 8 compact tables**, unified in the manuscript's language).
- **Exit gate**: Approved task matrix with explicit inputs, outputs, checks, and figure/table slots.
- Schema: [01_problem_audit_and_task_matrix.md](./references/01_problem_audit_and_task_matrix.md)

### Stage 5: 落实实验，实验多多益善，从各个方面分析
- Organize each problem into `01 代码/`, `02 结果/` (complete CSV/JSON/MD evidence), and `03 论文使用的图和表/` (publication figures + `.tex`/`.csv` tables only).
- **Decouple computation from paper assets**: solvers write raw data to `02 结果/`; standalone `q*_paper_assets.py` scripts read `02 结果/` to render clean multi-panel figures and properly escaped `booktabs` `.tex` tables.
- Write an **independent verification script (`verify_q*.py`)** per question that re-reads disk files and re-checks constraints, totals, and `.tex` escaping without importing solver internals. Verify `--quick` smoke mode before full runs.
- Keep workspaces clean: relative paths only, `PYTHONDONTWRITEBYTECODE=1`, remove obsolete drafts/caches immediately after refactoring.
- **Exit gate**: Full experiments run on cleaned data, all independent verifiers pass, all paper slots generated.
- Engineering guide: [02_experiment_engineering.md](./references/02_experiment_engineering.md)

### Stage 6: 构建实验库，从里边挑最强的结论写论文
- Build a **Single Source of Truth** (`07 论文/02 实验结论库/`) before drafting `main.tex`:
  - `00_总控口径与跨题核对账本.md` (locked constants & cross-question reconciliation)
  - `01_问题一_...md` ... `0N_问题N_...md` (curated storylines, strongest numbers, negative findings, disk paths)
  - `README.md` (selected figure/table manifest & red lines)
- Write the LaTeX paper from the library:
  - **Logic before numbers**: explain modeling motivation first -> support with curated data -> give plain-language takeaways for judges.
  - **Zero internal jargon**: ban code tokens (`Q3-17`, `CF1`, `low_cost`, `GOV-35`) from main prose; define terms in Chinese with English in parentheses on first mention.
  - **Template, citations & pure deliverable**: enforce page/citation rules (e.g., superscript `[1]`), objective restrained tone, and isolate the final PDF in `04 PDF 成稿/`.
- Run `audit-paper` after every major revision.
- **Exit gate**: Compiled PDF passing template, narrative, citation, and `audit-paper` checks.
- Writing guide & checklist: [03_evidence_library_and_paper_writing.md](./references/03_evidence_library_and_paper_writing.md)

### Stage 7: 利用 AI 评审实验和论文，反复修改
- Run two parallel/iterative audit tracks:
  1. **Parallel Code & Results Audit**: launch 1 read-only auditor per question + 1 Cross-Problem & Paper Alignment Auditor checking code–claim consistency, hard logic bugs, and overly optimistic interpretations. Track `P0/P1/P2` defects in `08 评审/`.
  2. **Image-Safe Visual PDF Audit**: run `mmc_kit.py render-pdf`, then dispatch lightweight read-only subagents (`research` / `flash`) on 8–10 page slices returning **text-only** PASS/FAIL reports (overflows, float drift, label overlap, orphans, `[?]`). **Never load page PNGs into the long main coding session.**
- **Late-stage closing discipline**: after Round 1 clears P0/P1 and Round 2 checks regressions, **freeze P2 edge-case refactors** near the deadline—execute only a locked, numbered list of high-impact surgical fixes, re-verify, and archive the clean PDF.
- Audit prompts & closing guide: [04_ai_review_and_closing_protocol.md](./references/04_ai_review_and_closing_protocol.md)

## Utility Scripts

All automation is bundled in `[scripts/mmc_kit.py](./scripts/mmc_kit.py)` (never mutates inputs; writes structured reports to disk):

| Subcommand | Purpose | Key Flags | Disk Output |
| :--- | :--- | :--- | :--- |
| `init-workspace` | Create standard folder tree & starter ledgers | `--root <dir> --questions <N> [--title <str>] [--force]` | Folder tree, `AGENTS.md`, `实验结论库/{README,00_总控口径与跨题核对账本}.md` |
| `init-task-table` | Generate 3-sheet `.xlsx` (or `.csv`) task matrix | `--out <file.xlsx\|.csv> --questions <N> [--max-figs 5] [--max-tables 8]` | Formatted task workbook / CSV |
| `audit-excel` | Forensic scan for shifted headers, dtypes, sentinels & sums | `--input <raw.xlsx> --out-dir <dir>` | `excel_audit.json`, `excel_audit.md` |
| `audit-paper` | Static audit of quotas, `.tex` escapes, citations & jargon | `--tex <main.tex> --out-dir <dir> [--assets-dir <dir>] [--max-figs 5] [--max-tables 8] [--extra-ban-tokens <csv>]` | `paper_audit.json`, `paper_audit.md` |
| `render-pdf` | Render PDF pages to PNG + subagent batching manifest | `--pdf <main.pdf> --out-dir <dir> [--dpi 150] [--pages all\|1-5\|3,7]` | `page-01.png`..., `render_manifest.json` |

## Non-Negotiable Red Lines

1. **Raw data is immutable**: Never edit official attachments in place; audit first and write cleaned outputs separately with SHA-256 provenance.
2. **Single Source of Truth**: Every number in `main.tex` must trace to `实验结论库/` and disk files in `02 结果/`; never patch `.tex` numbers manually without updating upstream code.
3. **Compute vs. asset decoupling**: Never entangle heavy solver loops with matplotlib styling or LaTeX escaping.
4. **Independent disk verification**: Each `verify_q*.py` must re-read saved files from disk and recompute checks without importing solver internals.
5. **Keep images out of the main session**: Delegate PDF page PNG inspection exclusively to read-only visual subagents returning text-only verdicts.
6. **Freeze P2 near deadline**: Stop speculative refactoring once P0/P1 defects are cleared so final edits cannot introduce fresh regressions.

## Common Mistakes

See [05_battle_tested_lessons.md](./references/05_battle_tested_lessons.md) for grounded case studies:

1. **Modeling on corrupted headers**: Skipping raw data forensics can turn a solvable problem into catastrophic false infeasibility.
2. **Microscopic epsilon tie-breakers swallowed by MIP gaps**: Prefer two-stage lexicographic optimization with a scale-safe tolerance.
3. **Code–claim mismatch**: Never report a hybrid heuristic's hit rate under a pure-algorithm label.
4. **Data dumps & leaked code tokens in prose**: Explain logic before data and strip internal IDs like `CF2`, `Q3-17`, or `low_cost`.
5. **Unchecked P2 churn at submission**: Late cosmetic refactors across coupled scripts breed P0 regressions.
