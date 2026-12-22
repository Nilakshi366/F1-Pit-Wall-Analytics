
USE f1_pit_wall_analytics;

-- ============================================================
-- F1 PIT WALL ANALYTICS
-- SQL ANALYTICS VIEWS
-- ============================================================


-- ============================================================
-- 1. DRIVER RACE RESULTS
-- ============================================================

CREATE OR REPLACE VIEW v_driver_race_results AS
SELECT
    sr.meeting_key,
    m.meeting_name,
    sr.session_key,
    s.session_name,
    sr.driver_number,
    d.full_name AS driver_name,
    d.team_name,
    sr.position,
    sr.number_of_laps,
    sr.dnf,
    sr.dns,
    sr.dsq,
    sr.duration,
    sr.gap_to_leader

FROM session_results sr

LEFT JOIN meetings m
    ON sr.meeting_key = m.meeting_key

LEFT JOIN sessions s
    ON sr.session_key = s.session_key

LEFT JOIN drivers d
    ON sr.session_key = d.session_key
    AND sr.driver_number = d.driver_number;


-- ============================================================
-- 2. DRIVER LAP PERFORMANCE
-- Quality-filtered lap analysis
-- ============================================================

CREATE OR REPLACE VIEW v_lap_performance AS
SELECT
    l.meeting_key,
    m.meeting_name,
    l.session_key,
    s.session_name,
    l.driver_number,
    d.full_name AS driver_name,
    d.team_name,

    COUNT(*) AS valid_laps,

    ROUND(AVG(l.lap_duration), 3)
        AS average_lap_time,

    ROUND(MIN(l.lap_duration), 3)
        AS fastest_lap,

    ROUND(MAX(l.lap_duration), 3)
        AS slowest_lap

FROM laps l

LEFT JOIN meetings m
    ON l.meeting_key = m.meeting_key

LEFT JOIN sessions s
    ON l.session_key = s.session_key

LEFT JOIN drivers d
    ON l.session_key = d.session_key
    AND l.driver_number = d.driver_number

WHERE l.lap_duration IS NOT NULL
  AND l.lap_duration > 0

  -- Exclude pit-out laps from normal pace analysis
  AND (l.is_pit_out_lap = 0 OR l.is_pit_out_lap IS NULL)

  -- Exclude extreme-duration anomalies
  AND l.lap_duration <= 300

  -- Validate sector consistency for unusually long laps
  AND (
      l.lap_duration <= 180

      OR (
          l.duration_sector_1 IS NOT NULL
          AND l.duration_sector_2 IS NOT NULL
          AND l.duration_sector_3 IS NOT NULL

          AND ABS(
              l.lap_duration -
              (
                  l.duration_sector_1
                  + l.duration_sector_2
                  + l.duration_sector_3
              )
          ) <= 5
      )
  )

GROUP BY
    l.meeting_key,
    m.meeting_name,
    l.session_key,
    s.session_name,
    l.driver_number,
    d.full_name,
    d.team_name;


-- ============================================================
-- 3. PIT STOP STRATEGY
-- ============================================================

CREATE OR REPLACE VIEW v_pit_stop_summary AS
SELECT
    p.meeting_key,
    m.meeting_name,
    p.session_key,
    s.session_name,
    p.driver_number,
    d.full_name AS driver_name,
    d.team_name,

    COUNT(*) AS total_pit_stops,

    ROUND(AVG(p.stop_duration), 3)
        AS average_pit_stop_duration,

    ROUND(MIN(p.stop_duration), 3)
        AS fastest_pit_stop,

    ROUND(MAX(p.stop_duration), 3)
        AS slowest_pit_stop

FROM pit_stops p

LEFT JOIN meetings m
    ON p.meeting_key = m.meeting_key

LEFT JOIN sessions s
    ON p.session_key = s.session_key

LEFT JOIN drivers d
    ON p.session_key = d.session_key
    AND p.driver_number = d.driver_number

GROUP BY
    p.meeting_key,
    m.meeting_name,
    p.session_key,
    s.session_name,
    p.driver_number,
    d.full_name,
    d.team_name;


-- ============================================================
-- 4. TYRE STRATEGY
-- ============================================================

CREATE OR REPLACE VIEW v_tyre_strategy AS
SELECT
    st.meeting_key,
    m.meeting_name,
    st.session_key,
    s.session_name,
    st.driver_number,
    d.full_name AS driver_name,
    d.team_name,

    st.stint_number,
    st.compound,
    st.tyre_age_at_start,
    st.lap_start,
    st.lap_end,

    CASE
        WHEN st.lap_start IS NOT NULL
         AND st.lap_end IS NOT NULL
        THEN st.lap_end - st.lap_start + 1
        ELSE NULL
    END AS stint_laps

FROM stints st

LEFT JOIN meetings m
    ON st.meeting_key = m.meeting_key

LEFT JOIN sessions s
    ON st.session_key = s.session_key

LEFT JOIN drivers d
    ON st.session_key = d.session_key
    AND st.driver_number = d.driver_number;


-- ============================================================
-- 5. TELEMETRY SUMMARY
-- Note: Telemetry currently covers one race session only.
-- ============================================================

CREATE OR REPLACE VIEW v_telemetry_summary AS
SELECT
    c.meeting_key,
    m.meeting_name,
    c.session_key,
    s.session_name,
    c.driver_number,
    d.full_name AS driver_name,
    d.team_name,

    COUNT(*) AS telemetry_records,

    ROUND(AVG(c.speed), 2)
        AS average_speed,

    ROUND(MAX(c.speed), 2)
        AS maximum_speed,

    ROUND(AVG(c.rpm), 2)
        AS average_rpm,

    MAX(c.rpm)
        AS maximum_rpm,

    ROUND(AVG(c.throttle), 2)
        AS average_throttle,

    ROUND(AVG(c.brake), 2)
        AS average_brake

FROM car_data c

LEFT JOIN meetings m
    ON c.meeting_key = m.meeting_key

LEFT JOIN sessions s
    ON c.session_key = s.session_key

LEFT JOIN drivers d
    ON c.session_key = d.session_key
    AND c.driver_number = d.driver_number

GROUP BY
    c.meeting_key,
    m.meeting_name,
    c.session_key,
    s.session_name,
    c.driver_number,
    d.full_name,
    d.team_name;


-- ============================================================
-- END OF ANALYTICS VIEWS
-- ============================================================
