# LV Switchgear Assembly Line — Takt Time, Intralogistics & PDCA Operational Analytics

> **Project Status:** Phase 0 Initialized (Structure & Governance Ready)  
> **Note:** This repository presents an **independent simulated manufacturing engineering case study** inspired by Lean Manufacturing (Takt Time, Yamazumi, Line Balancing), PDCA continuous improvement, Pareto 80/20 root-cause analysis, and ISA-95 shopfloor-to-BI data integration.

## Overview
This project models a 5-station **Low-Voltage (LV) Switchgear Panel Assembly Line** facing missed daily delivery targets caused by an unbalanced wiring bottleneck (`ST-03`) and intralogistics material-kitting delays. Using a reproducible Python data pipeline, SQL Star Schema, automated `pytest` KPI verification, process/digital infrastructure diagrams, and a 2-page Power BI operational dashboard, it evaluates and quantifies the impact of a structured **PDCA improvement cycle**.

## Repository Structure
```text
switchgear-takt-logistics-pdca/
├── README.md                  # Executive project overview & verified results
├── PROJECT_CONTEXT.md         # Compact scope, locked stack & phase tracker
├── DECISION_LOG.md            # Engineering assumptions & design rationale
├── HANDOFF.md                 # Current session checkpoint
├── AGENTS.md                  # AI-assisted engineering governance rules
├── data/
│   ├── raw/                   # Generated Pre-PDCA & Post-PDCA CSV datasets
│   └── schema/                # Star Schema SQL DDL
├── src/                       # Deterministic dataset generator & KPI engine
├── tests/                     # Automated pytest KPI verification suite
├── diagrams/                  # Process/Kitting Flow & Shopfloor Digital Infra (.drawio / PNG)
├── powerbi/                   # Power BI dashboard (.pbix) & DAX documentation
├── presentation/              # Executive PDCA / A3 improvement slide deck (PDF)
└── assets/                    # Dashboard & architecture screenshots for documentation
```

## Planned Deliverables (`v1.0.0`)
1. **Verified Dataset & Star Schema:** Deterministic 8-week production, cycle-time, and intralogistics logs (`Pre-PDCA` vs `Post-PDCA`) verified by `pytest`.
2. **2-Page Power BI Dashboard:**
   - *Page 1:* Takt Time & Yamazumi Line Balancing Overview
   - *Page 2:* Intralogistics Pareto (80/20) & PDCA Pre/Post Impact
3. **Engineering Diagrams:** Process & Material Kitting Flow + Shopfloor Digital Infrastructure Architecture.
4. **Executive PDCA Deck:** 6–7 slide A3 improvement summary for operational stakeholders.

---
**Author:** Ilham Fahri — Final-Year Applied Bachelor (D4), Industrial Automation Engineering, Politeknik Negeri Bandung (POLBAN)
