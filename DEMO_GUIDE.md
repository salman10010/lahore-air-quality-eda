# Dashboard demonstration and technical walkthrough

## 0:00–1:00 — Introduce the project
"I built a dashboard to investigate historical air pollution and weather in Lahore using Open-Meteo data for January 2024 through December 2025. The primary dataset contains 17,544 hourly rows and 12 columns. After joining weather data and deriving categorical features, I have 27 columns. These are model-grid estimates, not on-site sensor readings."

## 1:00–2:00 — Data preparation
Open the analysis notebook. Explain the CSV metadata preamble, parsing timestamps, numerical conversion and unit cleanup. Show duplicate and missing-value audits: zero were found. The join matches every timestamp. Explain the seasonal and AQI category variables and why extreme valid pollution values are retained rather than discarded.

## 2:00–4:30 — Demonstrate charts
Start the dashboard with `python app.py`. Show all five KPI cards and explain:
- Pie = AQI proportions; histogram = numerical frequency distribution.
- Line = temporal trend; bar = mean by season.
- Scatter = wind and particulate relationship; box plot = median, quartiles and extreme values.
- Heatmap = correlation coefficients; violin = density and spread.
- Area = cumulative count of hours above US AQI 150; count plot = weekday coverage.

Point out winter PM2.5 (109.44 µg/m³) vs spring (41.32 µg/m³) and January 2024's peak monthly mean (149.60 µg/m³). Explain that the correlation between wind speed and PM2.5 is −0.37, an association rather than causation.

## 4:30–6:30 — Demonstrate filters
1. Select Winter: count falls to 4,344.
2. Reset. Select a date range and observe all charts and KPIs update.
3. Change PM2.5 min/max sliders; toggle multiple AQI categories.
4. Search "Friday" or "Winter"; clear search or reset.
5. Change chart metric from PM2.5 to temperature.
6. Enter a nonsense keyword to demonstrate safe empty results; Reset all.
7. Download the filtered CSV.

## 6:30–7:30 — Conclusion
Explain why more than half of the historical modeled hours exceed US AQI 150, and why the project cannot prove causal weather effects or official AQI at a specific location. Summarize code modules: filters.py (clean/filter), charts.py (visualizations), app.py (HTTP server), frontend and notebook.

## Technical questions
- **Why use Pandas?** Efficient dataframes, time parsing, groupby, joins and filtering.
- **Why use NumPy?** Vectorized conditional feature engineering and numeric checks.
- **Why Matplotlib and Seaborn?** Matplotlib provides core plotting; Seaborn offers statistical visualization such as box, violin and correlation heatmap.
- **Pie vs bar?** Pie communicates shares of a whole; bar compares category values.
- **Histogram vs count plot?** Histogram bins a numerical measurement; count plot counts categories.
- **Box vs violin?** Box summarizes quartiles, median and outliers; violin adds estimated distribution density.
- **Heatmap?** Pearson coefficient ranges from −1 to +1 and measures linear association.
- **Why is correlation not causation?** Other factors and confounding may drive an observed relationship.
- **Why not drop outliers?** Extreme particulate values may be meaningful pollution episodes.
- **How are filters linked?** The backend creates one filtered dataframe and sends it to each chart function, KPI calculation and export.
- **Why have no missing values?** Both downloaded series happened to be complete; missing values and duplicate checks were still implemented and documented. Artificial missingness was not introduced.
- **Why not Streamlit?** The dashboard uses Python on the backend and a responsive HTML/JS interactive frontend. The dashboard runs locally with only the mandatory plotting/data libraries.
