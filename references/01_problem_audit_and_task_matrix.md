# Stage 1–4 Reference: Problem Audit, Cross-Question Map, Differentiators & Task Matrix

This guide covers the front-end planning phases (**Steps 1–4**) before writing full solver code. Completing these four stages cleanly prevents 80% of mid-contest rework.

---

## Stage 1: Problem Reading & Raw Data Forensics

### 1.1 Explicit vs. Implicit Requirements Matrix

Extract every requirement from the problem prompt and competition guidelines into two buckets:

| Category | What to Capture | Verification Check |
| :--- | :--- | :--- |
| **Explicit deliverables** | Named metrics, rankings, models, figures, tables, algorithms, sensitivity factors, and policy counts per sub-question. | Map each explicit deliverable to a dedicated section or figure/table slot in `任务拆解.xlsx`. |
| **Implicit & format rules** | Total page cap (e.g., 16–20 pages), abstract ≤ 1 page, no TOC, font/margin template, citation count & style (e.g., superscript `[1]`), anonymization (zero team ID/school/name), AI disclosure. | Record in Sheet 1 (`01_总规则与图表配额`) and check via `mmc_kit.py audit-paper` + visual subagent review. |
| **Boundary & feasibility clues** | Hard vs. soft constraints, unit conversions (e.g., yuan vs. 10k yuan, hours/day vs. annual), special-case entities (e.g., 24h sites, `-1` infeasible sentinels). | Lock into `00_总控口径与跨题核对账本.md` before coding. |

### 1.2 Mandatory Raw Data Forensics Protocol

**Never trust official Excel/CSV attachments blindly.** Before writing any model, run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py audit-excel \
  --input "./01 数据/<原始文件>.xlsx" \
  --out-dir "./01 数据/cleaned"
```

Inspect every flagged sheet against these 5 forensic checks:

1. **Read-Only Immutability**: Record the raw file's SHA-256 hash. Never save edits over the original file.
2. **Header-to-Content Alignment**: Verify every column's values match its header name and unit (watch for banner rows above the true header row and shifted columns—e.g., a column labeled "load (kg)" actually holding cost, or a "threshold" column holding ratios while scores are `0-100`).
3. **Cross-Sheet Totals Reconciliation**: Sum every numeric column and compare against summary/description sheets (e.g., `00-说明`). Even a 1-column shift breaks cross-sheet totals immediately.
4. **Sentinel & Missing-Value Semantics**: Distinguish true zeros (`0`), blanks (`NaN`), and domain sentinels (e.g., `-1` meaning infeasible). Document exact counts.
5. **Zero-Tampering Cleaning Output**: If structural repairs (like realigning shifted headers) are needed, write a reproducible `clean_data.py` that reads raw data read-only and outputs:
   - `01 数据/cleaned/<清洗版>.xlsx` (**sole** input for all downstream scripts)
   - `01 数据/cleaned/data_cleaning_audit.json` & `data_cleaning_audit.md` (proving zero unauthorized cell modifications).

> **Sanity trigger during modeling**: Whenever an early model yields an absurd or extreme result (e.g., 80%+ entities suddenly infeasible, totals off by an order of magnitude), stop immediately and re-audit the raw data before blaming the math or patching constraints.

---

## Stage 2: Cross-Question Dependency Map & Symbol Ledger

Draw the dependency flow across sub-problems upfront:

```markdown
[Raw Data] --(clean_data.py)--> [Cleaned Data (Single Entry)]
   ├──> Q1: Exploratory Statistics, Clustering, Gap/Bottleneck Diagnosis
   │        └── exports: cleaned feasibility graph, bottleneck list, tier labels
   ├──> Q2: Multi-Criteria Evaluation & Shortlist Selection
   │        └── exports: composite weights, consensus ranking, robustness tiers
   ├──> Q3: Multi-Objective Optimization & Algorithm Benchmarking
   │        └── exports: Pareto frontier, recommended baseline plan, benchmark stats
   └──> Q4: Sensitivity, Stress Testing, Dynamic Rolling & Policy Counterfactuals
            └── consumes: Q1 feasibility graph + Q2 scores + Q3 baseline plans
```

### Cross-Question I/O Contract Table (Template)

| Interface ID | Producer | Artifact Path | Consumers | Locked Invariants / Units |
| :--- | :--- | :--- | :--- | :--- |
| `IF-00` | `clean_data.py` | `01 数据/cleaned/...xlsx` | Q1, Q2, Q3, Q4 | Exact row counts, SHA-256, zero missing keys |
| `IF-01` | Q1 | `03 问题一/02 结果/...csv` | Q2, Q3, Q4 | Feasible arc count, structural gap sites, total demand |
| `IF-02` | Q2 | `04 问题二/02 结果/...csv` | Q3, Q4 | Composite score scale (`[0,100]` or `[0,1]`), shortlist IDs |
| `IF-03` | Q3 | `05 问题三/02 结果/...json` | Q4 | Baseline decision vector, exact cost & coverage definitions |

### Global Constants & Notation Rules
- Reserve one unambiguous mathematical symbol per concept across the whole paper.
- Lock display precision (e.g., costs to 2 or 3 decimals, percentages to 2 decimals) inside `00_总控口径与跨题核对账本.md`.

---

## Stage 3: Award-Winning Differentiator Playbook

Design **one clear primary model per question** backed by targeted robustness and mechanism experiments:

| Problem Archetype | Primary Model Anchor | High-ROI Differentiators (Back-Office Evidence) |
| :--- | :--- | :--- |
| **Statistical / Diagnostic (Q1)** | Interpretable clustering / dimensionality reduction + constraint feasibility audit | Multi-preprocessing / multi-weight rank stability (Spearman/ARI); counterfactual constraint-relaxation unlocking (pinpointing exact bottlenecks). |
| **Evaluation / Ranking (Q2)** | Transparent subjective+objective combined weighting + multi-method consensus (TOPSIS / VIKOR / GRA / Linear) | Large-sample random weight perturbation (e.g., 2000 Dirichlet draws -> inclusion probability & 90% rank interval); cross-specification sensitivity grid; robust tier classification. |
| **Optimization / Scheduling (Q3)** | Exact formulation (MILP/MINLP/CP) with clean multi-objective Pareto frontier | Exact solver vs. metaheuristic benchmark (strictly separating pure vs. hybrid local search, multi-seed hit rate, IGD/HV); anti-concentration / disruption stress test. |
| **Sensitivity / Dynamic / Policy (Q4)** | Dual-track stress test (**fixed-plan post-hoc failure vs. re-optimized adaptation**) + multi-period rolling model | Quantifying "value of waiting" under cost decline vs. lost utility; policy counterfactual decomposition (net real gain vs. internal fiscal transfer); **honest reporting of ineffective policies or triggers**. |

**Golden rule**: Positively and transparently presenting **negative results** (infeasible hard targets, ineffective subsidies, non-robust heuristics, concentration risks with quantitative mitigation) demonstrates strong scientific rigor.

---

## Stage 4: Structured Task-Breakdown Table (`任务拆解.xlsx`)

Generate a starter workbook via:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py init-task-table \
  --out "./02 题目和任务拆解/任务拆解.xlsx" --questions 4 --max-figs 5 --max-tables 8
```

### Recommended 3-Sheet Schema

1. **Sheet 1: `01_总规则与图表配额`**
   - Page limit, citation quota & format, anonymization rules, figure/table language, and an explicit **Whole-Paper Figure & Table Slot Allocation Table** (default cap: **≤ 5 figures, ≤ 8 tables**; use multi-panel composite figures to preserve information density within quota).
2. **Sheet 2: `02_分题任务与实验矩阵`**
   - Columns: `模块编号`, `所属问题`, `模块分类 (明面必备 / 拓展实验 / 独立校验)`, `任务名称与建模方法`, `输入依赖`, `输出文件 (02 结果)`, `正文图表归属`, `完成状态`, `核验标准`.
   - Explicitly separates **paper-facing mandatory items** from the **deep back-office evidence pool** ("实验多多益善，写论文挑最强的").
3. **Sheet 3: `03_评审与收口台账`**
   - Tracks code-audit rounds, visual PDF audit rounds, P0/P1/P2 counts, and final sign-off checks.
