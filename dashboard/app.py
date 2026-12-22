from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# F1 PIT WALL ANALYTICS - 2025
# Interactive analytics dashboard
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
PROCESSED = ROOT / "data" / "processed"

st.set_page_config(
    page_title="F1 Pit Wall Analytics | 2025",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ----------------------- THEME -------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

    .stApp {
        background-color: #0b0d12;
        color: #f3f4f6;
        font-family: 'Inter', sans-serif;
    }
    [data-testid="stSidebar"] {
        background-color: #11151d;
        border-right: 1px solid #262b36;
    }
    .main-title {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 46px;
        font-weight: 800;
        letter-spacing: 1px;
        color: #ffffff;
        margin-bottom: 0;
    }
    .subtitle {
        color: #a1a8b5;
        font-size: 14px;
        margin-top: -5px;
        margin-bottom: 22px;
    }
    .section-title {
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 25px;
        font-weight: 700;
        color: #ffffff;
        margin-top: 12px;
    }
    .metric-card {
        background: linear-gradient(135deg, #171d28, #11151d);
        border: 1px solid #303746;
        border-radius: 12px;
        padding: 18px 18px 15px 18px;
        min-height: 112px;
    }
    .metric-label {
        color: #a1a8b5;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .metric-value {
        color: #ffffff;
        font-family: 'Barlow Condensed', sans-serif;
        font-size: 34px;
        font-weight: 800;
        margin-top: 5px;
    }
    .metric-caption {
        color: #8d96a5;
        font-size: 11px;
    }
    .info-note {
        background-color: #171d28;
        border-left: 4px solid #e10600;
        padding: 12px 15px;
        border-radius: 5px;
        color: #cbd5e1;
        font-size: 13px;
        margin: 12px 0;
    }
    div[data-testid="stMetric"] {
        background-color: #171d28;
        border: 1px solid #303746;
        padding: 14px;
        border-radius: 10px;
    }
    div[data-testid="stMetricLabel"] {
        color: #a1a8b5;
    }
    h1, h2, h3 {
        color: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------- DATA LOADING ------------------------

@st.cache_data
def load_csv(filename):
    path = REPORTS / filename
    if not path.exists():
        raise FileNotFoundError(f"Required report not found: {path}")
    return pd.read_csv(path)


@st.cache_data
def load_json(filename):
    path = PROCESSED / filename
    if not path.exists():
        raise FileNotFoundError(f"Required dataset not found: {path}")
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


@st.cache_data
def load_all_data():
    return {
        "drivers": load_csv("driver_performance.csv"),
        "laps": load_csv("lap_performance.csv"),
        "pit_stops": load_csv("pit_stop_performance.csv"),
        "telemetry": load_csv("telemetry_performance.csv"),
        "telemetry_quality": load_csv("telemetry_quality_summary.csv"),
        "tyres": load_csv("tyre_strategy.csv"),
        "meetings": load_json("meetings_2025.json"),
        "sessions": load_json("sessions_2025.json"),
    }


# ----------------------- HELPERS -----------------------------

def format_number(value):
    return f"{value:,.0f}"


def metric_card(label, value, caption=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_chart(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#e5e7eb", size=12),
        margin=dict(l=15, r=35, t=55, b=20),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#d1d5db"),
        ),
        hoverlabel=dict(
            bgcolor="#171d28",
            font_color="#ffffff",
        ),
    )
    fig.update_xaxes(gridcolor="#262b36", zerolinecolor="#303746")
    fig.update_yaxes(gridcolor="#262b36", zerolinecolor="#303746")
    return fig


def section_heading(title, description=None):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )
    if description:
        st.caption(description)


def filter_driver(df, selected_number):
    """Filter a dataframe safely using its driver_number column."""
    if selected_number is None:
        return df.copy()

    if "driver_number" not in df.columns:
        return df.copy()

    result = df.copy()
    result["_driver_number_numeric"] = pd.to_numeric(
        result["driver_number"], errors="coerce"
    )
    result = result.loc[
        result["_driver_number_numeric"] == selected_number
    ].drop(columns=["_driver_number_numeric"])

    return result


def horizontal_bar(
    df,
    x,
    y,
    title,
    x_title,
    color=None,
    hover_data=None,
    height=420,
    x_range=None,
    text=None,
):
    """Create readable horizontal bar charts for one or many drivers."""

    if df.empty:
        return None

    # Keep single-driver charts compact; scale up gradually for more drivers.
    chart_height = min(height, max(250, 48 * len(df) + 130))

    fig = px.bar(
        df,
        x=x,
        y=y,
        orientation="h",
        title=title,
        color=color,
        hover_data=hover_data,
        text=text,
    )

    # A larger bargap prevents a single category from becoming a thick block.
    fig.update_layout(
        yaxis={"categoryorder": "total ascending", "automargin": True},
        bargap=0.75,
    )

    fig.update_xaxes(title=x_title, range=x_range)
    fig.update_yaxes(title="")

    if text:
        fig.update_traces(textposition="outside", cliponaxis=False)

    return style_chart(fig, chart_height)


# ----------------------- LOAD DATA ---------------------------

try:
    data = load_all_data()
except Exception as error:
    st.error(f"Unable to load project data: {error}")
    st.info(
        "Check that the reports folder and data/processed folder "
        "exist in the project root."
    )
    st.stop()

drivers = data["drivers"].copy()
laps = data["laps"].copy()
pit_stops = data["pit_stops"].copy()
telemetry = data["telemetry"].copy()
telemetry_quality = data["telemetry_quality"].copy()
tyres = data["tyres"].copy()
meetings = data["meetings"]
sessions = data["sessions"]


# Normalize driver number columns once, so matching is consistent.
for frame in (drivers, laps, pit_stops, telemetry):
    if "driver_number" in frame.columns:
        frame["driver_number"] = pd.to_numeric(
            frame["driver_number"], errors="coerce"
        )


# ----------------------- SIDEBAR ------------------------------

with st.sidebar:
    st.markdown(
        """
        <div style="font-size:38px;">🏎️</div>
        <div style="font-size:23px;font-weight:800;color:white;">
        PIT WALL INTELLIGENCE
        </div>
        <div style="color:#9ca3af;font-size:12px;">
        FORMULA 1 • SEASON 2025
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    page = st.selectbox(
        "NAVIGATION",
        [
            "Season Overview",
            "Driver Performance",
            "Lap Analysis",
            "Pit Stop Analysis",
            "Tyre Strategy",
            "Telemetry Explorer",
            "Data Quality",
        ],
    )

    st.divider()

    driver_names = (
        drivers[["driver_number", "full_name"]]
        .dropna(subset=["driver_number", "full_name"])
        .drop_duplicates(subset=["driver_number"])
        .sort_values("full_name")
    )

    driver_lookup = {
        f"{row.full_name} (#{int(row.driver_number)})": int(row.driver_number)
        for row in driver_names.itertuples(index=False)
    }
    driver_options = ["All Drivers"] + list(driver_lookup.keys())

    selected_driver = st.selectbox("DRIVER FILTER", driver_options)
    selected_driver_number = driver_lookup.get(selected_driver)

    st.divider()
    st.caption("DATA SOURCE")
    st.write("OpenF1 API – 2025 season")
    st.caption("ANALYTICS")
    st.write("Python • Pandas • MySQL • Plotly • Streamlit")
    st.divider()
    st.caption("F1 PIT WALL ANALYTICS | VERSION 1.0")


# ----------------------- APPLY FILTER -------------------------

filtered_drivers = filter_driver(drivers, selected_driver_number)
filtered_laps = filter_driver(laps, selected_driver_number)
filtered_pits = filter_driver(pit_stops, selected_driver_number)
filtered_telemetry = filter_driver(telemetry, selected_driver_number)

# ----------------------- HEADER -------------------------------

st.markdown(
    '<div class="main-title">F1 PIT WALL ANALYTICS</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">'
    '2025 SEASON INTELLIGENCE | DATA-DRIVEN RACE PERFORMANCE'
    '</div>',
    unsafe_allow_html=True,
)

if selected_driver_number is not None:
    st.info(f"Currently viewing: {selected_driver}")


# ============================================================
# PAGE 1 - SEASON OVERVIEW
# ============================================================

if page == "Season Overview":
    st.subheader("2025 Season Overview")
    st.write(
        "A consolidated view of driver performance, race activity, "
        "pit stops and telemetry."
    )

    total_meetings = len(meetings)
    total_sessions = len(sessions)
    total_laps = int(filtered_laps["valid_laps"].sum())
    total_pit_stops = int(filtered_pits["total_pit_stops"].sum())
    total_drivers = filtered_drivers["driver_number"].nunique()
    total_telemetry = int(filtered_telemetry["telemetry_records"].sum())

    columns = st.columns(4)
    with columns[0]:
        metric_card("Grand Prix Meetings", format_number(total_meetings))
    with columns[1]:
        metric_card("Sessions", format_number(total_sessions))
    with columns[2]:
        metric_card("Drivers", format_number(total_drivers))
    with columns[3]:
        metric_card("Valid Laps", format_number(total_laps))

    columns = st.columns(3)
    with columns[0]:
        metric_card("Pit Stops", format_number(total_pit_stops))
    with columns[1]:
        metric_card("Telemetry Records", format_number(total_telemetry))
    with columns[2]:
        metric_card(
            "Teams Represented",
            format_number(filtered_drivers["team_name"].nunique()),
        )

    if selected_driver_number is not None:
        st.caption(
            "Driver-specific metrics are filtered. Meetings and sessions "
            "remain season-wide totals."
        )

    section_heading("Driver Performance Leaderboard")
    leaderboard = filtered_drivers.sort_values(
        ["average_position", "podiums"], ascending=[False, True]
    ).head(10)

    if not leaderboard.empty:
        fig = horizontal_bar(
            leaderboard,
            x="average_position",
            y="full_name",
            title="Average Finishing Position",
            x_title="Average finishing position (lower is better)",
            color="team_name",
            hover_data=["podiums", "best_position", "total_laps"],
            height=430,
            x_range=[0, 20],
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No driver leaderboard data for this selection.")

    left, right = st.columns(2)
    with left:
        section_heading(
            "Tyre Compound Distribution",
            "Season-wide distribution; this summary is not driver-filtered.",
        )
        if not tyres.empty:
            fig = px.pie(
                tyres,
                names="compound",
                values="total_stints",
                hole=0.55,
                title="Stints by Tyre Compound",
            )
            st.plotly_chart(style_chart(fig, 360), use_container_width=True)

    with right:
        section_heading("Pit Stop Performance")
        if not filtered_pits.empty:
            pit_chart = filtered_pits.sort_values(
                "average_stop_duration", ascending=False
            ).head(10)
            fig = horizontal_bar(
                pit_chart,
                x="average_stop_duration",
                y="full_name",
                title="Average Pit Stop Duration",
                x_title="Average stop duration (seconds)",
                color="team_name",
                height=360,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No pit-stop summary available for this driver.")

    st.markdown(
        """
        <div class="info-note">
        <b>Telemetry coverage:</b> Car telemetry in this project currently
        represents the 2025 Australian Grand Prix race session. It should
        not be interpreted as full-season telemetry.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# PAGE 2 - DRIVER PERFORMANCE
# ============================================================

elif page == "Driver Performance":
    st.subheader("Driver Performance Analysis")
    st.write(
        "Compare finishing positions, podiums, race participation "
        "and overall performance."
    )

    if not filtered_drivers.empty:
        columns = st.columns(3)
        with columns[0]:
            metric_card(
                "Drivers",
                format_number(filtered_drivers["driver_number"].nunique()),
            )
        with columns[1]:
            metric_card(
                "Total Podiums",
                format_number(filtered_drivers["podiums"].sum()),
            )
        with columns[2]:
            metric_card(
                "Total Laps",
                format_number(filtered_drivers["total_laps"].sum()),
            )

        section_heading("Average Finishing Position")
        chart_data = filtered_drivers.sort_values(
            "average_position", ascending=False
        )
        fig = horizontal_bar(
            chart_data,
            x="average_position",
            y="full_name",
            title="Average Finishing Position by Driver",
            x_title="Average finishing position (lower is better)",
            color="team_name",
            hover_data=[
                "best_position",
                "podiums",
                "total_laps",
                "races_or_sessions",
            ],
            height=max(350, min(750, 30 * len(chart_data) + 130)),
            x_range=[0, 20],
        )
        st.plotly_chart(fig, use_container_width=True)

        section_heading("Podium Comparison")
        podium_data = filtered_drivers.sort_values("podiums", ascending=True)
        max_podiums = max(1, int(podium_data["podiums"].max()))
        fig = horizontal_bar(
            podium_data,
            x="podiums",
            y="full_name",
            title="Total Podiums by Driver",
            x_title="Total podiums",
            color="team_name",
            height=max(320, min(700, 28 * len(podium_data) + 120)),
            x_range=[0, max_podiums * 1.2 + 1],
            text="podiums",
        )
        st.plotly_chart(fig, use_container_width=True)

        section_heading("Driver Statistics")
        st.dataframe(
            filtered_drivers.sort_values("average_position"),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("No driver performance records available.")


# ============================================================
# PAGE 3 - LAP ANALYSIS
# ============================================================

elif page == "Lap Analysis":
    st.subheader("Lap Time and Consistency Analysis")
    st.write(
        "Explore average lap times, fastest laps and lap-time consistency."
    )

    if not filtered_laps.empty:
        columns = st.columns(3)
        with columns[0]:
            metric_card(
                "Valid Laps", format_number(filtered_laps["valid_laps"].sum())
            )
        with columns[1]:
            metric_card(
                "Drivers Analysed",
                format_number(filtered_laps["driver_number"].nunique()),
            )
        with columns[2]:
            best_lap = filtered_laps["fastest_lap"].min()
            metric_card(
                "Best Recorded Lap",
                f"{best_lap:.3f} s" if pd.notna(best_lap) else "N/A",
            )

        section_heading("Average Lap Time")
        lap_chart = filtered_laps.sort_values(
            "average_lap_time", ascending=False
        )
        fig = horizontal_bar(
            lap_chart,
            x="average_lap_time",
            y="full_name",
            title="Average Lap Time by Driver",
            x_title="Average lap time (seconds)",
            color="team_name",
            hover_data=["valid_laps", "fastest_lap", "lap_time_std"],
            height=max(350, min(750, 30 * len(lap_chart) + 130)),
        )
        st.plotly_chart(fig, use_container_width=True)

        left, right = st.columns(2)
        with left:
            section_heading("Fastest Lap Comparison")
            fastest_data = filtered_laps.sort_values(
                "fastest_lap", ascending=False
            )
            fig = horizontal_bar(
                fastest_data,
                x="fastest_lap",
                y="full_name",
                title="Fastest Recorded Lap",
                x_title="Fastest lap (seconds)",
                color="team_name",
                height=380,
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            section_heading("Lap-Time Consistency")
            consistency_data = filtered_laps.sort_values(
                "lap_time_std", ascending=False
            )
            fig = horizontal_bar(
                consistency_data,
                x="lap_time_std",
                y="full_name",
                title="Lap-Time Variation",
                x_title="Standard deviation (seconds; lower is more consistent)",
                color="team_name",
                height=380,
            )
            st.plotly_chart(fig, use_container_width=True)

        section_heading("Lap Performance Records")
        st.dataframe(
            filtered_laps.sort_values("average_lap_time"),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("No lap performance records available for this selection.")


# ============================================================
# PAGE 4 - PIT STOP ANALYSIS
# ============================================================

elif page == "Pit Stop Analysis":
    st.subheader("Pit Stop Performance")
    st.write("Analyse pit-stop frequency and recorded stop durations.")

    if not filtered_pits.empty:
        columns = st.columns(3)
        with columns[0]:
            metric_card(
                "Recorded Pit Stops",
                format_number(filtered_pits["total_pit_stops"].sum()),
            )
        with columns[1]:
            metric_card(
                "Drivers Analysed",
                format_number(filtered_pits["driver_number"].nunique()),
            )
        with columns[2]:
            fastest_average = filtered_pits["average_stop_duration"].min()
            metric_card(
                "Fastest Average Stop",
                f"{fastest_average:.3f} s"
                if pd.notna(fastest_average)
                else "N/A",
            )

        section_heading("Average Pit Stop Duration by Driver")
        pit_chart = filtered_pits.sort_values(
            "average_stop_duration", ascending=False
        )
        fig = horizontal_bar(
            pit_chart,
            x="average_stop_duration",
            y="full_name",
            title="Average Pit Stop Duration by Driver",
            x_title="Average duration (seconds)",
            color="team_name",
            hover_data=["total_pit_stops", "fastest_stop", "slowest_stop"],
            height=max(350, min(750, 30 * len(pit_chart) + 130)),
        )
        st.plotly_chart(fig, use_container_width=True)

        section_heading("Pit Stop Records")
        st.dataframe(
            filtered_pits.sort_values("average_stop_duration"),
            use_container_width=True,
            hide_index=True,
        )

        st.markdown(
            """
            <div class="info-note">
            Pit-stop duration statistics are calculated from records with
            usable stop-duration values. Missing duration values are not
            treated as zero.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning("No pit-stop performance records available for this selection.")


# ============================================================
# PAGE 5 - TYRE STRATEGY
# ============================================================

elif page == "Tyre Strategy":
    st.subheader("Tyre Strategy Analysis")
    st.write(
        "Understand compound usage, stint lengths and tyre-age patterns."
    )

    st.info(
        "The available tyre strategy report is aggregated by compound for "
        "the season. It does not contain driver-level rows, so the driver "
        "filter does not change these charts."
    )

    if not tyres.empty:
        total_stints = int(tyres["total_stints"].sum())
        compounds = tyres["compound"].nunique()
        weighted_average_stint = (
            (tyres["average_stint_laps"] * tyres["total_stints"]).sum()
            / tyres["total_stints"].sum()
            if tyres["total_stints"].sum() > 0
            else 0
        )

        columns = st.columns(3)
        with columns[0]:
            metric_card("Total Stints", format_number(total_stints))
        with columns[1]:
            metric_card("Tyre Compounds", format_number(compounds))
        with columns[2]:
            metric_card(
                "Weighted Average Stint",
                f"{weighted_average_stint:.1f} laps",
            )

        left, right = st.columns(2)
        with left:
            section_heading("Stints by Compound")
            fig = px.pie(
                tyres,
                names="compound",
                values="total_stints",
                hole=0.5,
                title="Tyre Compound Distribution",
            )
            st.plotly_chart(style_chart(fig, 390), use_container_width=True)

        with right:
            section_heading("Average Stint Length")
            fig = px.bar(
                tyres.sort_values("average_stint_laps"),
                x="compound",
                y="average_stint_laps",
                color="compound",
                labels={
                    "compound": "Tyre compound",
                    "average_stint_laps": "Average stint length (laps)",
                },
                title="Average Laps per Stint",
            )
            st.plotly_chart(style_chart(fig, 390), use_container_width=True)

        section_heading("Maximum Stint Length")
        fig = px.bar(
            tyres.sort_values("maximum_stint_laps", ascending=False),
            x="compound",
            y="maximum_stint_laps",
            color="compound",
            labels={
                "compound": "Tyre compound",
                "maximum_stint_laps": "Maximum stint length (laps)",
            },
        )
        st.plotly_chart(style_chart(fig, 380), use_container_width=True)

        section_heading("Tyre Strategy Data")
        st.dataframe(tyres, use_container_width=True, hide_index=True)
    else:
        st.warning("No tyre strategy records available.")


# ============================================================
# PAGE 6 - TELEMETRY EXPLORER
# ============================================================

elif page == "Telemetry Explorer":
    st.subheader("Car Telemetry Explorer")
    st.write("Explore speed, engine RPM, throttle, braking and gear data.")

    st.markdown(
        """
        <div class="info-note">
        <b>Dataset coverage:</b> This telemetry explorer uses the 2025
        Australian Grand Prix race session. It contains 768,420 records
        across 20 drivers and is not a full-season telemetry dataset.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not filtered_telemetry.empty:
        columns = st.columns(3)
        with columns[0]:
            metric_card(
                "Telemetry Records",
                format_number(filtered_telemetry["telemetry_records"].sum()),
            )
        with columns[1]:
            metric_card(
                "Maximum Speed",
                f"{filtered_telemetry['maximum_speed'].max():.1f} km/h",
            )
        with columns[2]:
            metric_card(
                "Maximum RPM",
                format_number(filtered_telemetry["maximum_rpm"].max()),
            )

        telemetry_chart = filtered_telemetry.copy()
        telemetry_chart["driver_label"] = telemetry_chart[
            "driver_number"
        ].apply(lambda value: f"Driver #{int(value)}")

        section_heading("Maximum Speed")
        speed_data = telemetry_chart.sort_values(
            "maximum_speed", ascending=False
        )
        fig = horizontal_bar(
            speed_data,
            x="maximum_speed",
            y="driver_label",
            title="Maximum Speed by Driver",
            x_title="Maximum speed (km/h)",
            color="maximum_speed",
            height=max(350, min(700, 30 * len(speed_data) + 120)),
        )
        st.plotly_chart(fig, use_container_width=True)

        left, right = st.columns(2)
        with left:
            section_heading("Average Speed")
            avg_speed_data = telemetry_chart.sort_values(
                "average_speed", ascending=False
            )
            fig = horizontal_bar(
                avg_speed_data,
                x="average_speed",
                y="driver_label",
                title="Average Speed",
                x_title="Average speed (km/h)",
                height=360,
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            section_heading("Average RPM")
            avg_rpm_data = telemetry_chart.sort_values(
                "average_rpm", ascending=False
            )
            fig = horizontal_bar(
                avg_rpm_data,
                x="average_rpm",
                y="driver_label",
                title="Average Engine RPM",
                x_title="Average RPM",
                height=360,
            )
            st.plotly_chart(fig, use_container_width=True)

        section_heading("Throttle and Brake Comparison")
        throttle_brake = telemetry_chart[
            ["driver_label", "average_throttle", "average_brake"]
        ].melt(
            id_vars="driver_label",
            value_vars=["average_throttle", "average_brake"],
            var_name="measurement",
            value_name="average_value",
        )
        throttle_brake["measurement"] = throttle_brake["measurement"].map(
            {
                "average_throttle": "Average throttle",
                "average_brake": "Average brake",
            }
        )
        fig = px.bar(
            throttle_brake,
            x="driver_label",
            y="average_value",
            color="measurement",
            barmode="group",
            title="Average Throttle and Brake by Driver",
            labels={
                "driver_label": "Driver",
                "average_value": "Average value (%)",
                "measurement": "Measurement",
            },
        )
        st.plotly_chart(style_chart(fig, 400), use_container_width=True)

        section_heading("Telemetry Summary")
        st.dataframe(
            filtered_telemetry,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("No telemetry records available for this selection.")


# ============================================================
# PAGE 7 - DATA QUALITY
# ============================================================

elif page == "Data Quality":
    st.subheader("Data Quality and Validation")
    st.write(
        "A summary of the data quality checks performed during "
        "the preparation of this project."
    )

    st.info(
        "Data quality figures describe the complete processed datasets "
        "and are not changed by the driver filter."
    )

    total_records = 1_609_338
    columns = st.columns(3)
    with columns[0]:
        metric_card("Processed Records", format_number(total_records))
    with columns[1]:
        metric_card("Processed Datasets", "12")
    with columns[2]:
        metric_card("SQL Analytics Views", "5")

    section_heading("Telemetry Data Quality")
    if not telemetry_quality.empty:
        quality = telemetry_quality.copy()
        quality["valid_percentage"] = (
            quality["valid_records"] / quality["total_records"] * 100
        )

        fig = px.bar(
            quality,
            x="measurement",
            y=["valid_records", "invalid_or_unavailable"],
            barmode="group",
            labels={
                "measurement": "Measurement",
                "value": "Records",
                "variable": "Quality category",
            },
            title="Valid and Invalid/Unavailable Telemetry Values",
        )
        st.plotly_chart(style_chart(fig, 420), use_container_width=True)

        st.dataframe(quality, use_container_width=True, hide_index=True)

    section_heading("Data Preparation Summary")
    quality_points = [
        "Audited all 12 raw datasets.",
        "Checked missing values and duplicate records.",
        "Verified meeting, session and driver relationships.",
        "Preserved source records with missing or unusual values.",
        "Removed 28 exact duplicate weather records from processed data.",
        "Created analysis-ready telemetry data with quality flags.",
        "Validated cleaned telemetry records.",
        "Loaded all 12 datasets into MySQL.",
        "Created five SQL analytics views.",
        "Generated six analytical CSV reports and seven charts.",
    ]
    for point in quality_points:
        st.markdown(f"- ✅ {point}")

    st.markdown(
        """
        <div class="info-note">
        <b>Data integrity approach:</b> Missing and anomalous values were
        investigated rather than blindly replaced with zero or deleted.
        Raw source data was retained.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------- FOOTER -------------------------------

st.divider()
st.markdown(
    """
    <div style="text-align:center;color:#7f8999;font-size:12px;padding:12px;">
        F1 PIT WALL ANALYTICS • 2025 SEASON<br>
        Built with Python, Pandas, MySQL, Plotly and Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)
