# Lahore Air Quality Explorer
A reproducible, interactive exploratory data analysis (EDA) dashboard for Lahore’s air pollution and weather from 2024 to 2025. Explore historical hourly pollutant levels, compare seasonal patterns, examine weather associations, and export custom subsets of the data.

**17,544 hourly observations · 27 analytical columns · 10 linked visualizations · 6 filters**

## Research question
How do historical pollutant concentrations vary by time and season in Lahore, and how are they associated with weather variables?

This local dashboard has ten Matplotlib/Seaborn chart types, linked filters, KPI cards and a filtered CSV export. It is built with Python, Pandas, NumPy, Matplotlib, Seaborn and a responsive HTML/CSS/JavaScript frontend. The Python backend uses the standard-library HTTP server. No API key or internet connection is needed after dependencies are installed.

## Quick start
Prerequisites: Python 3.10+ and a web browser.

Open a terminal in the repository root (the folder containing `app.py`).

```bash
python -m pip install -r requirements.txt
python app.py
```

The browser opens at **http://127.0.0.1:8501**. If it does not open automatically, enter that URL manually. Keep the terminal running. Stop with Ctrl+C.

On Windows, if `python` is unavailable, try `py`. If port 8501 is busy:
```bash
python app.py --port 8502
```

Open the executed analysis notebook in VS Code, JupyterLab, or another notebook viewer. To rerun it in Jupyter, install Jupyter separately (`python -m pip install notebook`), then use `jupyter notebook`.

## Browser edition and video

The `docs/` directory contains a server-free browser edition, built from the same cleaned 2024–2025 data. It offers the six linked controls, ten Canvas-based visualizations, summary statistics and CSV export. The Python/Matplotlib application above remains the reference implementation. The browser edition uses a smoothed binned approximation for the violin-shaped density plot and may differ visually from the Seaborn charts.

- [Technical walkthrough video (MP4)](docs/Lahore_Air_Quality_Dashboard_Demo.mp4)
- Regenerate the browser data with `python tools/build_web_data.py`.

## Data provenance and license
- Primary data: **Open-Meteo Air Quality API**, CAMS Global Atmospheric Composition Forecasts, Lahore grid near 31.50° N, 74.30° E. [Documentation](https://open-meteo.com/en/docs/air-quality-api).
- Secondary data: **Open-Meteo Historical Weather API**, Lahore grid near 31.53° N, 74.39° E. [Documentation](https://open-meteo.com/en/docs/historical-weather-api).
- Requested coordinate: 31.5497, 74.3436 (representative Lahore city coordinate, not a personal location). Local time zone Asia/Karachi.
- Coverage: **1 January 2024 00:00 to 31 December 2025 23:00**, hourly.
- Primary file: `data/open-meteo-31.50N74.30E222m.csv` — 17,544 × 12 (air quality).
- Secondary file: `data/open-meteo-31.53N74.39E222m.csv` — 17,544 × 9 (weather).
- Joined table: 17,544 × 27 including 19 numerical source variables, timestamp and seven derived features.
- License: Open-Meteo API data **CC BY 4.0**. [Provider license](https://open-meteo.com/en/license) · [Creative Commons license](https://creativecommons.org/licenses/by/4.0/). Attribution: Open-Meteo; Copernicus Atmosphere Monitoring Service (CAMS); Copernicus Climate Change Service (weather data).
- Downloaded as original CSV files; both provider-generated filenames and bytes are preserved. Changes: metadata preamble removed during reading; units captured in labels, column names normalized, timestamps parsed and joined, and derived categorical/time features created. No raw files modified.
- Both exact requests are listed in `data/SOURCES.md`.

The dataset is **modeled, gridded historical data** rather than direct measurements from a Lahore ground station. CAMS Global has approximately 45-km resolution and 3-hour native temporal resolution; the provider returns hourly data. Weather and air quality grids differ, so the join is temporal, not a claim of precise spatial collocation. The U.S. AQI band names reference [AirNow AQI Basics](https://www.airnow.gov/aqi/aqi-basics/). These are historical model index values, not health advice or a local official AQI alert.

## Data preparation
1. Read raw CSV after metadata preamble; normalize headers and remove embedded unit suffixes.
2. Parse ISO timestamps; coerce numerical inputs and replace non-finite values with missing values.
3. Check exact duplicates, duplicate timestamps and invalid timestamps; remove only if found.
4. Check nonnegative concentrations/index/precipitation/wind values, humidity range 0–100%, and wind direction 0–360°. Preserve temperature/dew-point negatives if present.
5. One-to-one left join on local timestamps; retain all primary air-quality rows and preserve unmatched weather as missing if present.
6. Derive month, weekday, hour, season, time of day, date and US AQI category.
7. Document missingness and retain legitimate high/extreme pollution values. No missing values or duplicates were found in the two source files, so **no synthetic missing data or unjustified imputation** was introduced.

Seasons are conventional meteorological three-month bins: Dec–Feb winter, Mar–May spring, Jun–Aug summer, Sep–Nov autumn. This is an analytical convention, not a precise climatological definition of Lahore's monsoon/smog seasons.

## Dashboard features
All chart functions receive the **same filtered dataframe**; controls recompute every chart, KPI and export. Date range is inclusive of both dates. An empty selection renders empty chart panels and safe KPI placeholders. A reset restores the full data. The metric selector can use any numeric source column, including new valid numeric columns added to the raw files.

| Visualization | Analytical purpose |
|---|---|
| Pie | AQI-category shares, proportions of filtered hours |
| Histogram | Distribution of selected numerical metric and median |
| Line | Mean metric over time; monthly, daily or hourly resolution |
| Bar | Seasonal average of selected metric |
| Scatter | Wind speed versus PM2.5, colored by season; plotted sample max 2,500 points, correlation calculated from all eligible rows |
| Box | Seasonal spread, median, quartiles and outliers |
| Heatmap | Pearson correlations for key air-quality/weather variables; selected metric included where appropriate |
| Area | Cumulative selected hourly records with US AQI > 150, not cumulative concentration/exposure |
| Count | Hourly record counts by weekday |
| Violin | Seasonal probability-density shape of metric (KDE; single-value groups displayed as points) |

## Key findings
Calculated directly using Pandas from the included source files:
- **17,544** matched hourly records, with 100% weather timestamp match.
- Mean PM2.5 **68.53 µg/m³**; range **3.6–365.1 µg/m³**. Mean US AQI **151.45**.
- Winter mean PM2.5 **109.44 µg/m³** versus spring **41.32 µg/m³**, summer **48.39 µg/m³**, autumn **75.72 µg/m³**.
- January 2024 was the highest monthly mean PM2.5 at **149.60 µg/m³**.
- 2024 annual mean PM2.5 was **68.32 µg/m³**, versus **68.75 µg/m³** in 2025.
- **8,829 of 17,544 hours (50.32%)** exceeded US AQI 150.
- Wind speed and PM2.5 had Pearson r ≈ **−0.37**; humidity and PM2.5 r ≈ **+0.45**. PM2.5 and PM10 r ≈ **+0.75**. Associations are not causal evidence.
- Highest hourly PM2.5: **365.1 µg/m³**, on 14 November 2024 at 03:00 PKT.

## Repository structure
```
lahore-air-quality-eda/
├── data/
│   ├── open-meteo-31.50N74.30E222m.csv
│   ├── open-meteo-31.53N74.39E222m.csv
│   └── SOURCES.md
├── notebooks/analysis.ipynb
├── app.py
├── charts.py
├── filters.py
├── static/ (frontend HTML, CSS and JavaScript)
├── tests/test_dashboard.py
├── requirements.txt
├── README.md
├── START_DASHBOARD.bat
├── TEST_REPORT.txt
└── DEMO_GUIDE.md
```

## Testing
```bash
python -m unittest discover -s tests -v
```
Tests validate data dimensions, filter combinations, reset, empty views, KPI statistics and PNG rendering for all ten chart types.

The application is designed for local use. See [`TEST_REPORT.txt`](TEST_REPORT.txt) for the verification results and [`DEMO_GUIDE.md`](DEMO_GUIDE.md) for a technical walkthrough.
