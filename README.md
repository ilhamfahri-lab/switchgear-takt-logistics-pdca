# LV Switchgear Assembly Line — Takt Time, Intralogistics & PDCA Operational Analytics

> **Project Status:** Phase 2 Complete (Star Schema Data, Verified KPI Engine, DAX Blueprint & Engineering Diagrams Ready)  
> **Transparency Note:** This repository presents an **independent simulated manufacturing engineering case study** (`seed=42`) inspired by Lean Manufacturing (Takt Time, Yamazumi, Line Balancing), PDCA continuous improvement, Pareto 80/20 root-cause analysis, and ISA-95 shopfloor-to-BI data integration. No proprietary company data or vendor branding is used.

## 1. Business Problem
A 5-station Low-Voltage (LV) Switchgear Panel Assembly Line operates on a **450-minute net shift** with a customer demand of **15 panels/shift** (**Takt Time = 30.00 min/panel**). During the 4-week baseline (`Pre-PDCA`), the line averaged only **11.95 panels/shift (79.7% target attainment)** because station `ST-03` (*Power & Control Wiring*) averaged **36.20 min/panel** (+6.20 min over Takt), driven heavily by **intralogistics waiting (60.4% of total non-value-added losses)** and unbalanced manual workload.

## 2. Verified PDCA Impact (`Pre-PDCA` W01–W04 vs `Post-PDCA` W05–W08)
All metrics below are computed deterministically by [`src/kpi_calculator.py`](src/kpi_calculator.py) and audited by 9 automated checks in [`tests/test_kpi_verification.py`](tests/test_kpi_verification.py):

| Operational KPI | Pre-PDCA (W01–W04) | Post-PDCA (W05–W08) | Verified Impact |
|---|---:|---:|---:|
| **Takt Time** | 30.00 min/panel | 30.00 min/panel | Target pace (`450 / 15`) |
| **Bottleneck Cycle Time (`ST-03`)** | 36.20 min/panel | 26.56 min/panel | **-9.64 min (-26.6%)** |
| **Line Balancing Efficiency (LBE)** | 71.45% | 88.67% | **+17.22 pp** |
| **Shift Takt Adherence (`CT ≤ 30 min`)** | 0.00% | 100.00% | **+100.00 pp** |
| **Average Output (Target: 15/shift)** | 11.95 panels/shift | 14.90 panels/shift | **+2.95 panels/shift (99.3% attainment)** |
| **Average Downtime / Loss** | 91.32 min/shift | 37.00 min/shift | **-59.5%** |
| **OEE (`A × P × Q`)** | **58.40%** | **76.80%** | **+18.40 pp** |

### Pre-PDCA Root-Cause Pareto (Top Drivers)
1. **`LOG-01` Material Kitting Delay (Warehouse → Wiring)** — `34.37%` *(Intralogistics)*
2. **`QLT-01` Control Wiring Rework & Ferrule Error** — `21.44%` *(Quality & Rework)*
3. **`LOG-02` Point-of-Use Bin Shortage (Fasteners/Terminals)** — `16.83%` *(Intralogistics — cumulative `72.64%`)*
4. **`EQP-01` FAT Test Jig Setup & Calibration Delay** — `12.08%` *(Equipment & Setup — cumulative `84.72%`)*

## 3. Star Schema Data Model
Defined in [`data/schema/star_schema.sql`](data/schema/star_schema.sql) and exported to `data/raw/` for direct PostgreSQL or Power BI Desktop ingestion:
- **Dimensions (4):** `dim_date` (40 workdays), `dim_station` (5 stations), `dim_shift` (2 shifts), `dim_loss_reason` (6 loss codes).
- **Facts (3):** `fact_station_cycle` (400 shift-station Yamazumi records), `fact_shift_oee` (80 shift OEE records), `fact_loss_events` (600 reconciled loss events where `SUM(duration_min) == downtime_min` per shift).

## 4. Quick Start & Verification
```powershell
# 1. Regenerate deterministic Star Schema CSV datasets
python src/generate_panel_line_data.py

# 2. Print audited KPI, Yamazumi, and Pareto report
python src/kpi_calculator.py

# 3. Run automated verification suite (works with built-in unittest or pytest in .venv)
python -m unittest discover -s tests -v
# or inside .venv:
.\.venv\Scripts\pytest -v
```

## 5. Repository Structure
```text
switchgear-takt-logistics-pdca/
├── README.md                  # Executive project overview & verified KPIs
├── PROJECT_CONTEXT.md         # Compact scope, locked stack & phase tracker
├── DECISION_LOG.md            # Engineering assumptions & design rationale
├── HANDOFF.md                 # Current session checkpoint
├── AGENTS.md                  # AI-assisted engineering governance rules
├── requirements.txt           # Pinned test environment dependencies
├── data/
│   ├── raw/                   # 7 Star Schema CSV files (Pre/Post PDCA)
│   └── schema/
│       └── star_schema.sql    # Relational Star Schema DDL & indexes
├── src/
│   ├── config.json            # Explicit simulation parameters (seed=42)
│   ├── generate_panel_line_data.py
│   └── kpi_calculator.py
├── tests/
│   └── test_kpi_verification.py
├── diagrams/
│   ├── 01_process_flow_vsm.drawio      # 5-station panel flow + intralogistics kitting map
│   └── 02_digital_infra_arch.drawio    # Shopfloor-to-Power BI digital infrastructure architecture
├── powerbi/
│   ├── dax_measures.md                 # Audited DAX formulas & 2-page Power BI build blueprint
│   └── industrial_neutral_theme.json   # Vendor-neutral Industrial Slate & Teal theme
├── presentation/                       # Phase 5: Executive PDCA A3 slide deck (PDF)
└── assets/                             # Phase 3–4: Exported diagram & dashboard screenshots
```

---
**Author:** Ilham Fahri — Final-Year Applied Bachelor (D4), Industrial Automation Engineering, Politeknik Negeri Bandung (POLBAN)
