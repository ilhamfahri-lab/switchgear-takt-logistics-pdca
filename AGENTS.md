# AGENTS.md — Project Rules for AI Assistants

> Owner: **Ilham Fahri** (D4 Industrial Automation Engineering — POLBAN).
> The owner is the Lead Engineer responsible for all assumptions, verification, and interview explanations; AI acts strictly as an engineering accelerator.

---

## 0. Before Starting Any Task
1. Read `PROJECT_CONTEXT.md` (objective, locked stack, active phase, scope boundaries) and `HANDOFF.md` (latest checkpoint).
2. Execute **only** what is requested. Do not expand scope or add unapproved complexity.
3. For multi-file or structural changes, state a short plan (≤ 5 bullets) before editing unless already approved.

## 1. Locked Stack & Environment
- **Environment:** Windows native (16 GB RAM, 2 GB VRAM), zero-cost tools (no paid cloud services or heavy Docker containers).
- **Locked Stack:** `Python 3 (.venv: pandas, numpy, pytest)` · `SQL (Star Schema DDL)` · `Power BI Desktop (DAX)` · `draw.io / Microsoft Visio` · `Microsoft PowerPoint` · `Git / GitHub`.
- **No Unapproved Stack Additions:** Do not introduce external BI tools, cloud services, or extra libraries without recording the rationale in `DECISION_LOG.md`.

## 2. Engineering & Code Standards
- **Language:** Code, variable names, SQL schemas, DAX measures, commits, and public documentation in **English**. Discussion with the owner may be in Indonesian.
- **Deterministic & Reproducible Data:** All simulated manufacturing logs must use a fixed random seed and explicit parameters stored in a config dictionary/file (no unexplained magic numbers).
- **Verified KPIs:** Every operational metric (`Takt Time`, `Cycle Time`, `Line Balancing Efficiency`, `OEE`, `Logistics Waiting Time`, `Pareto Share`) must be calculated in Python and covered by automated `pytest` verification before being replicated in Power BI DAX.
- **Vendor Neutrality & Honesty:**
  - Never use proprietary company names, logos, or branded theme names. Keep the case study strictly neutral (`LV Switchgear / Electro-Mechanical Panel Assembly Line`).
  - Explicitly state that the dataset is a **simulated engineering case study** inspired by Lean Manufacturing, PDCA, and ISA-95 OT/IT data flow principles (not real plant production data).

## 3. Hard Prohibitions
- Do not overwrite or corrupt binary files (`*.pbix`, `*.pptx`, `*.pdf`) via raw text hacks; build Power BI visuals cleanly in Power BI Desktop.
- Do not fabricate metrics or claim unverified improvements. All reported percentages in `README.md` and slides must match verified Python/Power BI outputs.
