"""Deterministic dataset generator for LV Switchgear Panel Assembly Line.

Generates 7 Star Schema CSV tables (4 dimensions, 3 facts) covering 8 working weeks
(Weeks 1-4 Pre-PDCA baseline vs Weeks 5-8 Post-PDCA improved state) with full
mathematical reconciliation between shift downtime and logged loss events.

Usage:
    python src/generate_panel_line_data.py
"""

from __future__ import annotations

import csv
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "src" / "config.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Load simulation parameters from JSON configuration."""
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _clamp_positive(value: float, minimum: float = 0.2) -> float:
    return round(max(minimum, value), 2)


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_datasets(
    config_path: Path = DEFAULT_CONFIG_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
) -> dict[str, int]:
    """Generate all Star Schema CSV files and return row counts per table."""
    cfg = load_config(config_path)
    sim = cfg["simulation"]
    line = cfg["line_parameters"]
    shifts = cfg["shifts"]
    stations = cfg["stations"]
    loss_reasons = cfg["loss_reasons"]
    quality_cfg = cfg["quality_parameters"]

    rng = random.Random(sim["seed"])
    start_dt = date.fromisoformat(sim["start_date"])
    num_weeks = int(sim["num_weeks"])
    pre_pdca_weeks = int(sim["pre_pdca_weeks"])
    workdays_per_week = int(sim["workdays_per_week"])

    takt_time = float(line["takt_time_min"])
    ideal_ct = float(line["ideal_cycle_time_min"])

    # 1. Build dimension tables
    dim_date: list[dict[str, Any]] = []
    for week_idx in range(num_weeks):
        week_num = week_idx + 1
        phase = "Pre-PDCA" if week_num <= pre_pdca_weeks else "Post-PDCA"
        phase_sort = 1 if phase == "Pre-PDCA" else 2
        for day_idx in range(workdays_per_week):
            current_dt = start_dt + timedelta(days=week_idx * 7 + day_idx)
            dim_date.append(
                {
                    "date_key": current_dt.isoformat(),
                    "week_num": week_num,
                    "week_label": f"W{week_num:02d}",
                    "month_name": current_dt.strftime("%B"),
                    "day_name": current_dt.strftime("%A"),
                    "pdca_phase": phase,
                    "phase_sort": phase_sort,
                }
            )

    dim_station = [
        {
            "station_id": s["station_id"],
            "station_name": s["station_name"],
            "station_order": s["station_order"],
            "process_area": s["process_area"],
            "takt_time_min": f"{takt_time:.2f}",
            "operators_assigned": s["operators_assigned"],
        }
        for s in stations
    ]

    dim_shift = [
        {
            "shift_id": sh["shift_id"],
            "shift_name": sh["shift_name"],
            "planned_time_min": f"{float(sh['planned_time_min']):.2f}",
            "target_demand_units": int(sh["target_demand_units"]),
        }
        for sh in shifts
    ]

    dim_loss_reason = [
        {
            "reason_id": lr["reason_id"],
            "reason_name": lr["reason_name"],
            "loss_category": lr["loss_category"],
            "primary_station_id": lr["primary_station_id"],
            "pdca_countermeasure": lr["pdca_countermeasure"],
        }
        for lr in loss_reasons
    ]

    # 2. Build reconciled fact tables
    fact_station_cycle: list[dict[str, Any]] = []
    fact_shift_oee: list[dict[str, Any]] = []
    fact_loss_events: list[dict[str, Any]] = []

    cycle_counter = 1
    oee_counter = 1
    event_counter = 1

    for d_row in dim_date:
        date_key = d_row["date_key"]
        week_num = int(d_row["week_num"])
        is_post = d_row["pdca_phase"] == "Post-PDCA"
        phase_key = "post_pdca_min" if is_post else "pre_pdca_min"
        # Mild learning-curve stabilization during Post-PDCA weeks (W05 -> W08)
        stabilization_factor = (
            1.0 - 0.012 * (week_num - pre_pdca_weeks - 1) if is_post else 1.0
        )

        for sh in shifts:
            shift_id = sh["shift_id"]
            planned_time = float(sh["planned_time_min"])
            target_units = int(sh["target_demand_units"])
            shift_factor = float(sh["shift_variability_factor"])

            # Simulate station cycle time components for this shift
            station_records: list[dict[str, Any]] = []
            for st in stations:
                base = st[phase_key]
                va_min = _clamp_positive(
                    base["va_work"] * rng.gauss(1.0, 0.025), minimum=5.0
                )
                log_min = _clamp_positive(
                    base["logistics_wait"]
                    * shift_factor
                    * stabilization_factor
                    * rng.gauss(1.0, 0.12),
                    minimum=0.3,
                )
                rew_min = _clamp_positive(
                    base["rework_downtime"]
                    * shift_factor
                    * stabilization_factor
                    * rng.gauss(1.0, 0.14),
                    minimum=0.2,
                )
                total_ct = round(va_min + log_min + rew_min, 2)
                takt_gap = round(total_ct - takt_time, 2)
                station_records.append(
                    {
                        "station_id": st["station_id"],
                        "va_work": va_min,
                        "logistics_wait": log_min,
                        "rework_downtime": rew_min,
                        "total_ct": total_ct,
                        "takt_gap": takt_gap,
                    }
                )

            # Determine bottleneck station & line balancing efficiency (LBE)
            bottleneck = max(station_records, key=lambda r: r["total_ct"])
            bottleneck_ct = bottleneck["total_ct"]
            sum_ct = sum(r["total_ct"] for r in station_records)
            lbe_pct = round((sum_ct / (len(station_records) * bottleneck_ct)) * 100.0, 2)

            # Generate reconciled downtime / loss events for this shift
            shift_events: list[dict[str, Any]] = []
            total_downtime = 0.0
            for lr in loss_reasons:
                mean_loss = float(
                    lr["post_shift_mean_min"] if is_post else lr["pre_shift_mean_min"]
                )
                # Split larger recurring delays into 1-2 discrete shift events
                num_events = 2 if (not is_post and mean_loss >= 15.0) else 1
                per_event_mean = (
                    mean_loss * shift_factor * stabilization_factor
                ) / num_events
                for _ in range(num_events):
                    dur = _clamp_positive(
                        per_event_mean * rng.gauss(1.0, 0.14), minimum=1.0
                    )
                    affected = max(1, int(round(dur / 10.0)))
                    shift_events.append(
                        {
                            "event_id": f"EVT-{event_counter:05d}",
                            "date_key": date_key,
                            "shift_id": shift_id,
                            "station_id": lr["primary_station_id"],
                            "reason_id": lr["reason_id"],
                            "duration_min": f"{dur:.2f}",
                            "affected_panels": affected,
                        }
                    )
                    total_downtime += dur
                    event_counter += 1

            total_downtime = round(total_downtime, 2)
            # Guardrail: keep run_time realistic and strictly positive
            max_allowed_dt = planned_time - 240.0
            if total_downtime > max_allowed_dt:
                scale = max_allowed_dt / total_downtime
                recomputed_dt = 0.0
                for ev in shift_events:
                    scaled = _clamp_positive(float(ev["duration_min"]) * scale, 1.0)
                    ev["duration_min"] = f"{scaled:.2f}"
                    recomputed_dt += scaled
                total_downtime = round(recomputed_dt, 2)

            fact_loss_events.extend(shift_events)
            run_time = round(planned_time - total_downtime, 2)

            # Shift throughput bounded by bottleneck pace, customer demand, and ideal speed
            bottleneck_capacity = int(math.floor(planned_time / bottleneck_ct))
            max_physical_units = int(math.floor((run_time * 0.96) / ideal_ct))
            if is_post:
                # Balanced line reliably meets customer demand (15 panels/shift)
                desired_units = target_units if rng.random() > 0.08 else target_units - 1
                total_units = min(desired_units, bottleneck_capacity, max_physical_units)
            else:
                # Bottleneck limits output below 15 panels/shift target
                total_units = min(bottleneck_capacity, target_units, max_physical_units)
            total_units = max(1, total_units)

            # First-pass quality (defect units requiring major rework/retest)
            defect_prob = float(
                quality_cfg["post_pdca_defect_rate"]
                if is_post
                else quality_cfg["pre_pdca_defect_rate"]
            )
            defect_units = sum(1 for _ in range(total_units) if rng.random() < defect_prob)
            good_units = total_units - defect_units

            fact_shift_oee.append(
                {
                    "shift_oee_id": f"OEE-{oee_counter:04d}",
                    "date_key": date_key,
                    "shift_id": shift_id,
                    "planned_time_min": f"{planned_time:.2f}",
                    "downtime_min": f"{total_downtime:.2f}",
                    "run_time_min": f"{run_time:.2f}",
                    "ideal_cycle_time_min": f"{ideal_ct:.2f}",
                    "target_units": target_units,
                    "total_units": total_units,
                    "good_units": good_units,
                    "defect_units": defect_units,
                    "bottleneck_station_id": bottleneck["station_id"],
                    "bottleneck_cycle_time_min": f"{bottleneck_ct:.2f}",
                    "line_balancing_eff_pct": f"{lbe_pct:.2f}",
                }
            )
            oee_counter += 1

            for rec in station_records:
                fact_station_cycle.append(
                    {
                        "cycle_record_id": f"CYC-{cycle_counter:05d}",
                        "date_key": date_key,
                        "shift_id": shift_id,
                        "station_id": rec["station_id"],
                        "panels_processed": total_units,
                        "va_work_min_per_panel": f"{rec['va_work']:.2f}",
                        "logistics_wait_min_per_panel": f"{rec['logistics_wait']:.2f}",
                        "rework_downtime_min_per_panel": f"{rec['rework_downtime']:.2f}",
                        "total_cycle_time_min": f"{rec['total_ct']:.2f}",
                        "takt_time_min": f"{takt_time:.2f}",
                        "takt_gap_min": f"{rec['takt_gap']:.2f}",
                    }
                )
                cycle_counter += 1

    # 3. Export CSV files
    tables: list[tuple[str, list[dict[str, Any]]]] = [
        ("dim_date.csv", dim_date),
        ("dim_station.csv", dim_station),
        ("dim_shift.csv", dim_shift),
        ("dim_loss_reason.csv", dim_loss_reason),
        ("fact_station_cycle.csv", fact_station_cycle),
        ("fact_shift_oee.csv", fact_shift_oee),
        ("fact_loss_events.csv", fact_loss_events),
    ]

    counts: dict[str, int] = {}
    for filename, rows in tables:
        fieldnames = list(rows[0].keys()) if rows else []
        _write_csv(output_dir / filename, fieldnames, rows)
        counts[filename] = len(rows)

    return counts


if __name__ == "__main__":
    row_counts = generate_datasets()
    print("Generated Star Schema CSV datasets in data/raw/:")
    for name, count in row_counts.items():
        print(f"  - {name}: {count} rows")
