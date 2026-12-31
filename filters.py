"""Data loading, cleaning, feature engineering, and shared dashboard filters."""
from pathlib import Path
import re
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"
AIR_FILE = "open-meteo-31.50N74.30E222m.csv"
WEATHER_FILE = "open-meteo-31.53N74.39E222m.csv"
SEASONS = ["Winter", "Spring", "Summer", "Autumn"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
AQI_BANDS = ["Good", "Moderate", "Unhealthy for sensitive groups", "Unhealthy", "Very unhealthy", "Hazardous"]
AQI_COLORS = ["#3d9e79", "#d7b341", "#dc8841", "#c94c55", "#805ca6", "#873750"]
LABELS = {
    "pm2_5": "PM2.5 (µg/m³)", "pm10": "PM10 (µg/m³)", "carbon_monoxide": "CO (µg/m³)",
    "nitrogen_dioxide": "NO₂ (µg/m³)", "sulphur_dioxide": "SO₂ (µg/m³)", "ozone": "O₃ (µg/m³)",
    "dust": "Dust (µg/m³)", "us_aqi": "US AQI", "european_aqi": "European AQI",
    "aerosol_optical_depth": "Aerosol optical depth", "uv_index": "UV index",
    "temperature_2m": "Temperature (°C)", "relative_humidity_2m": "Humidity (%)",
    "dew_point_2m": "Dew point (°C)", "precipitation": "Precipitation (mm)",
    "surface_pressure": "Surface pressure (hPa)", "wind_speed_10m": "Wind speed (km/h)",
    "wind_direction_10m": "Wind direction (°)", "shortwave_radiation": "Solar radiation (W/m²)",
}
HEATMAP_COLUMNS = ["pm2_5", "pm10", "carbon_monoxide", "nitrogen_dioxide", "sulphur_dioxide",
                   "ozone", "temperature_2m", "relative_humidity_2m", "wind_speed_10m", "dust"]
HEATMAP_LABELS = {"pm2_5":"PM2.5","pm10":"PM10","carbon_monoxide":"CO","nitrogen_dioxide":"NO₂",
                  "sulphur_dioxide":"SO₂","ozone":"O₃","temperature_2m":"Temp",
                  "relative_humidity_2m":"Humidity","wind_speed_10m":"Wind","dust":"Dust"}

def label(column):
    return LABELS.get(column, column.replace("_", " ").title())

def read_source(path):
    """Open-Meteo CSV has a metadata header, metadata row and blank line."""
    raw = pd.read_csv(path, skiprows=3, na_values=["NA", "null", "None", ""])
    original_columns = len(raw.columns)
    raw.columns = [re.sub(r"\s*\(.*\)\s*$", "", c).strip().lower() for c in raw.columns]
    stats = {"file": path.name, "raw_rows": len(raw), "raw_columns": original_columns,
             "raw_missing": int(raw.isna().sum().sum()), "exact_duplicates": int(raw.duplicated().sum())}
    raw = raw.drop_duplicates().copy()
    raw["time"] = pd.to_datetime(raw["time"], errors="coerce")
    stats["invalid_timestamps"] = int(raw["time"].isna().sum())
    raw = raw.dropna(subset=["time"])
    stats["duplicate_timestamps"] = int(raw.duplicated("time").sum())
    raw = raw.drop_duplicates("time", keep="first")
    for col in raw.columns.drop("time"):
        raw[col] = pd.to_numeric(raw[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
    stats["rows_after_timestamp_cleaning"] = len(raw)
    return raw, stats

def load_data(data_dir=DATA_DIR):
    air, air_audit = read_source(Path(data_dir) / AIR_FILE)
    weather, weather_audit = read_source(Path(data_dir) / WEATHER_FILE)
    # Left join preserves the primary air-quality sample; weather gaps remain NaN.
    df = air.merge(weather, on="time", how="left", validate="one_to_one", suffixes=("", "_weather"))
    df = df.sort_values("time").reset_index(drop=True)
    invalid = {}
    nonnegative = [c for c in LABELS if c not in ["temperature_2m","dew_point_2m"]]
    for c in nonnegative:
        if c not in df:
            continue
        mask = df[c].lt(0)
        if c == "relative_humidity_2m":
            mask |= df[c].gt(100)
        if c == "wind_direction_10m":
            mask |= df[c].gt(360)
        invalid[c] = int(mask.sum())
        df.loc[mask, c] = np.nan
    months = df["time"].dt.month
    df["season"] = np.select([months.isin([12,1,2]), months.isin([3,4,5]), months.isin([6,7,8])],
                              SEASONS[:3], default="Autumn")
    df["month"] = df["time"].dt.month_name()
    df["weekday"] = df["time"].dt.day_name()
    df["hour"] = df["time"].dt.hour
    df["aqi_band"] = pd.cut(df["us_aqi"], [-0.001,50,100,150,200,300,np.inf],
                           labels=AQI_BANDS, include_lowest=True).astype("string")
    df["aqi_band"] = df["aqi_band"].fillna("Unknown")
    df["time_of_day"] = pd.cut(df["hour"], [-1,5,11,17,23],
                               labels=["Night","Morning","Afternoon","Evening"]).astype("string")
    df["date"] = df["time"].dt.strftime("%Y-%m-%d")
    audit = {"sources": [air_audit, weather_audit], "clean_rows":len(df),
             "clean_columns":len(df.columns), "invalid_values_replaced":invalid,
             "unmatched_weather_rows":int((~df["time"].isin(weather["time"])).sum()),
             "remaining_missing":{k:int(v) for k,v in df.isna().sum().items()},
             "first_timestamp":str(df["time"].min()),"last_timestamp":str(df["time"].max())}
    return df, audit

def metric_columns(df):
    # Include newly added numerical source columns without editing chart logic.
    return [c for c in df.select_dtypes(include="number").columns if c != "hour" and df[c].notna().any()]

def defaults(df):
    return {"start":df["time"].min().date().isoformat(), "end":df["time"].max().date().isoformat(),
            "pm_min":float(df["pm2_5"].min()), "pm_max":float(df["pm2_5"].max()),
            "season":"All seasons", "bands":AQI_BANDS+["Unknown"], "search":"", "metric":"pm2_5"}

def apply_filters(df, options=None):
    """One filter pass; every chart, KPI, and export use the returned frame."""
    opts = defaults(df) | (options or {})
    mask = pd.Series(True, index=df.index)
    start, end = pd.to_datetime(opts["start"]), pd.to_datetime(opts["end"])
    if start > end:
        raise ValueError("Start date cannot be after end date.")
    mask &= df["time"].ge(start) & df["time"].lt(end + pd.Timedelta(days=1))
    lo, hi = float(opts["pm_min"]), float(opts["pm_max"])
    if lo > hi:
        raise ValueError("PM2.5 minimum cannot exceed maximum.")
    mask &= df["pm2_5"].between(lo, hi)
    # Missing PM2.5 records retained only when full slider extent is selected.
    base = defaults(df)
    if lo <= base["pm_min"] and hi >= base["pm_max"]:
        mask |= (df["pm2_5"].isna() & df["time"].ge(start) & df["time"].lt(end+pd.Timedelta(days=1)))
    if opts["season"] != "All seasons":
        mask &= df["season"].eq(opts["season"])
    selected_bands = opts["bands"]
    if not isinstance(selected_bands, list):
        raise ValueError("AQI categories must be a list.")
    mask &= df["aqi_band"].isin(selected_bands)
    term = str(opts["search"]).strip()
    if term:
        search_cols = ["date","season","month","weekday","aqi_band","time_of_day"]
        text = df[search_cols].fillna("").astype(str).agg(" ".join, axis=1)
        mask &= text.str.contains(term, case=False, regex=False)
    return df.loc[mask].copy()

def kpis(df):
    def num(v):
        return round(float(v),2) if pd.notna(v) and np.isfinite(v) else None
    return {"records":len(df), "average_pm25":num(df["pm2_5"].mean()),
            "average_aqi":num(df["us_aqi"].mean()), "min_pm25":num(df["pm2_5"].min()),
            "max_pm25":num(df["pm2_5"].max()),
            "high_aqi_hours":int(df["us_aqi"].gt(150).sum())}
