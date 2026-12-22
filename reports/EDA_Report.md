# F1 Pit Wall Analytics - EDA Report

## Dataset overview

- Meetings: 25
- Sessions: 123
- Driver records: 2,455
- Lap records: 28,428
- Pit stop records: 867
- Stint records: 1,494
- Telemetry records: 768,420

## Analysis results

- Driver performance groups: 23
- Valid laps used: 27,492
- Valid pit stops used: 727
- Tyre compounds: 4
- Telemetry driver groups: 20

## Data quality and scope

- Lap analysis excludes pit-out laps and applies duration and sector quality rules.
- Telemetry analysis uses cleaned throttle, brake and gear values.
- Invalid or unavailable telemetry measurements are excluded from their averages.
- Telemetry covers the Australian Grand Prix 2025 race session only.
- Original source datasets are preserved.

## Telemetry quality summary

- Throttle: 668,685 valid; 99,735 invalid/unavailable.
- Brake: 668,996 valid; 99,424 invalid/unavailable.
- Gear: 768,143 valid; 277 invalid/unavailable.

## Generated charts

- driver_consistency.png
- driver_performance.png
- lap_time_distribution.png
- pit_stop_performance.png
- telemetry_max_speed.png
- telemetry_speed_profile.png
- tyre_strategy.png