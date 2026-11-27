# Battle-Tested Lessons from Real Competition Execution

Every rule in this skill is distilled from actual failures caught and resolved during the 5th "数学周报" National Mathematical Modeling Competition (*具身智能机器人示范应用产品的评价与优化*, spanning 4 main AI sessions and 28 subagent audits). Each item separates the **universal competition rule** from the **verified project example**.

---

## Lesson 1: Never Model Before Forensic Data Auditing
- **Universal rule**: Always verify column header alignment, units, and cross-sheet totals before building models; treat absurd early optimization results as a data-audit alarm, not a cue to patch constraints.
- **Verified example**: In the official revised workbook (`02-附件2站点需求`), 8 column headers were shifted left relative to the data values. Running Q3 directly produced an extreme result—only 6 of 36 sites appeared deployable. Questioning that anomaly ("只能满足 6 个站点?") led to cross-checking column sums against `00-说明` (`2498 == 2498`), revealing the exact 8-column shift. Repairing only the headers in a separate `cleaned/` file (zero cell-value edits) recovered the true structure: 34/36 deployable sites, 186 feasible arcs, and `2417/2467 (97.97%)` reachable coverage, with only 2 genuine structural-gap sites (`S008`, `S030`).

## Lesson 2: Solver Numerical Tolerances Silently Break Naive Tie-Breakers
- **Universal rule**: Do not rely on tiny secondary objective weights (e.g., `1e-9`) inside MIP solvers; use two-stage lexicographic optimization with a scale-safe feasibility tolerance.
- **Verified example**: A small cost tie-breaking term added to a coverage-maximization MILP was swallowed by HiGHS `mip_abs_gap`. Switching to two-stage lexicographic MILP solved this—except an overly tight absolute tolerance (`1e-7`) caused Stage 2 infeasibility on a large-magnitude labor objective. Using `lex_tol = max(1e-6, 1e-8 * abs(stage1_obj))` eliminated both failure modes cleanly.

## Lesson 3: Audit Code–Claim Consistency Mercilessly
- **Universal rule**: Every metric, algorithm label, and constraint claimed in a table or paragraph must match what the script actually computed.
- **Verified example**: Code audits exposed cases where (a) pure GA vs. hybrid GA+LS performance needed strict column separation, (b) binary 0/1 indicator columns distorted VIKOR's minimax regret `R_i`, and (c) budget-utilization denominators needed safe guarding (`max(annual_budget, 1e-9)`). Independent disk-reading verification scripts (`verify_q*.py`) plus dedicated parallel subagent auditors caught every single discrepancy before submission.

## Lesson 4: Decouple Computation from Paper Assets & Guard LaTeX Escaping
- **Universal rule**: Keep solvers writing raw CSV/JSON to `02 结果/` and run standalone `q*_paper_assets.py` scripts to produce quota-compliant Chinese/English figures and `.tex` tables.
- **Verified example**: Enforcing a strict whole-paper budget (`5` composite figures, `8` compact tables) required decoupling plotting/tabling from heavy Q1–Q4 solvers. During verification, an automated regex scan caught an unescaped `%` inside a generated `.tex` table header (`条件适配20%分位数`), which would have silently truncated the row in `XeLaTeX`. Adding `.replace("%", r"\%")` and suppressing noisy `fontTools` INFO logs made re-renders instant and clean.

## Lesson 5: Write for Busy Judges, Not for Developers
- **Universal rule**: Build a Single Source of Truth (`实验结论库/`) first, then write with a "logic → data → plain-language takeaway" flow—purging all internal code IDs and overly optimistic rhetoric.
- **Verified example**: Early LaTeX drafts dumped dense tables and leaked internal identifiers (`CF1`, `Q3-17`, `low_cost`, `GOV-35`), drawing immediate feedback ("读起来很拗口、没有讲思路"). Rewriting around a clear narrative spine, adding first-mention Chinese+English terminology, enforcing superscript `[1]` citations across all 20 references, and presenting negative findings honestly (e.g., showing why blanket purchase subsidies under loose budgets only caused internal fiscal transfers and why a budget-slack trigger fired 100% trivially) dramatically elevated paper quality.

## Lesson 6: Image-Safe Visual Subagents + Late-Stage P2 Freeze
- **Universal rule**: Inspect compiled PDF pages via dedicated read-only visual subagents (never loading PNGs into the main long session), and freeze P2 refactors once P0/P1 defects are cleared near deadline.
- **Verified example**: Two rounds of 5-subagent code audits drove high-risk defects down from 15 → 4 → 0, while 14 incremental versions of `research/flash` visual PDF audits caught table margin overflows, `表8` floating past the AI disclosure, footnote orphan characters, and `图1` label overlaps—all without bloating the main conversation. Near submission, freezing P2 edge-case refactors and executing a locked 6-item surgical fix list prevented fresh regressions and delivered a clean final PDF.
