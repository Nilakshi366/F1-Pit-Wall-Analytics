"""
F1 PIT WALL ANALYTICS
Complete Exploratory Data Analysis (EDA)

Analyses:
1. Driver race performance
2. Lap performance and consistency
3. Pit stop performance
4. Tyre strategy
5. Car telemetry

Outputs:
- CSV analytical reports
- PNG visualizations
- Markdown EDA report
"""

import json
import warnings
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"
IMAGE_DIR = REPORT_DIR / "images"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.figsize": (12, 6),
    "figure.dpi": 120,
    "axes.titlesize": 15,
    "axes.labelsize": 11,
    "font.size": 10,
    "axes.grid": True,
    "grid.alpha": 0.25,
})

print("=" * 65)
print("F1 PIT WALL ANALYTICS - EXPLORATORY DATA ANALYSIS")
print("=" * 65)


# ============================================================
# 2. DATA LOADING
# ============================================================

def load_json(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    with open(path, "r", encoding="utf-8") as file:
        records = json.load(file)

    df = pd.DataFrame(records)

    print(f"Loaded {filename}: {len(df):,} records")

    return df


meetings = load_json("meetings_2025.json")
sessions = load_json("sessions_2025.json")
drivers = load_json("drivers_2025.json")
laps = load_json("laps_2025.json")
pit_stops = load_json("pit_stops_2025.json")
stints = load_json("stints_2025.json")
session_results = load_json("session_results_2025.json")

telemetry_path = DATA_DIR / "car_data_2025_analysis_ready.csv"

if not telemetry_path.exists():
    raise FileNotFoundError(
        f"Telemetry dataset not found: {telemetry_path}"
    )

telemetry = pd.read_csv(telemetry_path)

print(
    f"Loaded cleaned telemetry: "
    f"{len(telemetry):,} records"
)


# ============================================================
# 3. COMMON DATA PREPARATION
# ============================================================

def numeric(df, columns):
    for column in columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


def add_session_details(df):
    session_lookup = sessions[
        ["session_key", "session_name", "session_type"]
    ].drop_duplicates("session_key")

    result = df.merge(
        session_lookup,
        on="session_key",
        how="left"
    )

    meeting_lookup = meetings[
        ["meeting_key", "meeting_name"]
    ].drop_duplicates("meeting_key")

    result = result.merge(
        meeting_lookup,
        on="meeting_key",
        how="left"
    )

    return result


def add_driver_details(df):
    driver_lookup = drivers[
        [
            "session_key",
            "driver_number",
            "full_name",
            "team_name"
        ]
    ].drop_duplicates(
        subset=["session_key", "driver_number"]
    )

    return df.merge(
        driver_lookup,
        on=["session_key", "driver_number"],
        how="left"
    )


def keep_race_sessions(df):
    if "session_type" not in df.columns:
        return df

    race_mask = (
        df["session_type"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("race")
    )

    if race_mask.any():
        return df.loc[race_mask].copy()

    print(
        "WARNING: No Race session records found. "
        "Using all available sessions."
    )

    return df


# ============================================================
# 4. DRIVER RACE PERFORMANCE
# ============================================================

print("\n[1/5] DRIVER PERFORMANCE ANALYSIS")

results = add_session_details(session_results)
results = add_driver_details(results)
results = keep_race_sessions(results)

results = numeric(
    results,
    ["position", "number_of_laps"]
)

driver_performance = (
    results.dropna(subset=["position"])
    .groupby(
        ["driver_number", "full_name", "team_name"],
        dropna=False
    )
    .agg(
        races_or_sessions=("position", "count"),
        average_position=("position", "mean"),
        best_position=("position", "min"),
        total_laps=("number_of_laps", "sum"),
        podiums=(
            "position",
            lambda values: (values <= 3).sum()
        )
    )
    .reset_index()
)

driver_performance["average_position"] = (
    driver_performance["average_position"].round(2)
)

driver_performance = driver_performance.sort_values(
    ["average_position", "podiums"],
    ascending=[True, False]
)

driver_performance.to_csv(
    REPORT_DIR / "driver_performance.csv",
    index=False
)

if not driver_performance.empty:
    chart = driver_performance.dropna(
        subset=["full_name"]
    ).head(15).sort_values("average_position")

    if not chart.empty:
        plt.figure()
        plt.barh(
            chart["full_name"],
            chart["average_position"]
        )
        plt.xlabel("Average finishing position")
        plt.ylabel("Driver")
        plt.title("Top 15 Drivers by Average Race Position")
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(
            IMAGE_DIR / "driver_performance.png"
        )
        plt.close()


# ============================================================
# 5. LAP PERFORMANCE AND CONSISTENCY
# ============================================================

print("\n[2/5] LAP PERFORMANCE ANALYSIS")

laps = add_session_details(laps)
laps = add_driver_details(laps)
laps = keep_race_sessions(laps)

laps = numeric(
    laps,
    [
        "lap_duration",
        "duration_sector_1",
        "duration_sector_2",
        "duration_sector_3",
    ]
)

pit_out = (
    laps["is_pit_out_lap"]
    .astype(str)
    .str.strip()
    .str.lower()
)

not_pit_out = pit_out.isin(
    ["false", "0", "none", "nan", ""]
)

valid_laps = laps[
    laps["lap_duration"].notna()
    & (laps["lap_duration"] > 0)
    & (laps["lap_duration"] <= 300)
    & not_pit_out
].copy()

sector_sum = (
    valid_laps["duration_sector_1"]
    + valid_laps["duration_sector_2"]
    + valid_laps["duration_sector_3"]
)

sector_check = (
    valid_laps["duration_sector_1"].notna()
    & valid_laps["duration_sector_2"].notna()
    & valid_laps["duration_sector_3"].notna()
    & (
        (
            valid_laps["lap_duration"] - sector_sum
        ).abs() <= 5
    )
)

valid_laps = valid_laps[
    (valid_laps["lap_duration"] <= 180)
    | sector_check
].copy()

lap_performance = (
    valid_laps.groupby(
        ["driver_number", "full_name", "team_name"],
        dropna=False
    )
    .agg(
        valid_laps=("lap_duration", "count"),
        average_lap_time=("lap_duration", "mean"),
        fastest_lap=("lap_duration", "min"),
        slowest_lap=("lap_duration", "max"),
        lap_time_std=("lap_duration", "std"),
    )
    .reset_index()
)

lap_performance = lap_performance.round(3)

lap_performance.to_csv(
    REPORT_DIR / "lap_performance.csv",
    index=False
)

if not valid_laps.empty:
    plt.figure()
    plt.hist(
        valid_laps["lap_duration"],
        bins=40
    )
    plt.xlabel("Lap duration (seconds)")
    plt.ylabel("Number of laps")
    plt.title("Distribution of Valid Lap Times")
    plt.tight_layout()
    plt.savefig(
        IMAGE_DIR / "lap_time_distribution.png"
    )
    plt.close()

if not lap_performance.empty:
    chart = lap_performance.dropna(
        subset=["full_name", "lap_time_std"]
    ).sort_values("lap_time_std").head(15)

    if not chart.empty:
        plt.figure()
        plt.barh(
            chart["full_name"],
            chart["lap_time_std"]
        )
        plt.xlabel("Lap time standard deviation (seconds)")
        plt.ylabel("Driver")
        plt.title("Driver Lap-Time Consistency")
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(
            IMAGE_DIR / "driver_consistency.png"
        )
        plt.close()


# ============================================================
# 6. PIT STOP PERFORMANCE
# ============================================================

print("\n[3/5] PIT STOP ANALYSIS")

pit_stops = add_session_details(pit_stops)
pit_stops = add_driver_details(pit_stops)
pit_stops = keep_race_sessions(pit_stops)

pit_stops = numeric(
    pit_stops,
    ["stop_duration", "pit_duration", "lane_duration"]
)

valid_pit_stops = pit_stops[
    pit_stops["stop_duration"].notna()
    & (pit_stops["stop_duration"] > 0)
].copy()

pit_performance = (
    valid_pit_stops.groupby(
        ["driver_number", "full_name", "team_name"],
        dropna=False
    )
    .agg(
        total_pit_stops=("stop_duration", "count"),
        average_stop_duration=("stop_duration", "mean"),
        fastest_stop=("stop_duration", "min"),
        slowest_stop=("stop_duration", "max"),
    )
    .reset_index()
)

pit_performance = pit_performance.round(3)

pit_performance.to_csv(
    REPORT_DIR / "pit_stop_performance.csv",
    index=False
)

if not pit_performance.empty:
    chart = pit_performance.dropna(
        subset=["full_name", "average_stop_duration"]
    ).sort_values("average_stop_duration").head(15)

    if not chart.empty:
        plt.figure()
        plt.barh(
            chart["full_name"],
            chart["average_stop_duration"]
        )
        plt.xlabel("Average stop duration (seconds)")
        plt.ylabel("Driver")
        plt.title("Average Pit Stop Duration by Driver")
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(
            IMAGE_DIR / "pit_stop_performance.png"
        )
        plt.close()


# ============================================================
# 7. TYRE STRATEGY
# ============================================================

print("\n[4/5] TYRE STRATEGY ANALYSIS")

stints = add_session_details(stints)
stints = add_driver_details(stints)
stints = keep_race_sessions(stints)

stints = numeric(
    stints,
    ["lap_start", "lap_end", "tyre_age_at_start"]
)

stints["stint_laps"] = (
    stints["lap_end"] - stints["lap_start"] + 1
)

stints.loc[
    stints["stint_laps"] <= 0,
    "stint_laps"
] = pd.NA

tyre_performance = (
    stints.groupby(
        "compound",
        dropna=False
    )
    .agg(
        total_stints=("stint_number", "count"),
        average_stint_laps=("stint_laps", "mean"),
        maximum_stint_laps=("stint_laps", "max"),
        average_starting_tyre_age=(
            "tyre_age_at_start",
            "mean"
        ),
    )
    .reset_index()
)

tyre_performance = tyre_performance.round(2)

tyre_performance.to_csv(
    REPORT_DIR / "tyre_strategy.csv",
    index=False
)

if not tyre_performance.empty:
    chart = tyre_performance.dropna(
        subset=["compound"]
    )

    if not chart.empty:
        plt.figure()
        plt.bar(
            chart["compound"].astype(str),
            chart["average_stint_laps"]
        )
        plt.xlabel("Tyre compound")
        plt.ylabel("Average stint length (laps)")
        plt.title("Average Stint Length by Tyre Compound")
        plt.tight_layout()
        plt.savefig(
            IMAGE_DIR / "tyre_strategy.png"
        )
        plt.close()


# ============================================================
# 8. TELEMETRY ANALYSIS
# ============================================================

print("\n[5/5] TELEMETRY ANALYSIS")

# IMPORTANT:
# The cleaned CSV uses throttle_clean, brake_clean
# and n_gear_clean instead of the original column names.

required_columns = [
    "date",
    "session_key",
    "driver_number",
    "speed",
    "rpm",
    "drs",
    "throttle_raw",
    "throttle_clean",
    "throttle_quality_flag",
    "brake_raw",
    "brake_clean",
    "brake_quality_flag",
    "n_gear_raw",
    "n_gear_clean",
    "gear_quality_flag",
]

missing_columns = [
    column
    for column in required_columns
    if column not in telemetry.columns
]

if missing_columns:
    raise ValueError(
        f"Missing telemetry columns: {missing_columns}"
    )

telemetry = numeric(
    telemetry,
    [
        "driver_number",
        "speed",
        "rpm",
        "drs",
        "throttle_raw",
        "throttle_clean",
        "brake_raw",
        "brake_clean",
        "n_gear_raw",
        "n_gear_clean",
    ]
)

# Use cleaned measurements for analysis.
# Invalid/unavailable values remain excluded.

telemetry["speed_valid"] = telemetry["speed"].where(
    telemetry["speed"].between(0, 400)
)

telemetry["rpm_valid"] = telemetry["rpm"].where(
    telemetry["rpm"].between(0, 20000)
)

telemetry["throttle_valid"] = telemetry[
    "throttle_clean"
].where(
    telemetry["throttle_quality_flag"] == "valid"
)

telemetry["brake_valid"] = telemetry[
    "brake_clean"
].where(
    telemetry["brake_quality_flag"] == "valid"
)

telemetry["gear_valid"] = telemetry[
    "n_gear_clean"
].where(
    telemetry["gear_quality_flag"] == "valid"
)

telemetry_performance = (
    telemetry.groupby("driver_number")
    .agg(
        telemetry_records=("speed", "count"),
        average_speed=("speed_valid", "mean"),
        maximum_speed=("speed_valid", "max"),
        average_rpm=("rpm_valid", "mean"),
        maximum_rpm=("rpm_valid", "max"),
        average_throttle=("throttle_valid", "mean"),
        average_brake=("brake_valid", "mean"),
        average_gear=("gear_valid", "mean"),
    )
    .reset_index()
)

telemetry_performance = telemetry_performance.round(2)

telemetry_performance.to_csv(
    REPORT_DIR / "telemetry_performance.csv",
    index=False
)

# Maximum speed comparison

if not telemetry_performance.empty:
    chart = telemetry_performance.sort_values(
        "maximum_speed",
        ascending=False
    )

    plt.figure()
    plt.bar(
        chart["driver_number"].astype(int).astype(str),
        chart["maximum_speed"]
    )
    plt.xlabel("Driver number")
    plt.ylabel("Maximum speed (km/h)")
    plt.title(
        "Maximum Recorded Speed by Driver - Australian GP 2025"
    )
    plt.tight_layout()
    plt.savefig(
        IMAGE_DIR / "telemetry_max_speed.png"
    )
    plt.close()

# Speed profile for one driver

telemetry["date"] = pd.to_datetime(
    telemetry["date"],
    errors="coerce",
    utc=True
)

sample = telemetry.dropna(
    subset=["date", "speed_valid", "driver_number"]
).copy()

if not sample.empty:
    first_driver = sample["driver_number"].iloc[0]

    sample = sample[
        sample["driver_number"] == first_driver
    ].sort_values("date").head(3000)

    if not sample.empty:
        plt.figure()
        plt.plot(
            sample["date"],
            sample["speed_valid"]
        )
        plt.xlabel("Time")
        plt.ylabel("Speed (km/h)")
        plt.title(
            f"Speed Profile - Driver {int(first_driver)}"
        )
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.savefig(
            IMAGE_DIR / "telemetry_speed_profile.png"
        )
        plt.close()


# ============================================================
# 9. TELEMETRY QUALITY SUMMARY
# ============================================================

telemetry_quality = pd.DataFrame([
    {
        "measurement": "Throttle",
        "total_records": len(telemetry),
        "valid_records": telemetry[
            "throttle_quality_flag"
        ].eq("valid").sum(),
        "invalid_or_unavailable": telemetry[
            "throttle_quality_flag"
        ].ne("valid").sum(),
    },
    {
        "measurement": "Brake",
        "total_records": len(telemetry),
        "valid_records": telemetry[
            "brake_quality_flag"
        ].eq("valid").sum(),
        "invalid_or_unavailable": telemetry[
            "brake_quality_flag"
        ].ne("valid").sum(),
    },
    {
        "measurement": "Gear",
        "total_records": len(telemetry),
        "valid_records": telemetry[
            "gear_quality_flag"
        ].eq("valid").sum(),
        "invalid_or_unavailable": telemetry[
            "gear_quality_flag"
        ].ne("valid").sum(),
    },
])

telemetry_quality.to_csv(
    REPORT_DIR / "telemetry_quality_summary.csv",
    index=False
)


# ============================================================
# 10. FINAL EDA REPORT
# ============================================================

print("\nGENERATING FINAL EDA REPORT")

summary_lines = [
    "# F1 Pit Wall Analytics - EDA Report",
    "",
    "## Dataset overview",
    "",
    f"- Meetings: {len(meetings):,}",
    f"- Sessions: {len(sessions):,}",
    f"- Driver records: {len(drivers):,}",
    f"- Lap records: {len(laps):,}",
    f"- Pit stop records: {len(pit_stops):,}",
    f"- Stint records: {len(stints):,}",
    f"- Telemetry records: {len(telemetry):,}",
    "",
    "## Analysis results",
    "",
    f"- Driver performance groups: {len(driver_performance):,}",
    f"- Valid laps used: {len(valid_laps):,}",
    f"- Valid pit stops used: {len(valid_pit_stops):,}",
    f"- Tyre compounds: {stints['compound'].nunique(dropna=True)}",
    f"- Telemetry driver groups: {len(telemetry_performance):,}",
    "",
    "## Data quality and scope",
    "",
    "- Lap analysis excludes pit-out laps and applies duration and sector quality rules.",
    "- Telemetry analysis uses cleaned throttle, brake and gear values.",
    "- Invalid or unavailable telemetry measurements are excluded from their averages.",
    "- Telemetry covers the Australian Grand Prix 2025 race session only.",
    "- Original source datasets are preserved.",
    "",
    "## Telemetry quality summary",
    "",
]

for _, row in telemetry_quality.iterrows():
    summary_lines.append(
        f"- {row['measurement']}: "
        f"{row['valid_records']:,} valid; "
        f"{row['invalid_or_unavailable']:,} invalid/unavailable."
    )

summary_lines.extend([
    "",
    "## Generated charts",
    "",
])

for image_file in sorted(IMAGE_DIR.glob("*.png")):
    summary_lines.append(f"- {image_file.name}")

summary_path = REPORT_DIR / "EDA_Report.md"

summary_path.write_text(
    "\n".join(summary_lines),
    encoding="utf-8"
)


# ============================================================
# 11. COMPLETION SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("EDA ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)

print(f"\nReports folder: {REPORT_DIR}")
print(f"Charts folder: {IMAGE_DIR}")

print("\nGenerated CSV reports:")

for file in sorted(REPORT_DIR.glob("*.csv")):
    print(" -", file.name)

print("\nGenerated charts:")

for file in sorted(IMAGE_DIR.glob("*.png")):
    print(" -", file.name)

print("\nFinal report:")
print(" - EDA_Report.md")

print("\nALL EDA TASKS FINISHED.")
