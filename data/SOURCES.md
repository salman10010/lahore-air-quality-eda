# Original data access
The primary and secondary CSV files were downloaded on 31 December 2026 from the respective Open-Meteo services. The archived files preserve the filenames from HTTP Content-Disposition.

**Primary:** https://air-quality-api.open-meteo.com/v1/air-quality?latitude=31.5497&longitude=74.3436&hourly=pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,dust,us_aqi,european_aqi,aerosol_optical_depth,uv_index&domains=cams_global&timezone=Asia%2FKarachi&start_date=2024-01-01&end_date=2025-12-31&format=csv

**Secondary:** https://archive-api.open-meteo.com/v1/archive?latitude=31.5497&longitude=74.3436&start_date=2024-01-01&end_date=2025-12-31&hourly=temperature_2m,relative_humidity_2m,dew_point_2m,precipitation,surface_pressure,wind_speed_10m,wind_direction_10m,shortwave_radiation&timezone=Asia%2FKarachi&format=csv

License: CC BY 4.0: https://open-meteo.com/en/license
Attribution: Open-Meteo, Copernicus CAMS and Copernicus Climate Change Service.
Both datasets are model-based grid estimates, not local sensor measurements.
