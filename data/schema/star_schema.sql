-- =============================================================================
-- Star Schema DDL: LV Switchgear Panel Assembly Line Operational Analytics
-- Scope: Takt Time Line Balancing, Intralogistics Pareto, OEE & PDCA Impact
-- Compatible with: PostgreSQL 14+ / SQLite 3 / Power BI Star Schema Modeling
-- =============================================================================

-- -----------------------------------------------------------------------------
-- DIMENSION TABLES (4)
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_date (
    date_key        DATE PRIMARY KEY,
    week_num        INTEGER NOT NULL CHECK (week_num >= 1),
    week_label      VARCHAR(10) NOT NULL,
    month_name      VARCHAR(20) NOT NULL,
    day_name        VARCHAR(15) NOT NULL,
    pdca_phase      VARCHAR(20) NOT NULL CHECK (pdca_phase IN ('Pre-PDCA', 'Post-PDCA')),
    phase_sort      INTEGER NOT NULL CHECK (phase_sort IN (1, 2))
);

CREATE TABLE IF NOT EXISTS dim_station (
    station_id          VARCHAR(10) PRIMARY KEY,
    station_name        VARCHAR(100) NOT NULL,
    station_order       INTEGER NOT NULL UNIQUE,
    process_area        VARCHAR(50) NOT NULL,
    takt_time_min       NUMERIC(6,2) NOT NULL CHECK (takt_time_min > 0),
    operators_assigned  INTEGER NOT NULL CHECK (operators_assigned > 0)
);

CREATE TABLE IF NOT EXISTS dim_shift (
    shift_id            VARCHAR(10) PRIMARY KEY,
    shift_name          VARCHAR(50) NOT NULL,
    planned_time_min    NUMERIC(6,2) NOT NULL CHECK (planned_time_min > 0),
    target_demand_units INTEGER NOT NULL CHECK (target_demand_units > 0)
);

CREATE TABLE IF NOT EXISTS dim_loss_reason (
    reason_id           VARCHAR(15) PRIMARY KEY,
    reason_name         VARCHAR(120) NOT NULL,
    loss_category       VARCHAR(50) NOT NULL,
    primary_station_id  VARCHAR(10) NOT NULL REFERENCES dim_station(station_id),
    pdca_countermeasure VARCHAR(200) NOT NULL
);

-- -----------------------------------------------------------------------------
-- FACT TABLES (3)
-- -----------------------------------------------------------------------------

-- Grain: 1 row per working date x shift x assembly station (400 rows / 8 weeks)
-- Powers Page 1: Yamazumi Stacked Column Chart & Takt Time Line Balancing
CREATE TABLE IF NOT EXISTS fact_station_cycle (
    cycle_record_id               VARCHAR(30) PRIMARY KEY,
    date_key                      DATE NOT NULL REFERENCES dim_date(date_key),
    shift_id                      VARCHAR(10) NOT NULL REFERENCES dim_shift(shift_id),
    station_id                    VARCHAR(10) NOT NULL REFERENCES dim_station(station_id),
    panels_processed              INTEGER NOT NULL CHECK (panels_processed >= 0),
    va_work_min_per_panel         NUMERIC(6,2) NOT NULL CHECK (va_work_min_per_panel >= 0),
    logistics_wait_min_per_panel  NUMERIC(6,2) NOT NULL CHECK (logistics_wait_min_per_panel >= 0),
    rework_downtime_min_per_panel NUMERIC(6,2) NOT NULL CHECK (rework_downtime_min_per_panel >= 0),
    total_cycle_time_min          NUMERIC(6,2) NOT NULL CHECK (total_cycle_time_min > 0),
    takt_time_min                 NUMERIC(6,2) NOT NULL CHECK (takt_time_min > 0),
    takt_gap_min                  NUMERIC(6,2) NOT NULL
);

-- Grain: 1 row per working date x shift (80 rows / 8 weeks)
-- Powers Page 1 KPI Cards & Page 2 Weekly PDCA OEE / Output Trend
CREATE TABLE IF NOT EXISTS fact_shift_oee (
    shift_oee_id              VARCHAR(30) PRIMARY KEY,
    date_key                  DATE NOT NULL REFERENCES dim_date(date_key),
    shift_id                  VARCHAR(10) NOT NULL REFERENCES dim_shift(shift_id),
    planned_time_min          NUMERIC(6,2) NOT NULL CHECK (planned_time_min > 0),
    downtime_min              NUMERIC(6,2) NOT NULL CHECK (downtime_min >= 0),
    run_time_min              NUMERIC(6,2) NOT NULL CHECK (run_time_min >= 0 AND run_time_min <= planned_time_min),
    ideal_cycle_time_min      NUMERIC(6,2) NOT NULL CHECK (ideal_cycle_time_min > 0),
    target_units              INTEGER NOT NULL CHECK (target_units > 0),
    total_units               INTEGER NOT NULL CHECK (total_units >= 0),
    good_units                INTEGER NOT NULL CHECK (good_units >= 0 AND good_units <= total_units),
    defect_units              INTEGER NOT NULL CHECK (defect_units >= 0),
    bottleneck_station_id     VARCHAR(10) NOT NULL REFERENCES dim_station(station_id),
    bottleneck_cycle_time_min NUMERIC(6,2) NOT NULL CHECK (bottleneck_cycle_time_min > 0),
    line_balancing_eff_pct    NUMERIC(5,2) NOT NULL CHECK (line_balancing_eff_pct > 0 AND line_balancing_eff_pct <= 100)
);

-- Grain: 1 row per logged non-value-added / downtime / logistics waiting event
-- Powers Page 2: Intralogistics & Quality Root-Cause Pareto (80/20) Chart
CREATE TABLE IF NOT EXISTS fact_loss_events (
    event_id        VARCHAR(30) PRIMARY KEY,
    date_key        DATE NOT NULL REFERENCES dim_date(date_key),
    shift_id        VARCHAR(10) NOT NULL REFERENCES dim_shift(shift_id),
    station_id      VARCHAR(10) NOT NULL REFERENCES dim_station(station_id),
    reason_id       VARCHAR(15) NOT NULL REFERENCES dim_loss_reason(reason_id),
    duration_min    NUMERIC(6,2) NOT NULL CHECK (duration_min > 0),
    affected_panels INTEGER NOT NULL CHECK (affected_panels >= 1)
);

-- -----------------------------------------------------------------------------
-- ANALYTICAL INDEXES
-- -----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_cycle_date_station ON fact_station_cycle(date_key, station_id);
CREATE INDEX IF NOT EXISTS idx_oee_date_shift ON fact_shift_oee(date_key, shift_id);
CREATE INDEX IF NOT EXISTS idx_loss_date_reason ON fact_loss_events(date_key, reason_id);
