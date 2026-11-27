# Stage 5 Reference: Experiment Engineering, Decoupling & Independent Verification

Stage 5 builds the comprehensive experimental evidence pool ("后台多多益善"). Strong engineering discipline ensures experiments run fast, remain 100% reproducible, and never corrupt the paper with stale files or mismatched claims.

---

## 1. Standard Per-Question Directory Layout

Every sub-problem folder (`03 问题一/`, `04 问题二/`, ...) follows an identical 3-folder split:

```text
0X 问题X/
├── 01 代码/
│   ├── solve_qX.py            # Core model / solver (reads ONLY 01 数据/cleaned/ & upstream 02 结果/)
│   ├── experiments_qX.py      # Sensitivity, ablation, benchmarks, stress tests -> writes 02 结果/
│   ├── qX_paper_assets.py     # Standalone figure & LaTeX table generator (reads ONLY 02 结果/)
│   ├── verify_qX.py           # Independent disk-reading verifier (imports NO solver internals)
│   └── run_qX_all.py          # One-command reproducible pipeline (--quick and full modes)
├── 02 结果/                   # Full raw experiment pool: CSV, JSON, Markdown summaries, run.log
└── 03 论文使用的图和表/        # Strictly ONLY selected paper figures (.pdf/.png/.svg) & tables (.tex/.csv)
```

### Path & Hygiene Rules
- **Relative paths only**: Anchor all paths via `Path(__file__).resolve().parents[2]` (never hardcode `/Users/...`, `/Volumes/...`, or `C:\...`).
- **Zero bytecode clutter**: Always run Python with `PYTHONDONTWRITEBYTECODE=1`.
- **Clean refactoring**: After optimizing or replacing an old script/experiment, immediately remove obsolete scratch scripts, stale CSVs, `.DS_Store`, and dead helper folders so auditors and downstream scripts never read outdated numbers.

---

## 2. Compute vs. Paper-Asset Decoupling

Separating heavy computation from publication formatting pays huge dividends during paper polishing:

- **Compute scripts (`solve_*.py`, `experiments_*.py`)**:
  - Save complete, machine-readable outputs (`.csv`, `.json`) to `02 结果/`.
  - Never generate LaTeX snippets or tweak figure margins inside optimization loops.
- **Paper-asset scripts (`q*_paper_assets.py`)**:
  - Read **exclusively** from `02 结果/` (and `01 数据/cleaned/` only for static labels).
  - Re-rendering a figure's font size, label placement, or table column width takes ~2 seconds without re-running a 5-minute solver.
  - **Multi-panel composite figures**: Pack 2–4 related views into a single well-proportioned figure (`(a)`, `(b)`, `(c)`) to maximize information density while staying under the whole-paper figure cap (e.g., ≤ 5 figures).
  - **Typography & exports**: Export vector `.pdf` (for crisp XeLaTeX embedding) plus `.png` (300 DPI for quick inspection) and `.svg` if needed; use consistent Chinese/English labels matching the manuscript language; suppress noisy library INFO logs (e.g., `logging.getLogger("fontTools").setLevel(logging.WARNING)`).
  - **LaTeX table safety**: Generate clean `booktabs` tables (`.tex` + companion `.csv`) and apply a shared escape helper (escaping `%`, `_`, `&`, `#`, `$` in text cells while preserving intentional math spans) so `XeLaTeX` never breaks or silently comments out half a table row.

---

## 3. Modeling, Solver & Benchmark Engineering Guardrails

1. **Code–Claim Consistency (Strict Honesty)**:
   - Never label a hybrid algorithm (e.g., Genetic Algorithm + Local Search) as a "pure" algorithm when reporting optimality hit rates or runtime. Log pure and hybrid variants in separate columns.
   - Ensure every constraint stated in the paper's mathematical formulation actually exists in code—and vice versa (flag any operational approximations such as software speed capping transparently).
2. **Numerical Precision & Lexicographic Tie-Breaking**:
   - Avoid adding microscopic secondary-objective penalties (e.g., `1e-8 * cost`) into a single MILP objective where the solver's `mip_abs_gap` / `mip_rel_gap` can silently swallow the tie-breaker.
   - Prefer **two-stage lexicographic optimization**: solve Stage 1 to optimality `z1*`, then fix `obj1 >= z1* - tol` (for maximization) or `obj1 <= z1* + tol` (for minimization) in Stage 2 using a scale-safe tolerance such as `tol = max(1e-6, 1e-8 * abs(z1*))` to prevent numerical infeasibility.
3. **Exact Speedup Before Approximation**:
   - Before replacing an exact solver with an approximation due to slow runtime, check for exact structural reductions: pre-pruning infeasible decision variables/arcs, decomposing independent blocks/scenarios, warm-starting, and caching invariant matrices.
   - Always implement a `--quick` smoke-test flag (finishing in <15 seconds) to verify end-to-end interfaces before launching multi-minute full sweeps.
4. **Statistical & Stochastic Rigor**:
   - Fix explicit random seeds (`seed=42`, or a deterministic seed list `[1..12]`) and report mean, median, std/IQR, or hit-rate across multiple seeds—never cherry-pick a single lucky stochastic run.
   - In multi-criteria evaluation (e.g., entropy weight, VIKOR), check edge cases such as sparse binary indicators causing extreme entropy spikes or binary 0/1 columns distorting VIKOR's minimax regret `R_i`.

---

## 4. Independent Verification Script Pattern (`verify_q*.py`)

Every question must have a standalone `verify_q*.py` script with **zero imports from the solver module**:

### What `verify_q*.py` Must Check
1. **Disk Existence & Freshness**: Verify all expected CSV/JSON results in `02 结果/` and all assigned figures/tables in `03 论文使用的图和表/` exist and are non-empty.
2. **Independent Re-Computation**: Re-read `01 数据/cleaned/` and the saved solution CSV/JSON from disk, then independently recompute:
   - Constraint feasibility (every hard constraint satisfied within numerical tolerance);
   - Objective values (recalculated cost, coverage, score, or regret matches reported summary within `1e-4`);
   - Conservation identities (e.g., sum of scenario demands equals total demand; sum of weights equals `1.0`; budget carryover satisfies FIFO balance).
3. **Cross-Question Alignment**: Assert shared anchors (feasible site/arc count, baseline cost/coverage, shortlist IDs) match upstream outputs.
4. **LaTeX Asset Hygiene**: Regex-scan every generated `.tex` table in `03 论文使用的图和表/` for unescaped `%` (outside `%` comment lines), malformed column counts, or `NaN`/`inf` strings.
5. **Structured Verdict**: Write `verification_report.json` (`passed`, `total`, `all_passed: true/false`, item-level details) to `02 结果/` and exit with non-zero status code if any check fails.
