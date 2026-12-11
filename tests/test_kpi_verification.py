"""Automated verification suite for Star Schema integrity and Lean/PDCA KPIs.

Run via:
    .venv\\Scripts\\pytest -v
    # or without third-party packages:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

from src.generate_panel_line_data import generate_datasets
from src.kpi_calculator import (
    compute_line_balancing_efficiency,
    compute_pareto_losses,
    compute_phase_oee_summary,
    compute_station_yamazumi,
    compute_takt_time,
    load_star_schema,
)


class TestManufacturingKPIVerification(unittest.TestCase):
    """Verify data reconciliation, OEE bounds, Yamazumi Takt logic, and PDCA impact."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tables = load_star_schema()

    def test_unit_formulas(self) -> None:
        self.assertEqual(compute_takt_time(450.0, 15), 30.0)
        # 5 balanced stations of 25 min -> 100% LBE
        self.assertEqual(compute_line_balancing_efficiency([25.0] * 5), 100.0)
        # Unbalanced example: sum=129, bottleneck=36, N=5 -> 71.67%
        self.assertAlmostEqual(
            compute_line_balancing_efficiency([25.0, 21.0, 36.0, 25.0, 22.0]),
            71.67,
            places=2,
        )

    def test_table_row_counts(self) -> None:
        self.assertEqual(len(self.tables["dim_date"]), 40)  # 8 weeks x 5 workdays
        self.assertEqual(len(self.tables["dim_station"]), 5)
        self.assertEqual(len(self.tables["dim_shift"]), 2)
        self.assertEqual(len(self.tables["dim_loss_reason"]), 6)
        self.assertEqual(len(self.tables["fact_shift_oee"]), 80)  # 40 days x 2 shifts
        self.assertEqual(len(self.tables["fact_station_cycle"]), 400)  # 80 shifts x 5 stations
        self.assertGreater(len(self.tables["fact_loss_events"]), 500)

    def test_star_schema_referential_integrity(self) -> None:
        date_keys = {r["date_key"] for r in self.tables["dim_date"]}
        shift_keys = {r["shift_id"] for r in self.tables["dim_shift"]}
        station_keys = {r["station_id"] for r in self.tables["dim_station"]}
        reason_keys = {r["reason_id"] for r in self.tables["dim_loss_reason"]}

        for row in self.tables["fact_station_cycle"]:
            self.assertIn(row["date_key"], date_keys)
            self.assertIn(row["shift_id"], shift_keys)
            self.assertIn(row["station_id"], station_keys)

        for row in self.tables["fact_shift_oee"]:
            self.assertIn(row["date_key"], date_keys)
            self.assertIn(row["shift_id"], shift_keys)
            self.assertIn(row["bottleneck_station_id"], station_keys)

        for row in self.tables["fact_loss_events"]:
            self.assertIn(row["date_key"], date_keys)
            self.assertIn(row["shift_id"], shift_keys)
            self.assertIn(row["station_id"], station_keys)
            self.assertIn(row["reason_id"], reason_keys)

    def test_station_cycle_component_summation(self) -> None:
        for row in self.tables["fact_station_cycle"]:
            va = float(row["va_work_min_per_panel"])
            log_w = float(row["logistics_wait_min_per_panel"])
            rew = float(row["rework_downtime_min_per_panel"])
            total = float(row["total_cycle_time_min"])
            takt = float(row["takt_time_min"])
            gap = float(row["takt_gap_min"])

            self.assertAlmostEqual(va + log_w + rew, total, places=2)
            self.assertAlmostEqual(total - takt, gap, places=2)

    def test_shift_downtime_reconciles_with_loss_events(self) -> None:
        event_sum_by_shift: dict[tuple[str, str], float] = defaultdict(float)
        for ev in self.tables["fact_loss_events"]:
            key = (ev["date_key"], ev["shift_id"])
            event_sum_by_shift[key] += float(ev["duration_min"])

        for row in self.tables["fact_shift_oee"]:
            key = (row["date_key"], row["shift_id"])
            planned = float(row["planned_time_min"])
            downtime = float(row["downtime_min"])
            run_time = float(row["run_time_min"])

            self.assertAlmostEqual(event_sum_by_shift[key], downtime, places=1)
            self.assertAlmostEqual(planned - downtime, run_time, places=2)

    def test_shift_oee_physical_bounds(self) -> None:
        for row in self.tables["fact_shift_oee"]:
            planned = float(row["planned_time_min"])
            run_time = float(row["run_time_min"])
            ideal_ct = float(row["ideal_cycle_time_min"])
            total_u = int(row["total_units"])
            good_u = int(row["good_units"])
            defect_u = int(row["defect_units"])

            self.assertEqual(good_u + defect_u, total_u)
            availability = run_time / planned
            performance = (ideal_ct * total_u) / run_time
            quality = good_u / total_u
            oee = availability * performance * quality

            for metric in (availability, performance, quality, oee):
                self.assertGreater(metric, 0.0)
                self.assertLessEqual(metric, 1.0)

    def test_pdca_takt_balancing_and_oee_improvements(self) -> None:
        pre = compute_phase_oee_summary(self.tables, "Pre-PDCA")
        post = compute_phase_oee_summary(self.tables, "Post-PDCA")

        # Baseline bottleneck is ST-03 exceeding 30 min Takt Time
        self.assertEqual(pre["bottleneck_station_id"], "ST-03")
        self.assertGreater(pre["bottleneck_avg_ct_min"], 30.0)

        # Post-PDCA: every station average is safely below 30 min Takt Time
        post_stations = compute_station_yamazumi(self.tables, "Post-PDCA")
        for st in post_stations:
            self.assertLess(st["avg_total_ct_min"], 30.0)

        # Meaningful, realistic PDCA gains
        self.assertGreater(post["line_balancing_eff_pct"] - pre["line_balancing_eff_pct"], 10.0)
        self.assertGreaterEqual(post["takt_adherence_pct"], 95.0)
        self.assertGreater(post["oee_pct"] - pre["oee_pct"], 12.0)
        self.assertLess(post["total_downtime_min"], pre["total_downtime_min"] * 0.5)

    def test_pareto_intralogistics_dominance(self) -> None:
        pareto_pre = compute_pareto_losses(self.tables, "Pre-PDCA")
        self.assertEqual(pareto_pre[0]["reason_id"], "LOG-01")
        self.assertAlmostEqual(pareto_pre[-1]["cumulative_pct"], 100.0, places=1)

        intralogistics_share = sum(
            item["share_pct"]
            for item in pareto_pre
            if item["loss_category"] == "Intralogistics"
        )
        self.assertGreater(intralogistics_share, 50.0)

    def test_generator_determinism(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            generate_datasets(output_dir=tmp_path)
            reloaded = load_star_schema(tmp_path)
            self.assertEqual(
                compute_phase_oee_summary(reloaded, "Pre-PDCA"),
                compute_phase_oee_summary(self.tables, "Pre-PDCA"),
            )
            self.assertEqual(
                compute_phase_oee_summary(reloaded, "Post-PDCA"),
                compute_phase_oee_summary(self.tables, "Post-PDCA"),
            )


if __name__ == "__main__":
    unittest.main()
