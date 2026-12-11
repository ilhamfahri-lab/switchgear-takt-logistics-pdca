# LV Switchgear Assembly Line — Takt Time, Intralogistics & PDCA Operational Analytics

![Release](https://img.shields.io/badge/release-v1.0.0-0D9488)
![Tests](https://img.shields.io/badge/pytest-9%2F9%20passing-059669)
![Stack](https://img.shields.io/badge/stack-Power%20BI%20%7C%20SQL%20%7C%20Python%20%7C%20Lean%20PDCA-1E3A8A)

> **Transparency Note:** This repository presents an **independent simulated manufacturing engineering case study** (`seed=42`) inspired by Lean Manufacturing (Takt Time, Yamazumi, Line Balancing), PDCA continuous improvement, Pareto 80/20 root-cause analysis, and ISA-95 shopfloor-to-BI data integration. No proprietary company data or vendor branding is used.

## 1. Business Problem
A 5-station Low-Voltage (LV) Switchgear Panel Assembly Line operates on a **450-minute net shift** with a customer demand of **15 panels/shift** (**Takt Time = 30.00 min/panel**). During the 4-week baseline (`Pre-PDCA`, W01–W04), the line averaged only **11.95 panels/shift (79.67% target attainment)** because station `ST-03` (*Power & Control Wiring*) averaged **36.20 min/panel** (+6.20 min over Takt), driven heavily by **intralogistics waiting (60.36% of total non-value-added losses)** and unbalanced manual workload.

## 2. Verified PDCA Impact (`Pre-PDCA` W01–W04 vs `Post-PDCA` W05–W08)
All metrics below are computed deterministically by [`src/kpi_calculator.py`](src/kpi_calculator.py), audited by 9 automated checks in [`tests/test_kpi_verification.py`](tests/test_kpi_verification.py), and verified 1:1 inside Power BI Desktop:

| Operational KPI | Pre-PDCA (W01–W04) | Post-PDCA (W05–W08) | Verified Impact |
|---|---:|---:|---:|
| **Takt Time** | 30.00 min/panel | 30.00 min/panel | Target pace (`450 / 15`) |
| **Bottleneck Cycle Time (`ST-03`)** | 36.20 min/panel | 26.56 min/panel | **-9.64 min (-26.6%)** |
| **Line Balancing Efficiency (LBE)** | 71.45% | 88.67% *(88.68% PBI)* | **+17.22 pp** |
| **Shift Takt Adherence (`CT ≤ 30 min`)** | 0.00% | 100.00% | **+100.00 pp** |
| **Average Output (Target: 15/shift)** | 11.95 panels/shift | 14.90 panels/shift | **+2.95 panels/shift (99.33% attainment)** |
| **Average Downtime / Loss** | 91.32 min/shift | 37.00 min/shift | **-59.5%** |
| **OEE (`A × P × Q`)** | **58.40%** | **76.80%** | **+18.40 pp** |

## 3. Live Power BI Operational Dashboard (2 Pages)

> **Executive Presentation:** Download the 6-slide A3/PDCA management summary in [`presentation/PDCA_Improvement_Deck.pdf`](presentation/PDCA_Improvement_Deck.pdf).

### Page 1 — Takt Time & Yamazumi Line Balancing (`Pre-PDCA` Baseline vs. `Post-PDCA` Balanced)
**Baseline (`Pre-PDCA`, W01–W04):** Station `ST-03` breaches the `30.0 min` Takt reference line (`36.20 min`, `+6.20 min` gap; `71.45%` LBE; `0.00%` Takt adherence).
![Power BI Page 1 Pre-PDCA Baseline](assets/03_dashboard_page1_pre_pdca.png)

**Improved (`Post-PDCA`, W05–W08):** After balancing DIN-rail/terminal prep to `ST-02` and introducing pre-kitting carts + wiring checklists, all 5 stations operate smoothly below Takt (`26.56 min` max; `88.68%` LBE; `100.00%` Takt adherence; `14.90/15` panels/shift).
![Power BI Page 1 Post-PDCA Improved](assets/04_dashboard_page1_post_pdca.png)

### Page 2 — Intralogistics Pareto (80/20), Weekly OEE Step-Change & PDCA Action Matrix
`LOG-01` (*Material Kitting Delay*) leads baseline losses (`34.37%`), with total **Intralogistics** accounting for **60.36%** of Pre-PDCA downtime. Following Week 5 countermeasures, weekly downtime drops from ~`91 min/shift` to ~`37 min/shift` (`-59.5%`) and OEE jumps from ~`58%` to ~`77%`.
![Power BI Page 2 Pareto and PDCA Impact](assets/05_dashboard_page2_pareto_pdca.png)

## 4. Process Flow, Intralogistics & Shopfloor Digital Architecture

### 5-Station LV Switchgear Process Flow & Pre-Kitting Map
![LV Switchgear Process Flow and Intralogistics Kitting Map](assets/01_process_flow_vsm.png)

### Shopfloor Digital Infrastructure & Operational BI Architecture (ISA-95 Inspired)
![Shopfloor Digital Infrastructure and Operational BI Architecture](assets/02_digital_infra_arch.png)

## 5. Star Schema Data Model & Power BI Project (`.pbip`)
Defined in [`data/schema/star_schema.sql`](data/schema/star_schema.sql) and implemented natively in Microsoft's Git-friendly **Power BI Project** format ([`powerbi/Switchgear_Takt_PDCA.pbip`](powerbi/Switchgear_Takt_PDCA.pbip)):
- **Dimensions (4):** `dim_date` (40 workdays), `dim_station` (5 stations + ordered `station_label`), `dim_shift` (2 shifts), `dim_loss_reason` (6 loss codes).
- **Facts (3):** `fact_station_cycle` (400 shift-station Yamazumi records), `fact_shift_oee` (80 shift OEE records), `fact_loss_events` (600 reconciled loss events where `SUM(duration_min) == downtime_min` per shift).
- **Semantic Model (TMDL):** 9 single-direction (`1:*`) Star Schema relationships, explicit `"en-US"` Power Query CSV parsing via `DataFolderPath` parameter, and **31 audited DAX measures** documented in [`powerbi/dax_measures.md`](powerbi/dax_measures.md).

## 6. Quick Start & Verification
```powershell
# 1. Regenerate deterministic Star Schema CSV datasets
python src/generate_panel_line_data.py

# 2. Print audited KPI, Yamazumi, and Pareto report
python src/kpi_calculator.py

# 3. Run automated verification suite (built-in unittest or pytest in .venv)
python -m unittest discover -s tests -v
.\.venv\Scripts\pytest -v

# 4. Open interactive 2-page dashboard in Power BI Desktop (update DataFolderPath if cloned to another path)
Start-Process "powerbi\Switchgear_Takt_PDCA.pbip"
```

## 7. Repository Structure
```text
switchgear-takt-logistics-pdca/
├── README.md                           # Executive overview, verified KPIs, dashboard & diagrams
├── PROJECT_CONTEXT.md                  # Compact scope, locked stack & phase tracker
├── DECISION_LOG.md                     # Engineering assumptions & design rationale (DEC-01..DEC-08)
├── HANDOFF.md                          # Release v1.0.0 checkpoint
├── AGENTS.md                           # AI-assisted engineering governance rules
├── requirements.txt                    # Pinned test environment dependencies
├── data/
│   ├── raw/                            # 7 Star Schema CSV files (Pre/Post PDCA)
│   └── schema/
│       └── star_schema.sql             # Relational Star Schema DDL & indexes
├── src/
│   ├── config.json                     # Explicit simulation parameters (seed=42)
│   ├── generate_panel_line_data.py
│   └── kpi_calculator.py
├── tests/
│   └── test_kpi_verification.py        # 9 automated reconciliation & KPI tests
├── diagrams/
│   ├── 01_process_flow_vsm.drawio      # 5-station panel flow + intralogistics kitting map
│   └── 02_digital_infra_arch.drawio    # Shopfloor-to-Power BI digital infrastructure architecture
├── powerbi/
│   ├── Switchgear_Takt_PDCA.pbip       # Official Power BI Project entry point
│   ├── Switchgear_Takt_PDCA.SemanticModel/  # TMDL model (8 tables, 9 relations, 31 DAX measures)
│   ├── Switchgear_Takt_PDCA.Report/    # PBIR v2.0.0 2-page executive report
│   ├── dax_measures.md                 # Audited DAX reference & audit checklist
│   └── industrial_neutral_theme.json   # Vendor-neutral Industrial Slate & Teal theme
├── presentation/
│   └── PDCA_Improvement_Deck.pdf       # 6-slide Executive A3/PDCA improvement presentation
└── assets/
    ├── 01_process_flow_vsm.png         # 2x PNG process & intralogistics kitting diagram
    ├── 02_digital_infra_arch.png       # 2x PNG shopfloor digital infrastructure diagram
    ├── 03_dashboard_page1_pre_pdca.png # Live Power BI Page 1 (Pre-PDCA Baseline)
    ├── 04_dashboard_page1_post_pdca.png# Live Power BI Page 1 (Post-PDCA Balanced)
    └── 05_dashboard_page2_pareto_pdca.png # Live Power BI Page 2 (Pareto & Weekly PDCA Trend)
```

---
**Author:** Ilham Fahri — Final-Year Applied Bachelor (D4), Industrial Automation Engineering, Politeknik Negeri Bandung (POLBAN)
