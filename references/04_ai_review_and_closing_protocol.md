# Stage 7 Reference: Multi-Agent AI Auditing, Visual PDF Review & Closing Protocol

Stage 7 turns a strong draft into a bulletproof final submission by separating **code/math verification** from **visual PDF layout inspection** and enforcing disciplined late-stage triage.

---

## Track A: Parallel Multi-Agent Code & Results Audit

Never ask a single overburdened session to "check everything." Instead, launch **N + 1 read-only subagents in parallel**:
- 1 dedicated `Code & Results Auditor` per question (`Q1` .. `QN`);
- 1 `Cross-Problem & Paper Alignment Auditor` checking `00_总控口径与跨题核对账本.md`, `实验结论库/`, and `main.tex` against all upstream outputs.

### Reusable Subagent Audit Prompt Template

```text
Role: Read-only Problem X Code & Results Auditor (do NOT edit any files).
Scope: Inspect `0X 问题X/01 代码/`, `0X 问题X/02 结果/`, `0X 问题X/03 论文使用的图和表/`, and the corresponding section of `07 论文/02 实验结论库/`.
Audit strictly along 3 axes:
1. Code vs. Intent Consistency: Does the code implement every mathematical constraint, objective, tie-breaker, and algorithm benchmark exactly as claimed in summaries and paper prose?
2. Logic & Numerical Hard Bugs: Check data loading, unit conversions, edge cases, solver tolerances, random-seed bias, and LaTeX table escaping.
3. Objective Interpretation: Flag any unsupported claims, cherry-picked runs, hidden infeasibilities, or overly optimistic/self-congratulatory conclusions.

Output format: Return a concise structured list of findings. For each issue specify:
- Severity: P0 (hard error / false claim / compile failure), P1 (material methodological or cross-question inconsistency), or P2 (minor cleanup / edge-case polish)
- Exact File:Line and verifiable numeric/code evidence
- Minimal targeted fix recommendation
```

### Standardized Audit Artifacts (`08 评审/`)
Consolidate all subagent findings into:
- `08 评审/全量代码与结果评审总报告.md` (Round 1) and `08 评审/二轮全量复审报告.md` (Round 2)
- `08 评审/评审问题清单.csv` with columns:
  `ID, Module, Severity, Category, Location, Evidence, Impact, SuggestedFix, Status`
- `08 评审/二轮复审意见修改回复与定稿说明.md` (explicit closure log showing exact fixes and re-run verification pass counts).

> **Why Round 2 sometimes shows "more total items"**: Fixing Round 1 structural defects often exposes minor P2 style/consistency items that were previously hidden. Always judge progress by **P0/P1 burn-down** (e.g., high-risk defects dropping from 15 → 4 → 0), not raw P2 count.

---

## Track B: Image-Safe Visual PDF Layout Audit

**Critical Performance & Context Rule**: Never read rendered PDF page PNGs inside your long main coding/writing session. Loading many images into a long session bloats context and triggers severe latency spikes. Always delegate page image inspection to lightweight read-only subagents (`research` / `flash`) that return **text-only** reports.

### Step-by-Step Visual Review Loop
1. **Render PDF pages to PNG** in a temporary directory (outside `04 PDF 成稿/`):
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py render-pdf \
     --pdf "./07 论文/03 论文latex文稿/main.pdf" \
     --out-dir "./08 评审/pdf_pages_v1" --dpi 150
   ```
   Read `render_manifest.json` for total page count and suggested 8–10 page batch splits.
2. **Dispatch parallel visual subagents** (e.g., Auditor 1 on P1–P10, Auditor 2 on P11–P20):
   ```text
   Role: Read-only PDF Visual Auditor (Pages X–Y).
   Inspect `page-XX.png` through `page-YY.png` via read_file. Return a TEXT-ONLY page-by-page PASS/FAIL report checking:
   1. Page budget & template compliance (abstract <= 1 page, proper margins, page numbers, zero identifying info).
   2. Table & equation overflow (any text/rule protruding into right margin, cramped columns, wrapped headers breaking readability).
   3. Float placement (figures/tables drifting across section boundaries or past the references/AI-disclosure block).
   4. Chart legibility (overlapping labels, clipped axes/legends, unreadable font sizes, non-target-language residue).
   5. Typography & references (orphan single lines/footnotes, awkward huge whitespace gaps, broken `[?]` citations or `??` cross-refs).
   For every FAIL, report exact page number, defect location, and concrete LaTeX/figure fix.
   ```
3. **Spot-check subsequent iterations**: After fixing defects from full-pass v1, only re-render and spot-audit the modified pages (`--pages 5,11,13`) until all modified pages pass cleanly, then run one final full-pass check before archiving the final PDF.

---

## Track C: Late-Stage Triage & Closing Discipline

Near the submission deadline, unmanaged perfectionism is the #1 cause of last-minute regressions. Follow this closing protocol:

1. **Triage Gate**:
   - **P0 (Must Fix)**: Mathematical/coding bugs, wrong numbers, cross-question contradictions, XeLaTeX compile errors, template/anonymization violations, major table overflow.
   - **P1 (Should Fix)**: Code–claim wording discrepancies, readability/jargon leaks, citation formatting errors, chart label overlaps.
   - **P2 (Freeze Late)**: Minor edge-case refactors, cosmetic code reorganization, speculative extra sensitivity runs.
2. **Freeze P2 & Execute a Short Targeted Fix List**:
   - Write down an explicit, numbered list of **≤ 6–8 surgical fixes** covering remaining P0/P1 items only.
   - Apply fixes -> re-run affected question pipeline + `verify_q*.py` -> sync `实验结论库/` -> re-compile `main.tex` -> run `audit-paper` -> spot-check affected PDF pages -> copy pure PDF to `04 PDF 成稿/`.
3. **Post-Contest Archival (Optional)**:
   - Export key conversations and audit reports into a sibling archive folder (outside the submission package) so future competitions can reuse proven scripts, prompts, and lessons learned.
