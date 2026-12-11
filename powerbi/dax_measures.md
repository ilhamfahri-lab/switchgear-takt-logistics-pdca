# Power BI Build Blueprint & DAX Measures

> **Target File:** `powerbi/Switchgear_Takt_PDCA.pbix` (built natively in Power BI Desktop)  
> **Theme File:** `powerbi/industrial_neutral_theme.json` (vendor-neutral *Industrial Slate & Teal* palette)  
> **Source Data:** All 7 CSV files inside `data/raw/` (generated deterministically by `src/generate_panel_line_data.py`).

---

## 1. Star Schema Data Model Setup (Model View)

Import all 7 CSV files from `data/raw/` via **Get Data → Text/CSV**. Verify data types (dates as `Date`, durations/times as `Decimal Number`, unit counts/orders as `Whole Number`), then configure **single-direction (`1:*`)** relationships:

| From (Dimension `1`) | To (Fact `*`) | Cross-Filter |
|---|---|---|
| `dim_date[date_key]` | `fact_station_cycle[date_key]` | Single |
| `dim_date[date_key]` | `fact_shift_oee[date_key]` | Single |
| `dim_date[date_key]` | `fact_loss_events[date_key]` | Single |
| `dim_station[station_id]` | `fact_station_cycle[station_id]` | Single |
| `dim_station[station_id]` | `fact_loss_events[station_id]` | Single |
| `dim_shift[shift_id]` | `fact_station_cycle[shift_id]` | Single |
| `dim_shift[shift_id]` | `fact_shift_oee[shift_id]` | Single |
| `dim_shift[shift_id]` | `fact_loss_events[shift_id]` | Single |
| `dim_loss_reason[reason_id]` | `fact_loss_events[reason_id]` | Single |

> **Recommended Sorting Setup (Data View):**
> - Sort `dim_date[pdca_phase]` by `dim_date[phase_sort]` (`Pre-PDCA` first, `Post-PDCA` second).
> - Sort `dim_date[week_label]` by `dim_date[week_num]`.
> - Sort `dim_station[station_name]` (or a calculated column `Station Label = dim_station[station_id] & " - " & dim_station[station_name]`) by `dim_station[station_order]`.

---

## 2. DAX Measures (`_Measures` Table)

Create an empty table via **Home → Enter Data** named `_Measures`, then add the following verified DAX measures:

### A. Takt Time & Yamazumi Line Balancing (Page 1)

```dax
Takt Time (min) =
AVERAGE(dim_station[takt_time_min])
```

```dax
Avg VA Work (min) =
AVERAGE(fact_station_cycle[va_work_min_per_panel])
```

```dax
Avg Logistics Wait (min) =
AVERAGE(fact_station_cycle[logistics_wait_min_per_panel])
```

```dax
Avg Rework & Stop (min) =
AVERAGE(fact_station_cycle[rework_downtime_min_per_panel])
```

```dax
Avg Total Cycle Time (min) =
AVERAGE(fact_station_cycle[total_cycle_time_min])
```

```dax
Avg Takt Gap (min) =
[Avg Total Cycle Time (min)] - [Takt Time (min)]
```

```dax
Bottleneck Cycle Time (min) =
MAXX(
    VALUES(dim_station[station_id]),
    [Avg Total Cycle Time (min)]
)
```

```dax
Line Balancing Efficiency % =
VAR StationCount = COUNTROWS(VALUES(dim_station[station_id]))
VAR SumStationCT =
    SUMX(
        VALUES(dim_station[station_id]),
        [Avg Total Cycle Time (min)]
    )
VAR BottleneckCT = [Bottleneck Cycle Time (min)]
RETURN
    DIVIDE(SumStationCT, StationCount * BottleneckCT)
```

```dax
Total Shifts =
COUNTROWS(fact_shift_oee)
```

```dax
Shift Takt Adherence % =
VAR AdherentShifts =
    COALESCE(
        COUNTROWS(
            FILTER(
                fact_shift_oee,
                fact_shift_oee[bottleneck_cycle_time_min] <= 30.0
            )
        ),
        0
    )
RETURN
    DIVIDE(AdherentShifts, [Total Shifts], 0)
```

```dax
Avg Output per Shift =
AVERAGE(fact_shift_oee[total_units])
```

```dax
Target Attainment % =
DIVIDE(
    SUM(fact_shift_oee[total_units]),
    SUM(fact_shift_oee[target_units])
)
```

### B. OEE & Downtime (Pages 1 & 2)

```dax
Total Planned Time (min) =
SUM(fact_shift_oee[planned_time_min])
```

```dax
Total Downtime (min) =
SUM(fact_shift_oee[downtime_min])
```

```dax
Avg Downtime per Shift (min) =
AVERAGE(fact_shift_oee[downtime_min])
```

```dax
Total Run Time (min) =
SUM(fact_shift_oee[run_time_min])
```

```dax
Availability % =
DIVIDE([Total Run Time (min)], [Total Planned Time (min)])
```

```dax
Performance % =
DIVIDE(
    SUMX(
        fact_shift_oee,
        fact_shift_oee[ideal_cycle_time_min] * fact_shift_oee[total_units]
    ),
    [Total Run Time (min)]
)
```

```dax
Quality % =
DIVIDE(
    SUM(fact_shift_oee[good_units]),
    SUM(fact_shift_oee[total_units])
)
```

```dax
OEE % =
[Availability %] * [Performance %] * [Quality %]
```

### C. Intralogistics Pareto 80/20 & PDCA Before/After Deltas (Page 2)

```dax
Total Loss Duration (min) =
SUM(fact_loss_events[duration_min])
```

```dax
Loss Share % =
DIVIDE(
    [Total Loss Duration (min)],
    CALCULATE([Total Loss Duration (min)], ALLSELECTED(dim_loss_reason))
)
```

```dax
Pareto Cumulative % =
VAR CurrentLoss = [Total Loss Duration (min)]
VAR TotalLossAll =
    CALCULATE(
        [Total Loss Duration (min)],
        ALLSELECTED(dim_loss_reason)
    )
VAR CumulativeLoss =
    SUMX(
        FILTER(
            ALLSELECTED(dim_loss_reason),
            [Total Loss Duration (min)] >= CurrentLoss
        ),
        [Total Loss Duration (min)]
    )
RETURN
    IF(
        NOT ISBLANK(CurrentLoss),
        DIVIDE(CumulativeLoss, TotalLossAll)
    )
```

```dax
Intralogistics Loss Share % =
DIVIDE(
    CALCULATE(
        [Total Loss Duration (min)],
        dim_loss_reason[loss_category] = "Intralogistics"
    ),
    CALCULATE(
        [Total Loss Duration (min)],
        ALLSELECTED(dim_loss_reason)
    )
)
```

```dax
OEE Pre-PDCA % =
CALCULATE([OEE %], dim_date[pdca_phase] = "Pre-PDCA")
```

```dax
OEE Post-PDCA % =
CALCULATE([OEE %], dim_date[pdca_phase] = "Post-PDCA")
```

```dax
OEE Gain (pp) =
([OEE Post-PDCA %] - [OEE Pre-PDCA %]) * 100
```

```dax
Downtime Pre-PDCA (min) =
CALCULATE([Total Loss Duration (min)], dim_date[pdca_phase] = "Pre-PDCA")
```

```dax
Downtime Post-PDCA (min) =
CALCULATE([Total Loss Duration (min)], dim_date[pdca_phase] = "Post-PDCA")
```

```dax
Downtime Reduction % =
DIVIDE(
    [Downtime Post-PDCA (min)] - [Downtime Pre-PDCA (min)],
    [Downtime Pre-PDCA (min)]
)
```

---

## 3. Exact 2-Page Visual Layout Guide

Apply the theme first: **View → Themes dropdown → Browse for themes → `powerbi/industrial_neutral_theme.json`**.

### Page 1: `01 Takt & Line Balancing`
* **Header Banner (Top):** Dark slate rectangle (`#0F172A`) — Title: `LV SWITCHGEAR ASSEMBLY LINE | TAKT TIME & LINE BALANCING`
* **Slicers (Top-Right / Left Strip):**
  1. `dim_date[pdca_phase]` (Tile/Button slicer: `Pre-PDCA` | `Post-PDCA`)
  2. `dim_shift[shift_name]` (Dropdown)
  3. `dim_date[week_label]` (Dropdown)
* **Top KPI Card Row (5 Cards):**
  1. `Takt Time (min)` → `30.00`
  2. `Bottleneck Cycle Time (min)` → `36.20` (Pre) / `26.56` (Post)
  3. `Line Balancing Efficiency %` → `71.45%` (Pre) / `88.67%` (Post)
  4. `Shift Takt Adherence %` → `0.00%` (Pre) / `100.00%` (Post)
  5. `Avg Output per Shift` → `11.95` (Pre) / `14.90` (Post)
* **Main Left Visual (65% width) — Yamazumi Stacked Column Chart:**
  * **X-Axis:** `dim_station[Station Label]` (sorted by `station_order`)
  * **Y-Axis (stacked in exact order):**
    1. `[Avg VA Work (min)]` *(Steel Blue `#1E3A8A`)*
    2. `[Avg Logistics Wait (min)]` *(Amber `#D97706`)*
    3. `[Avg Rework & Stop (min)]` *(Crimson `#DC2626`)*
  * **Analytics Pane → Add Y-Axis Constant Line:** Value = `30`, Color = `#DC2626`, Style = Dashed, Label = `Takt Time = 30.0 min`.
* **Right Visual (35% width) — Station Summary Table:**
  * Columns: `station_id`, `station_name`, `[Avg VA Work (min)]`, `[Avg Logistics Wait (min)]`, `[Avg Rework & Stop (min)]`, `[Avg Total Cycle Time (min)]`, `[Avg Takt Gap (min)]` (conditional formatting: red if `> 0`, green if `<= 0`).

### Page 2: `02 Logistics Pareto & PDCA Impact`
* **Header Banner (Top):** Title: `LV SWITCHGEAR ASSEMBLY LINE | INTRALOGISTICS PARETO (80/20) & PDCA IMPACT`
* **Slicers:** Same synced slicers (`pdca_phase`, `shift_name`, `week_label`).
* **Top KPI Card Row (5 Cards):**
  1. `OEE %` (`58.40%` Pre → `76.80%` Post)
  2. `Availability %` (`79.71%` → `91.78%`)
  3. `Performance %` (`79.96%` → `86.59%`)
  4. `Quality %` (`91.63%` → `96.64%`)
  5. `Intralogistics Loss Share %` (`60.36%` Pre-PDCA)
* **Top-Left Visual — Pareto 80/20 (Line and Clustered Column Chart):**
  * **X-Axis:** `dim_loss_reason[reason_name]` (sorted descending by `[Total Loss Duration (min)]`)
  * **Column Y-Axis:** `[Total Loss Duration (min)]`
  * **Line Y-Axis:** `[Pareto Cumulative %]` (format as `0.0%`, secondary axis `0%–100%`, add horizontal dashed reference line at `0.80` for the 80% Pareto threshold).
* **Top-Right Visual — Weekly PDCA Trend (Line and Clustered Column Chart):**
  * **X-Axis:** `dim_date[week_label]` (`W01`..`W08`, clear visual jump between `W04` and `W05`!)
  * **Column Y-Axis:** `[Avg Downtime per Shift (min)]`
  * **Line Y-Axis:** `[OEE %]`
* **Bottom Visual — PDCA Countermeasure Action Matrix (Table):**
  * Columns: `dim_loss_reason[reason_id]`, `dim_loss_reason[loss_category]`, `dim_loss_reason[reason_name]`, `dim_loss_reason[pdca_countermeasure]`, `[Downtime Pre-PDCA (min)]`, `[Downtime Post-PDCA (min)]`, `[Downtime Reduction %]`.

---

## 4. Audit Checklist (Verify Power BI Against Python Truth)

After assembling the dashboard, toggle the `pdca_phase` slicer and verify your Power BI cards match these exact `pytest`-audited benchmarks:

| Measure | Pre-PDCA (`W01–W04`) | Post-PDCA (`W05–W08`) |
|---|---:|---:|
| `Bottleneck Cycle Time (min)` | `36.20` | `26.56` |
| `Line Balancing Efficiency %` | `71.45%` | `88.67%` |
| `Shift Takt Adherence %` | `0.00%` | `100.00%` |
| `Avg Output per Shift` | `11.95` | `14.90` |
| `Target Attainment %` | `79.67%` | `99.33%` |
| `Avg Downtime per Shift (min)` | `91.32` | `37.00` |
| `Availability %` | `79.71%` | `91.78%` |
| `Performance %` | `79.96%` | `86.59%` |
| `Quality %` | `91.63%` | `96.64%` |
| `OEE %` | `58.40%` | `76.80%` |
| `Intralogistics Loss Share %` | `60.36%` | `55.70%` |
