# PROJECT_CONTEXT.md — Project Brain

> Keep ≤ 1 page. Read at the start of every session.
> **Last updated:** 2026-12-11

---

## 1. Project Identity
- **Project Title:** LV Switchgear Assembly Line — Takt Time Line Balancing, Intralogistics & PDCA Operational Analytics
- **Repository:** `switchgear-takt-logistics-pdca`
- **Owner:** Ilham Fahri — Final-Year Industrial Automation Engineering (D4), POLBAN
- **Domain:** Electro-Mechanical Panel Manufacturing · Lean Manufacturing · Intralogistics · Operational BI

## 2. Objective (1 Sentence)
Build a reproducible, end-to-end manufacturing analytics portfolio demonstrating Takt Time bottleneck analysis (Yamazumi), intralogistics root-cause Pareto (80/20), PDCA pre/post improvement verification, shopfloor digital infrastructure mapping, and an executive Power BI dashboard for a 5-station LV switchgear panel assembly line.

## 3. Compact Architecture
`Deterministic Plant Data Generator (Python) → CSV / Star Schema (SQL DDL) → Automated KPI Verification (pytest) → Power BI Operational Dashboard (2 Pages + DAX) + Process/Digital Diagrams (draw.io) + PDCA A3 Presentation Deck`

## 4. Case Study Scope (5-Station Panel Assembly Line)
- **Effective Shift Time:** `450 min/shift` (7.5 hours net working time)
- **Customer Demand Target:** `15 panels/shift` → **Takt Time = 30.0 min/panel**
- **Stations:**
  1. `ST-01` Enclosure & Busbar Prep
  2. `ST-02` Mechanical & Component Mounting
  3. `ST-03` Power & Control Wiring *(Baseline Bottleneck)*
  4. `ST-04` FAT & Quality Inspection
  5. `ST-05` Final Labeling & Packing
- **Simulation Horizon:** 8 working weeks — Weeks 1–4 (`Pre-PDCA Baseline`) vs Weeks 5–8 (`Post-PDCA Improved`).
- **PDCA Countermeasures Modeled:**
  1. **Line Balancing:** Reassign standardized sub-assembly tasks from `ST-03` to `ST-02`.
  2. **Intralogistics Pre-Kitting:** Introduce pre-kitted component carts from warehouse to reduce `ST-03` material waiting time.
  3. **Standardized Wiring Checklist:** Reduce minor wiring rework loops.

## 5. Locked Stack
`Windows native · Python 3 stdlib (.venv: pytest) · SQL (Star Schema DDL) · Power BI Desktop (DAX) · draw.io / Visio · PowerPoint · Git / GitHub`

## 6. Reference Frameworks (Aligned With / Inspired By)
`Lean Manufacturing (Takt Time, Yamazumi, Line Balancing) · PDCA (Plan-Do-Check-Act) · Pareto 80/20 · OEE (Availability × Performance × Quality) · ISA-95 (Shopfloor-to-BI Data Flow)`

## 7. Phase Status
| Phase | Status | Notes |
|---|---|---|
| Phase 0 — Folder & Governance Setup | ✅ | Directory tree, starter docs & GitHub repo live |
| Phase 1 — Data Generator, SQL Schema & KPI Verification (`pytest`) | ✅ | 7 Star Schema CSVs generated; 9/9 automated KPI & integrity tests passing |
| Phase 2 — Diagrams (`.drawio`) & DAX Blueprint | ✅ | Process/Kitting VSM, Digital Infra `.drawio`, DAX blueprint & neutral JSON theme ready |
| Phase 3 — Power BI Dashboard Build (2 Pages) | ✅ | Official `.pbip` (TMDL + PBIR v2.0.0) built & verified in Power BI Desktop; both `.drawio` diagrams exported to 2x PNG in `assets/` |
| Phase 4 — README Packaging & GitHub Release `v1.0.0` | ✅ | Live Power BI screenshots embedded in `README.md`, clean gallery in `assets/`, tag `v1.0.0` released |
| Phase 5 — Executive PDCA A3 Slide Deck (Bonus / Interview Prep) | ✅ | 6-slide executive landscape deck generated at `presentation/PDCA_Improvement_Deck.pdf` |

## 8. OUT OF SCOPE (MVP v1.0.0)
- Live PLC/SCADA runtime simulation (handled in separate projects)
- Paid Power BI Pro/Fabric cloud deployment or heavy Docker stacks
- Real proprietary factory data or vendor-branded templates

## 9. BACKLOG (Post-v1.0.0 Only)
- Optional Phase 2 live collector (Node-RED / Python writing to local PostgreSQL for live Power BI refresh demo)
