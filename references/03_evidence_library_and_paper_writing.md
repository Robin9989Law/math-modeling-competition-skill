# Stage 6 Reference: Experiment Conclusion Library & Competition Paper Writing

Stage 6 bridges raw numerical outputs (`02 结果/`) and the final LaTeX manuscript (`07 论文/03 论文latex文稿/main.tex`). Never write a competition paper directly from scattered terminal logs or raw CSVs.

---

## 1. Building the Experiment Conclusion Library (`07 论文/02 实验结论库/`)

Create this directory as the **Single Source of Truth (SSOT)** before drafting a single paragraph of the paper.

### Standard File Structure

```text
07 论文/02 实验结论库/
├── README.md                          # Master navigation, whole-paper figure/table manifest, red lines
├── 00_总控口径与跨题核对账本.md        # Immutable data SHA-256, global constants, cross-question reconciliation
├── 01_问题一_<主题>结论.md             # Q1 storyline, selected top evidence, negative findings, file links
├── 02_问题二_<主题>结论.md             # Q2 storyline, selected top evidence, robustness summary
├── 03_问题三_<主题>结论.md             # Q3 storyline, selected top evidence, algorithm comparison
└── 04_问题四_<主题>结论.md             # Q4 storyline, stress/dynamic/policy evidence chain
```

### Mandatory Sections Inside Each `0X_问题X_...结论.md`
1. **核心故事线（1–2 句话）**: The single plain-language insight judges should remember after reading this section.
2. **主推模型与稳健性背书**: Explicitly separate the **1 primary model** from the supporting sensitivity/ablation tests.
3. **精选硬数字表（附来源路径）**: Exact numbers rounded to the paper's locked precision, with disk path pointers (`0X 问题X/02 结果/...`).
4. **反直觉发现 / 负结果与边界条件**: Infeasibilities, ineffective policy levers, or model limitations turned into academic rigor.
5. **对应正文图表槽位**: Exact mapping to `图X` and `表Y` in `03 论文使用的图和表/`.

### Selection Rule: "Back-Office Abundance, Front-Office Precision"
- You may run 30–50 back-office experiments, but the paper should highlight only the **strongest, cleanest evidence chain**.
- Fold secondary sensitivity checks into 1–2 crisp sentences (e.g., "Across 80 alternative weighting and normalization specifications, the worst-case Spearman rank correlation remains 0.8121") rather than adding 6 extra tables.

---

## 2. Competition Paper Writing Standards

### 2.1 Structure, Page Budget & Template Fidelity
- Follow the official competition template strictly (fonts, margins, header/footer, title block, abstract ≤ 1 page, no table of contents if prohibited, anonymization).
- Align main sections 1-to-1 with sub-questions (e.g., Sections 1–3 for Problem Restatement & Data Audit / Overall Modeling Approach / Assumptions & Notation; Sections 4–7 for Q1–Q4, folding model evaluation/limitations cleanly into the final section if page-constrained).
- Respect the page budget (typically **16–20 pages** for Chinese national contests; **≤ 25 pages** for MCM/ICM).
- Enforce the whole-paper figure/table quota (e.g., **≤ 5 numbered figures, ≤ 8 numbered tables**). Auxiliary items such as a data-cleaning summary or notation table can use unnumbered centered `tabularx` blocks when appropriate, without inflating numbered table clutter.

### 2.2 Narrative Architecture: Logic Before Numbers
A common failure of AI-assisted papers is producing a "data dump" (pages of numbers with no modeling story). Every subsection should follow a 4-beat rhythm:
1. **Problem & Intuition (先讲思路)**: Why does this sub-problem matter, what trade-off or bottleneck are we resolving, and why is this model chosen over naive alternatives?
2. **Concise Formulation (再给模型)**: Clear variables, objective, and key constraints using the locked symbol ledger.
3. **Curated Data Evidence (数据支撑)**: Present the figure/table and walk the reader through the key contrast—do not narrate every single cell.
4. **Plain-Language Takeaway for Judges (通俗解释与启示)**: Translate the mathematical result into an intuitive operational/policy conclusion a busy judge can grasp in 5 seconds.

### 2.3 Five Hard Academic Style Rules
1. **Ban Internal Experiment Codes & Developer Jargon**:
   - Never leak code tokens or internal scenario IDs into main prose (e.g., `Q3-17`, `CF1`, `CF7`, `GOV-35`, `low_cost`, `recommended`, `mid_risk_compromise`, `TCO6`, `R014_cap`).
   - Always translate them into natural formal academic phrasing (e.g., "低成本保守方案", "推荐折中方案", "反集中治理约束情景", "六年全生命周期总成本").
2. **Bilingual First-Mention Terminology**:
   - On first appearance in Chinese manuscripts, write the full Chinese term followed by the English full name / acronym in parentheses, e.g., `混合整数线性规划（Mixed-Integer Linear Programming，MILP）`, `赫芬达尔—赫希曼指数（Herfindahl-Hirschman Index，HHI）`. Subsequent uses may use the concise Chinese term or acronym consistently.
3. **Citation Compliance**:
   - Match the required reference count and style (e.g., Chinese GB/T 7714 superscript citations `\upcite{...}` or `natbib`/`gbt7714` superscript `[1]`—never mix bare inline `[1]` with superscript `[1]`, and verify every bibliography entry is cited at least once with zero `[?]`).
4. **Objective, Restrained Academic Tone**:
   - Avoid self-congratulatory adjectives ("完美解决了", "前所未有", "遥遥领先", "颠覆性突破").
   - State assumptions, boundary conditions, negative results, and generalizability limits plainly.
5. **Pure Deliverable Output Directory**:
   - Compile in `07 论文/03 论文latex文稿/` via `latexmk -xelatex -interaction=nonstopmode main.tex`, then copy **only** the final submission PDF into `07 论文/04 PDF 成稿/<论文标题>.pdf` (zero `.aux`, `.log`, `.tex`, or temporary PNGs in the deliverable folder).

---

## 3. Automated Pre-Submission Static Paper Check

Run `mmc_kit.py audit-paper` after every major revision of `main.tex`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py audit-paper \
  --tex "./07 论文/03 论文latex文稿/main.tex" \
  --out-dir "./08 评审/paper_static_audit" \
  --max-figs 5 --max-tables 8
```

Inspect `paper_audit.md` and resolve all flagged items (quota violations, broken asset paths, unescaped `%` in `.tex` tables, leftover placeholders, citation mismatches, or leaked internal code tokens) before launching visual PDF review in Stage 7.
