"""Auditable KPI analytics engine for LV Switchgear Panel Assembly Line.

Calculates Takt Time, Yamazumi station cycle breakdowns, Line Balancing
Efficiency (LBE), shift/phase OEE (Availability x Performance x Quality),
intralogistics share, and Pareto 80/20 root-cause rankings from data/raw/ CSVs.

Usage:
    python src/kpi_calculator.py
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV file into a list of dictionaries."""
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_star_schema(data_dir: Path = DEFAULT_DATA_DIR) -> dict[str, list[dict[str, str]]]:
    """Load all 7 Star Schema CSV tables from disk."""
    filenames = [
        "dim_date",
        "dim_station",
        "dim_shift",
        "dim_loss_reason",
        "fact_station_cycle",
        "fact_shift_oee",
        "fact_loss_events",
    ]
    return {name: read_csv_rows(data_dir / f"{name}.csv") for name in filenames}


def compute_takt_time(planned_time_min: float, target_demand_units: int) -> float:
    """Compute Takt Time (min/unit) = Available Production Time / Customer Demand."""
    if target_demand_units <= 0:
        raise ValueError("target_demand_units must be positive")
    return round(planned_time_min / target_demand_units, 2)


def compute_line_balancing_efficiency(station_cycle_times: list[float]) -> float:
    """Compute Line Balancing Efficiency (%) = sum(CT_i) / (N * max(CT_i)) * 100."""
    if not station_cycle_times:
        raise ValueError("station_cycle_times cannot be empty")
    bottleneck = max(station_cycle_times)
    if bottleneck <= 0:
        raise ValueError("bottleneck cycle time must be positive")
    return round((sum(station_cycle_times) / (len(station_cycle_times) * bottleneck)) * 100.0, 2)


def compute_station_yamazumi(
    tables: dict[str, list[dict[str, str]]],
    phase: str,
) -> list[dict[str, Any]]:
    """Aggregate average VA, Logistics Wait, Rework, and Total CT per station for a PDCA phase."""
    date_to_phase = {r["date_key"]: r["pdca_phase"] for r in tables["dim_date"]}
    stations = sorted(tables["dim_station"], key=lambda s: int(s["station_order"]))

    buckets: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tables["fact_station_cycle"]:
        if date_to_phase[row["date_key"]] == phase:
            buckets[row["station_id"]].append(row)

    results: list[dict[str, Any]] = []
    for st in stations:
        sid = st["station_id"]
        rows = buckets[sid]
        n = len(rows)
        if n == 0:
            continue
        avg_va = round(sum(float(r["va_work_min_per_panel"]) for r in rows) / n, 2)
        avg_log = round(sum(float(r["logistics_wait_min_per_panel"]) for r in rows) / n, 2)
        avg_rew = round(sum(float(r["rework_downtime_min_per_panel"]) for r in rows) / n, 2)
        avg_total = round(sum(float(r["total_cycle_time_min"]) for r in rows) / n, 2)
        takt = float(st["takt_time_min"])
        results.append(
            {
                "station_id": sid,
                "station_name": st["station_name"],
                "station_order": int(st["station_order"]),
                "avg_va_min": avg_va,
                "avg_logistics_wait_min": avg_log,
                "avg_rework_min": avg_rew,
                "avg_total_ct_min": avg_total,
                "takt_time_min": takt,
                "takt_gap_min": round(avg_total - takt, 2),
            }
        )
    return results


def compute_phase_oee_summary(
    tables: dict[str, list[dict[str, str]]],
    phase: str,
) -> dict[str, Any]:
    """Compute aggregated OEE, output attainment, Takt adherence, and LBE for a PDCA phase."""
    date_to_phase = {r["date_key"]: r["pdca_phase"] for r in tables["dim_date"]}
    oee_rows = [
        r for r in tables["fact_shift_oee"] if date_to_phase[r["date_key"]] == phase
    ]
    yamazumi = compute_station_yamazumi(tables, phase)
    takt_time = float(tables["dim_station"][0]["takt_time_min"])

    planned_sum = sum(float(r["planned_time_min"]) for r in oee_rows)
    downtime_sum = sum(float(r["downtime_min"]) for r in oee_rows)
    run_sum = sum(float(r["run_time_min"]) for r in oee_rows)
    ideal_run_sum = sum(
        float(r["ideal_cycle_time_min"]) * int(r["total_units"]) for r in oee_rows
    )
    target_sum = sum(int(r["target_units"]) for r in oee_rows)
    total_units_sum = sum(int(r["total_units"]) for r in oee_rows)
    good_units_sum = sum(int(r["good_units"]) for r in oee_rows)

    availability = run_sum / planned_sum
    performance = ideal_run_sum / run_sum
    quality = good_units_sum / total_units_sum
    oee = availability * performance * quality

    bottleneck_row = max(yamazumi, key=lambda x: x["avg_total_ct_min"])
    lbe_pct = compute_line_balancing_efficiency([x["avg_total_ct_min"] for x in yamazumi])
    takt_adherent_shifts = sum(
        1 for r in oee_rows if float(r["bottleneck_cycle_time_min"]) <= takt_time
    )

    return {
        "phase": phase,
        "shifts_count": len(oee_rows),
        "takt_time_min": takt_time,
        "bottleneck_station_id": bottleneck_row["station_id"],
        "bottleneck_avg_ct_min": bottleneck_row["avg_total_ct_min"],
        "line_balancing_eff_pct": lbe_pct,
        "takt_adherence_pct": round((takt_adherent_shifts / len(oee_rows)) * 100.0, 2),
        "avg_units_per_shift": round(total_units_sum / len(oee_rows), 2),
        "target_units_per_shift": round(target_sum / len(oee_rows), 2),
        "output_attainment_pct": round((total_units_sum / target_sum) * 100.0, 2),
        "total_downtime_min": round(downtime_sum, 2),
        "avg_downtime_min_per_shift": round(downtime_sum / len(oee_rows), 2),
        "availability_pct": round(availability * 100.0, 2),
        "performance_pct": round(performance * 100.0, 2),
        "quality_pct": round(quality * 100.0, 2),
        "oee_pct": round(oee * 100.0, 2),
    }


def compute_pareto_losses(
    tables: dict[str, list[dict[str, str]]],
    phase: str,
) -> list[dict[str, Any]]:
    """Rank downtime / intralogistics loss reasons with Pareto 80/20 cumulative percentages."""
    date_to_phase = {r["date_key"]: r["pdca_phase"] for r in tables["dim_date"]}
    reason_meta = {r["reason_id"]: r for r in tables["dim_loss_reason"]}

    totals: dict[str, float] = defaultdict(float)
    event_counts: dict[str, int] = defaultdict(int)
    for ev in tables["fact_loss_events"]:
        if date_to_phase[ev["date_key"]] == phase:
            rid = ev["reason_id"]
            totals[rid] += float(ev["duration_min"])
            event_counts[rid] += 1

    grand_total = sum(totals.values())
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)

    pareto: list[dict[str, Any]] = []
    running_total = 0.0
    for rank_idx, (rid, dur) in enumerate(ranked, start=1):
        running_total += dur
        meta = reason_meta[rid]
        pareto.append(
            {
                "rank": rank_idx,
                "reason_id": rid,
                "reason_name": meta["reason_name"],
                "loss_category": meta["loss_category"],
                "event_count": event_counts[rid],
                "total_duration_min": round(dur, 2),
                "share_pct": round((dur / grand_total) * 100.0, 2),
                "cumulative_pct": round((running_total / grand_total) * 100.0, 2),
            }
        )
    return pareto


def print_executive_report(data_dir: Path = DEFAULT_DATA_DIR) -> None:
    """Print an auditable summary of Pre-PDCA vs Post-PDCA KPIs."""
    tables = load_star_schema(data_dir)
    pre = compute_phase_oee_summary(tables, "Pre-PDCA")
    post = compute_phase_oee_summary(tables, "Post-PDCA")

    print("=" * 78)
    print("LV SWITCHGEAR PANEL ASSEMBLY LINE — VERIFIED PDCA KPI SUMMARY")
    print("=" * 78)
    print(f"{'Metric':<36} {'Pre-PDCA':>12} {'Post-PDCA':>12} {'Delta':>14}")
    print("-" * 78)
    rows = [
        ("Takt Time (min/panel)", f"{pre['takt_time_min']:.2f}", f"{post['takt_time_min']:.2f}", "0.00"),
        (
            "Bottleneck Cycle Time (min)",
            f"{pre['bottleneck_avg_ct_min']:.2f}",
            f"{post['bottleneck_avg_ct_min']:.2f}",
            f"{post['bottleneck_avg_ct_min'] - pre['bottleneck_avg_ct_min']:+.2f} min",
        ),
        (
            "Line Balancing Efficiency (%)",
            f"{pre['line_balancing_eff_pct']:.2f}%",
            f"{post['line_balancing_eff_pct']:.2f}%",
            f"{post['line_balancing_eff_pct'] - pre['line_balancing_eff_pct']:+.2f} pp",
        ),
        (
            "Shift Takt Adherence (%)",
            f"{pre['takt_adherence_pct']:.2f}%",
            f"{post['takt_adherence_pct']:.2f}%",
            f"{post['takt_adherence_pct'] - pre['takt_adherence_pct']:+.2f} pp",
        ),
        (
            "Avg Output (panels/shift)",
            f"{pre['avg_units_per_shift']:.2f}",
            f"{post['avg_units_per_shift']:.2f}",
            f"{post['avg_units_per_shift'] - pre['avg_units_per_shift']:+.2f}",
        ),
        (
            "Target Attainment (vs 15)",
            f"{pre['output_attainment_pct']:.2f}%",
            f"{post['output_attainment_pct']:.2f}%",
            f"{post['output_attainment_pct'] - pre['output_attainment_pct']:+.2f} pp",
        ),
        (
            "Avg Downtime (min/shift)",
            f"{pre['avg_downtime_min_per_shift']:.2f}",
            f"{post['avg_downtime_min_per_shift']:.2f}",
            f"{((post['total_downtime_min'] - pre['total_downtime_min']) / pre['total_downtime_min']) * 100:+.1f}%",
        ),
        (
            "Availability (%)",
            f"{pre['availability_pct']:.2f}%",
            f"{post['availability_pct']:.2f}%",
            f"{post['availability_pct'] - pre['availability_pct']:+.2f} pp",
        ),
        (
            "Performance (%)",
            f"{pre['performance_pct']:.2f}%",
            f"{post['performance_pct']:.2f}%",
            f"{post['performance_pct'] - pre['performance_pct']:+.2f} pp",
        ),
        (
            "Quality (%)",
            f"{pre['quality_pct']:.2f}%",
            f"{post['quality_pct']:.2f}%",
            f"{post['quality_pct'] - pre['quality_pct']:+.2f} pp",
        ),
        (
            "Overall OEE (%)",
            f"{pre['oee_pct']:.2f}%",
            f"{post['oee_pct']:.2f}%",
            f"{post['oee_pct'] - pre['oee_pct']:+.2f} pp",
        ),
    ]
    for label, v_pre, v_post, delta in rows:
        print(f"{label:<36} {v_pre:>12} {v_post:>12} {delta:>14}")

    print("\n--- YAMAZUMI BREAKDOWN (AVG MIN/PANEL) ---")
    for phase in ("Pre-PDCA", "Post-PDCA"):
        print(f"\nPhase: {phase}")
        print(f"{'Station':<36} {'VA':>7} {'LogWait':>8} {'Rework':>8} {'Total':>8} {'vs Takt':>8}")
        for st in compute_station_yamazumi(tables, phase):
            label = f"{st['station_id']} {st['station_name']}"
            print(
                f"{label:<36} {st['avg_va_min']:>7.2f} {st['avg_logistics_wait_min']:>8.2f} "
                f"{st['avg_rework_min']:>8.2f} {st['avg_total_ct_min']:>8.2f} {st['takt_gap_min']:>+8.2f}"
            )

    print("\n--- PRE-PDCA PARETO 80/20 LOSS RANKING ---")
    print(f"{'Rank':<5} {'ID':<8} {'Category':<18} {'Minutes':>9} {'Share':>8} {'Cumul.':>8}")
    for item in compute_pareto_losses(tables, "Pre-PDCA"):
        print(
            f"{item['rank']:<5} {item['reason_id']:<8} {item['loss_category']:<18} "
            f"{item['total_duration_min']:>9.2f} {item['share_pct']:>7.2f}% {item['cumulative_pct']:>7.2f}%"
        )


if __name__ == "__main__":
    print_executive_report()
