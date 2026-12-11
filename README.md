# LV Switchgear Assembly Line — Takt Time, Intralogistics & PDCA Operational Analytics

![Release](https://img.shields.io/badge/release-v1.0.0-0D9488)
![Tests](https://img.shields.io/badge/pytest-9%2F9%20passing-059669)
![Stack](https://img.shields.io/badge/Power%20BI%20%7C%20SQL%20%7C%20Python%20%7C%20Lean%20PDCA-1E3A8A)

> **30-Second Summary:** End-to-end operational analytics & Lean PDCA case study for a 5-station **LV Switchgear Panel Assembly Line** (`450 min/shift`, target `15 panels/shift`, **Takt Time = 30.00 min/panel**). Eliminates an electrical wiring bottleneck (`ST-03`) and intralogistics material-kitting delays through Line Balancing, Two-Bin Kanban, and a 2-page Power BI dashboard backed by an audited Star Schema.
>
> **Quick Links:** [6-Slide Executive PDCA Deck (PDF)](presentation/PDCA_Improvement_Deck.pdf) · [Power BI Project (`.pbip`)](powerbi/Switchgear_Takt_PDCA.pbip) · [DAX Measures & Audit Checklist](powerbi/dax_measures.md) · [SQL Star Schema](data/schema/star_schema.sql)

---

## Verified PDCA Impact (`Pre-PDCA` W01–W04 vs. `Post-PDCA` W05–W08)

| KPI | Pre-PDCA (40 Shifts) | Post-PDCA (40 Shifts) | Impact |
|---|---:|---:|---:|
| **Bottleneck Cycle Time (`ST-03` vs. 30.0 min Takt)** | 36.20 min (+6.20) | 26.56 min (-3.44) | **-26.6% (-9.64 min)** |
| **Line Balancing Efficiency (LBE)** | 71.45% | 88.68% | **+17.23 pp** |
| **Shift Takt Adherence (`CT ≤ 30.0 min`)** | 0.00% | 100.00% | **+100.00 pp** |
| **Average Output (Target: 15 panels/shift)** | 11.95 (79.7%) | 14.90 (99.3%) | **+2.95 panels/shift** |
| **Average Downtime & Waiting Loss** | 91.32 min/shift | 37.00 min/shift | **-59.5%** |
| **Overall Line OEE (`A × P × Q`)** | **58.40%** | **76.80%** | **+18.40 pp** |

---

## Interactive Power BI Dashboard (Before vs. After)

### Page 1 — Takt Time & Yamazumi Line Balancing
| Before: `Pre-PDCA` Baseline (`ST-03` breaches 30.0 min Takt) | After: `Post-PDCA` Balanced (All 5 stations below Takt) |
| :---: | :---: |
| ![Pre-PDCA Baseline](assets/03_dashboard_page1_pre_pdca.png) | ![Post-PDCA Balanced](assets/04_dashboard_page1_post_pdca.png) |

### Page 2 — Intralogistics Pareto (80/20), Weekly OEE Step-Change & PDCA Action Matrix
*Intralogistics delays (`LOG-01`, `LOG-02`, `LOG-03`) drive **60.36%** of baseline losses. Following Week 5 countermeasures (pre-kitting cart, two-bin Kanban, wiring poka-yoke), total line loss drops from **3,652.8 min → 1,480.0 min (-59.5%)** and weekly OEE jumps from ~58% to ~77%.*

![Pareto and Weekly PDCA Impact](assets/05_dashboard_page2_pareto_pdca.png)

---

## Process Flow & Shopfloor Digital Architecture

| 5-Station Assembly & Intralogistics Pre-Kitting Flow | Shopfloor Digital Infrastructure & BI Data Flow (ISA-95 Inspired) |
| :---: | :---: |
| ![Process and Kitting Flow](assets/01_process_flow_vsm.png) | ![Digital Infrastructure Architecture](assets/02_digital_infra_arch.png) |

---

## Production-Ready: How to Plug In Real Factory Data
> **Data Transparency:** This portfolio uses a **deterministic simulated dataset (`seed=42`)** generated from explicit process parameters in [`src/config.json`](src/config.json) so no proprietary plant data is exposed. The semantic model is strictly decoupled from the data source and ready for live factory data in 3 steps:

1. **Map Plant Logs to Star Schema:** Export shopfloor stopwatch/Excel/MES logs into the 7 table schemas defined in [`data/schema/star_schema.sql`](data/schema/star_schema.sql).
2. **Switch 1 Parameter in Power BI:** Open [`powerbi/Switchgear_Takt_PDCA.pbip`](powerbi/Switchgear_Takt_PDCA.pbip) → **Transform data → Manage Parameters → `DataFolderPath`** (or redirect Power Query connectors to SharePoint / OneDrive / SQL Server).
3. **Click Refresh:** All 9 single-direction (`1:*`) relationships, 31 DAX measures, and both executive pages recalculate automatically on real production data.

---

<details>
<summary><strong>Technical Details: Data Lineage, Star Schema, Verification Commands & Repository Structure</strong></summary>

### Data Lineage & Reconciliation
- `src/config.json` → `src/generate_panel_line_data.py` (`seed=42`) → 7 CSV tables in `data/raw/` → Power Query M (`en-US` locale typing) → VertiPaq Star Schema (`_Measures`: 31 DAX measures).
- **1:1 Audit Rule:** Every shift's `fact_shift_oee.downtime_min` equals `SUM(fact_loss_events.duration_min)`, and every shift satisfies `0 < Availability, Performance, Quality, OEE <= 1.0`. Verified automatically by 9 `pytest` checks.

### Star Schema Tables
- **Dimensions (4):** `dim_date` (40 workdays), `dim_station` (5 stations), `dim_shift` (2 shifts), `dim_loss_reason` (6 root-cause codes).
- **Facts (3):** `fact_station_cycle` (400 shift-station Yamazumi records), `fact_shift_oee` (80 shift OEE records), `fact_loss_events` (600 reconciled loss events).

### Quick Start & Verification
```powershell
# Regenerate deterministic Star Schema CSV datasets
python src/generate_panel_line_data.py

# Print audited KPI, Yamazumi, and Pareto summary
python src/kpi_calculator.py

# Run 9 automated reconciliation & KPI tests
python -m unittest discover -s tests -v
.\.venv\Scripts\pytest -v
```

### Repository Structure
```text
switchgear-takt-logistics-pdca/
├── README.md                              # 30-second overview & visual showcase
├── PROJECT_CONTEXT.md                     # Scope, locked stack & phase tracker
├── DECISION_LOG.md                        # Engineering assumptions (DEC-01..DEC-08)
├── HANDOFF.md                             # Release v1.0.0 checkpoint
├── AGENTS.md                              # AI-assisted engineering governance
├── data/
│   ├── raw/                               # 7 Star Schema CSVs (Pre/Post PDCA)
│   └── schema/star_schema.sql             # Relational Star Schema DDL & indexes
├── src/
│   ├── config.json                        # Explicit line & PDCA parameters (seed=42)
│   ├── generate_panel_line_data.py        # Deterministic data generator
│   └── kpi_calculator.py                  # Audited Python KPI engine
├── tests/test_kpi_verification.py         # 9 automated pytest checks
├── diagrams/                              # Editable .drawio process & architecture sources
├── powerbi/
│   ├── Switchgear_Takt_PDCA.pbip          # Official Power BI Project (TMDL + PBIR v2.0.0)
│   ├── dax_measures.md                    # 31 DAX measures & audit benchmark table
│   └── industrial_neutral_theme.json      # Vendor-neutral Industrial Slate & Teal theme
├── presentation/PDCA_Improvement_Deck.pdf # 6-slide Executive A3/PDCA presentation
└── assets/                                # 5 exported diagrams & live dashboard PNGs
```

</details>

---
**Author:** Ilham Fahri — Final-Year Applied Bachelor (D4), Industrial Automation Engineering, Politeknik Negeri Bandung (POLBAN)
