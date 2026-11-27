# Math Modeling Competition Skill (`math-modeling-competition`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

一套面向数学建模竞赛（国赛 CUMCM、美赛 MCM/ICM、数学周报、华数杯等）的 **7 阶段人机协同全流程 Agent Skill 与命令行工具包**。提炼自真实竞赛全流程实战与多轮多代理评审经验，强调**“原始数据法医级体检 → 跨题口径锁定 → 后台充分实验、前台精选主线 → 独立读盘复算 → 多代理代码评审与无图污染 PDF 视觉巡检”**。

## 核心 7 阶段主线

1. **读题与硬约束识别**：分离明面必备交付物与隐性竞赛规范（页数、引用格式、模板、匿名），在建模前对原始数据执行只读法医级体检（防表头错位、跨表汇总对账、哨兵值语义核查）。
2. **跨题依赖与总控账本**：建立上下游数据流与全局常量/符号账本，锁定单位与精度口径。
3. **出尖加分点策划**：坚持“一题一主模型 + 多维稳健性背书 + 正面披露负结果与边界条件”。
4. **结构化任务分解表**：构建三工作表 `任务拆解.xlsx`，预先锁定全篇图表配额（默认 `≤ 5` 张多子图组合图、`≤ 8` 张 `booktabs` 精简表）。
5. **多角度实验与工程解耦**：重计算（`02 结果/`）与论文制图制表（`03 论文使用的图和表/`）彻底剥离，每题配备不导入求解器内部实现的独立读盘校验脚本 `verify_q*.py`。
6. **实验结论库与论文撰写**：先构建单一事实源 `实验结论库/`，再按“思路与动机 → 核心模型 → 精选数据 → 评委通俗启示”行文，禁绝内部代号与自嗨表述，纯 PDF 独立归档。
7. **AI 多代理分级评审与收口**：分题并行只读代码评审 + `P0/P1/P2` 台账跟踪；PDF 分页转 PNG 后交由轻量视觉子代理分段巡检并回传纯文本报告；临近截稿冻结 P2 边角重构，仅做精准定点修复。

## 目录结构

```text
math-modeling-competition/
├── SKILL.md                                           # Skill 主入口（7 阶段规范与红线）
├── references/
│   ├── 01_problem_audit_and_task_matrix.md            # 阶段 1–4：读题体检、跨题账本、出尖点、任务拆解表
│   ├── 02_experiment_engineering.md                   # 阶段 5：目录解耦、求解器数值坑、独立复算校验
│   ├── 03_evidence_library_and_paper_writing.md       # 阶段 6：实验结论库、行文规范、引用与静态审计
│   ├── 04_ai_review_and_closing_protocol.md           # 阶段 7：多代理代码评审 Prompt、PDF 视觉巡检、P2 冻结
│   └── 05_battle_tested_lessons.md                    # 真实竞赛复盘的 6 条实战经验
├── scripts/
│   └── mmc_kit.py                                     # 5 合 1 CLI 工具（所有输入只读，结果落盘）
├── README.md
├── .gitignore
└── LICENSE
```

## 安装方式

将本仓库克隆至对应 Agent 工具的 Skill 目录即可自动发现与激活：

- **Antigravity / Codex（项目级）**：
  ```bash
  git clone git@github.com:Robin9989Law/math-modeling-competition-skill.git .agents/skills/math-modeling-competition
  ```
- **Antigravity（全局）**：
  ```bash
  git clone git@github.com:Robin9989Law/math-modeling-competition-skill.git ~/.gemini/config/skills/math-modeling-competition
  ```
- **Claude Code（项目级 / 全局）**：
  克隆至 `.claude/skills/math-modeling-competition` 或 `~/.claude/skills/math-modeling-competition`。

## CLI 工具速查 (`scripts/mmc_kit.py`)

支持 `python3` 直接运行（推荐设置 `PYTHONDONTWRITEBYTECODE=1`）或使用 `uv run`：

```bash
# 1. 初始化标准竞赛目录树与单一事实源账本
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py init-workspace \
  --root "./任务" --questions 4 --title "赛题名称"

# 2. 生成三工作表任务拆解台账（支持 .xlsx 或 .csv）
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py init-task-table \
  --out "./任务/02 题目和任务拆解/任务拆解.xlsx" --questions 4 --max-figs 5 --max-tables 8

# 3. 原始 Excel 数据法医级体检（仅只读原件，检出表头错位、类型混杂、跨表总量对齐）
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py audit-excel \
  --input "./任务/01 数据/原始数据.xlsx" --out-dir "./任务/01 数据/cleaned"

# 4. LaTeX 文稿静态审计（图表配额、断链资源、表格未转义 %、引用一致性、内部代号泄露）
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py audit-paper \
  --tex "./任务/07 论文/03 论文latex文稿/main.tex" --out-dir "./任务/08 评审/paper_audit"

# 5. 编译后 PDF 分页渲染为 PNG + 生成子代理分批清单
PYTHONDONTWRITEBYTECODE=1 python3 scripts/mmc_kit.py render-pdf \
  --pdf "./任务/07 论文/04 PDF 成稿/成稿.pdf" --out-dir "./任务/08 评审/pdf_pages" --dpi 150
```

## 环境依赖

- **必需**：Python 3.10+
- **可选增强**：
  - `openpyxl`（用于 `.xlsx` 任务拆解生成与 Excel 体检）
  - `pymupdf`（`fitz`）或 `pdftoppm`（用于 PDF 分页渲染）
  - `XeLaTeX` / `latexmk`（用于中文论文编译）

## License

[MIT](./LICENSE)
