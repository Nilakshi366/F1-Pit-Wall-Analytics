
USE f1_pit_wall_analytics;

-- 1. MEETINGS
CREATE TABLE meetings (
    meeting_key INT PRIMARY KEY,
    meeting_name VARCHAR(150),
    meeting_official_name VARCHAR(255),
    location VARCHAR(100),
    country_key INT,
    country_code VARCHAR(10),
    country_name VARCHAR(100),
    country_flag VARCHAR(20),
    circuit_key INT,
    circuit_short_name VARCHAR(100),
    circuit_type VARCHAR(50),
    circuit_info_url TEXT,
    circuit_image TEXT,
    gmt_offset VARCHAR(20),
    date_start DATETIME(6),
    date_end DATETIME(6),
    year INT,
    is_cancelled BOOLEAN
);

-- 2. SESSIONS
CREATE TABLE sessions (
    session_key INT PRIMARY KEY,
    session_type VARCHAR(50),
    session_name VARCHAR(100),
    date_start DATETIME(6),
    date_end DATETIME(6),
    meeting_key INT,
    circuit_key INT,
    circuit_short_name VARCHAR(100),
    country_key INT,
    country_code VARCHAR(10),
    country_name VARCHAR(100),
    location VARCHAR(100),
    gmt_offset VARCHAR(20),
    year INT,
    is_cancelled BOOLEAN,
    INDEX idx_sessions_meeting (meeting_key),
    CONSTRAINT fk_sessions_meeting
        FOREIGN KEY (meeting_key)
        REFERENCES meetings(meeting_key)
);

-- 3. DRIVERS
CREATE TABLE drivers (
    driver_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    meeting_key INT,
    session_key INT,
    driver_number INT,
    broadcast_name VARCHAR(100),
    full_name VARCHAR(150),
    name_acronym VARCHAR(10),
    team_name VARCHAR(150),
    team_colour VARCHAR(10),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    headshot_url TEXT,
    country_code VARCHAR(10),
    UNIQUE KEY uq_driver_session (session_key, driver_number),
    INDEX idx_drivers_meeting (meeting_key),
    CONSTRAINT fk_drivers_session
        FOREIGN KEY (session_key)
        REFERENCES sessions(session_key),
    CONSTRAINT fk_drivers_meeting
        FOREIGN KEY (meeting_key)
        REFERENCES meetings(meeting_key)
);

-- 4. LAPS
CREATE TABLE laps (
    lap_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    meeting_key INT,
    session_key INT,
    driver_number INT,
    lap_number INT,
    date_start DATETIME(6),
    duration_sector_1 DOUBLE,
    duration_sector_2 DOUBLE,
    duration_sector_3 DOUBLE,
    i1_speed DOUBLE,
    i2_speed DOUBLE,
    is_pit_out_lap BOOLEAN,
    lap_duration DOUBLE,
    segments_sector_1 JSON,
    segments_sector_2 JSON,
    segments_sector_3 JSON,
    st_speed DOUBLE,
    INDEX idx_laps_session_driver (session_key, driver_number),
    INDEX idx_laps_meeting (meeting_key),
    CONSTRAINT fk_laps_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_laps_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 5. PIT STOPS
CREATE TABLE pit_stops (
    pit_stop_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATETIME(6),
    session_key INT,
    stop_duration DOUBLE,
    driver_number INT,
    meeting_key INT,
    lap_number INT,
    pit_duration DOUBLE,
    lane_duration DOUBLE,
    INDEX idx_pit_session_driver (session_key, driver_number),
    CONSTRAINT fk_pit_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_pit_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 6. WEATHER
CREATE TABLE weather (
    weather_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATETIME(6),
    session_key INT,
    wind_direction DOUBLE,
    meeting_key INT,
    wind_speed DOUBLE,
    rainfall BOOLEAN,
    track_temperature DOUBLE,
    air_temperature DOUBLE,
    humidity DOUBLE,
    pressure DOUBLE,
    INDEX idx_weather_session_date (session_key, date),
    CONSTRAINT fk_weather_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_weather_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 7. POSITIONS
CREATE TABLE positions (
    position_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATETIME(6),
    session_key INT,
    position INT,
    meeting_key INT,
    driver_number INT,
    INDEX idx_positions_session_driver (session_key, driver_number),
    INDEX idx_positions_date (date),
    CONSTRAINT fk_positions_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_positions_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 8. RACE CONTROL
CREATE TABLE race_control (
    race_control_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    meeting_key INT,
    session_key INT,
    date DATETIME(6),
    driver_number INT,
    lap_number INT,
    category VARCHAR(50),
    flag VARCHAR(50),
    scope VARCHAR(50),
    sector INT,
    qualifying_phase VARCHAR(50),
    message TEXT,
    INDEX idx_race_control_session_date (session_key, date),
    CONSTRAINT fk_race_control_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_race_control_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 9. INTERVALS
CREATE TABLE intervals (
    interval_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATETIME(6),
    session_key INT,
    driver_number INT,
    meeting_key INT,
    gap_to_leader DOUBLE,
    interval_value DOUBLE,
    INDEX idx_intervals_session_driver (session_key, driver_number),
    INDEX idx_intervals_date (date),
    CONSTRAINT fk_intervals_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_intervals_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 10. STINTS
CREATE TABLE stints (
    stint_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    meeting_key INT,
    session_key INT,
    stint_number INT,
    driver_number INT,
    lap_start INT,
    lap_end INT,
    compound VARCHAR(30),
    tyre_age_at_start INT,
    INDEX idx_stints_session_driver (session_key, driver_number),
    CONSTRAINT fk_stints_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_stints_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 11. SESSION RESULTS
CREATE TABLE session_results (
    result_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    position INT,
    driver_number INT,
    number_of_laps INT,
    dnf BOOLEAN,
    dns BOOLEAN,
    dsq BOOLEAN,
    duration DOUBLE,
    gap_to_leader VARCHAR(100),
    meeting_key INT,
    session_key INT,
    INDEX idx_results_session_driver (session_key, driver_number),
    CONSTRAINT fk_results_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_results_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- 12. CAR DATA
CREATE TABLE car_data (
    telemetry_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATETIME(6),
    session_key INT,
    drs INT,
    meeting_key INT,
    driver_number INT,
    speed DOUBLE,
    n_gear INT,
    rpm INT,
    brake INT,
    throttle DOUBLE,
    INDEX idx_car_session_driver_date
        (session_key, driver_number, date),
    CONSTRAINT fk_car_session
        FOREIGN KEY (session_key) REFERENCES sessions(session_key),
    CONSTRAINT fk_car_meeting
        FOREIGN KEY (meeting_key) REFERENCES meetings(meeting_key)
);

-- Verify created tables
SHOW TABLES;
