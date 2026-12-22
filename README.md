# F1 Pit Wall Analytics

**A Formula 1 Data Analytics Project using Python, MySQL, SQL, Pandas, and Streamlit**

## Project Overview

F1 Pit Wall Analytics is an end-to-end Formula 1 data analytics project built using 2025 Formula 1 data from the OpenF1 API.

The project collects, processes, validates, stores, and analyzes motorsport data to generate insights into driver performance, lap times, pit-stop performance, tyre strategies, and car telemetry.

An interactive Streamlit dashboard presents the analytical results through visualizations, KPIs, and driver-level filtering.

## Dashboard Preview

The F1 Pit Wall Analytics dashboard provides interactive insights into the 2025 Formula 1 season, including driver performance, lap times, pit stops, tyre strategies, and telemetry.

![F1 Pit Wall Analytics Dashboard](reports/images/dashboard_overview.png)

## Project Objectives

- Analyze Formula 1 driver and race performance.
- Evaluate lap-time consistency and performance.
- Examine pit-stop performance.
- Understand tyre compound and stint strategies.
- Explore car telemetry data.
- Validate data quality and identify anomalies.
- Build an interactive analytics dashboard.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data extraction, processing and analysis |
| Pandas & NumPy | Data cleaning and manipulation |
| MySQL | Relational database storage |
| SQL | Data querying and analytical views |
| Plotly | Interactive visualizations |
| Streamlit | Interactive dashboard |
| Matplotlib | Data visualization |
| OpenF1 API | Formula 1 data source |
| Git & GitHub | Version control |

## Project Architecture

1. **Data Extraction:** Collected 2025 Formula 1 data using the OpenF1 API.
2. **Data Processing:** Processed JSON datasets and removed exact duplicate weather records.
3. **Data Validation:** Investigated missing values, invalid references, duplicate records and telemetry anomalies.
4. **Database Management:** Created a MySQL database with 12 relational tables.
5. **SQL Analytics:** Developed five analytical SQL views.
6. **Exploratory Data Analysis:** Used Python and Pandas to generate analytical reports and charts.
7. **Dashboard Development:** Built an interactive Streamlit dashboard using Plotly.

## Key Features

### 1. Season Overview
- Overall season statistics.
- Driver performance overview.
- Pit-stop and tyre compound summaries.

### 2. Driver Performance
- Driver-level performance metrics.
- Average finishing position.
- Podium comparison.
- Individual driver filtering.

### 3. Lap Analysis
- Average lap time.
- Fastest lap performance.
- Lap-time consistency analysis.

### 4. Pit Stop Analysis
- Pit-stop duration analysis.
- Driver-wise pit-stop comparison.

### 5. Tyre Strategy
- Tyre compound distribution.
- Stint length analysis.
- Average stint duration.

### 6. Telemetry Explorer
- Speed analysis.
- RPM analysis.
- Throttle and brake analysis.
- Driver-level telemetry exploration.

### 7. Data Quality
- Processed data statistics.
- Dataset validation summaries.
- Telemetry quality reporting.

## Dataset Information

The project processes 12 datasets:

- Meetings
- Sessions
- Drivers
- Laps
- Pit Stops
- Weather
- Positions
- Race Control
- Intervals
- Stints
- Session Results
- Car Telemetry

**Data coverage:** 2025 Formula 1 season.

The telemetry analysis currently uses the 2025 Australian Grand Prix race session. It should not be interpreted as full-season telemetry coverage.

The original and processed datasets are maintained separately to preserve source data and document data preparation.

## Database

MySQL database: `f1_pit_wall_analytics`

The database contains 12 tables and five analytical views:

1. `v_driver_race_results`
2. `v_lap_performance`
3. `v_pit_stop_summary`
4. `v_tyre_strategy`
5. `v_telemetry_summary`

Total processed records loaded into MySQL: **1,609,338**.

## Project Structure

```text
F1_Pit_Wall_Analytics/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│   ├── images/
│   ├── EDA_Report.md
│   └── analytical CSV reports
│
├── sql/
│   ├── 01_create_tables.sql
│   └── 02_analytics_views.sql
│
├── src/
│   ├── analysis/
│   ├── analytics/
│   ├── data_processing/
│   ├── database/
│   ├── extraction/
│   ├── transformation/
│   └── visualization/
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.13
- MySQL 8.0 or later
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/Nilakshi366/F1-Pit-Wall-Analytics.git
cd F1_Pit_Wall_Analytics
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure database credentials

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=f1_pit_wall_analytics
```

### 5. Create and Configure the MySQL Database

Open MySQL Command Line Client and create the database:

```sql
CREATE DATABASE f1_pit_wall_analytics;
USE f1_pit_wall_analytics;
```

**Step 1: Create database tables**

Execute the SQL table creation script:

```sql
SOURCE C:/path/to/project/sql/01_create_tables.sql;
```

Replace `C:/path/to/project/` with the actual location of your project folder.

**Step 2: Import datasets**

Configure your `.env` file and execute the Python database import scripts available in `src/database/` to load the processed datasets into MySQL.

**Step 3: Create analytical views**

After importing the datasets, execute:

```sql
SOURCE C:/path/to/project/sql/02_analytics_views.sql;
```

The database will then contain the required tables and analytical views.

### 6. Run the Streamlit Dashboard

From the project root, execute:

```bash
python -m streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## Data Quality and Validation

The project includes checks for:

- Missing values and duplicate records.
- Invalid driver and session references.
- Negative or unusual numerical values.
- Telemetry anomalies.
- Raw and processed record-count consistency.

## Analytical Reports

Generated reports include:

- Driver performance.
- Lap performance.
- Pit-stop performance.
- Tyre strategy.
- Telemetry performance.
- Telemetry quality summary.
- Exploratory data analysis charts.

## Future Enhancements

- Automated ETL pipeline.
- Incremental data loading.
- Advanced logging and data validation.
- Tyre degradation analysis.
- Driver telemetry comparison.
- AI-powered race strategy analyst.

## Data Source

[OpenF1 API](https://openf1.org/)

---

**Project:** F1 Pit Wall Analytics
**Domain:** Formula 1 | Data Analytics | Motorsport Analytics
**Technologies:** Python, MySQL, SQL, Pandas, Plotly and Streamlit

### Dataset Availability

To keep the GitHub repository within file-size limits, some large source datasets are excluded from version control.

The following files are not included:

- `data/raw/car_data_2025.json`
- `data/raw/intervals_2025.json`
- `data/processed/car_data_2025.json`
- `data/processed/intervals_2025.json`

The processed datasets and analytical reports included in this repository support the available dashboard and analysis. The excluded source files are required for certain full data extraction, processing, validation, and database re-import workflows.

These files can be obtained separately from the OpenF1 API: https://openf1.org/
