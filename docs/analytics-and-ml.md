# Analytics & ML

All analytics run over **simulated** readings stored in the `readings` table.

## Aggregates (`backend/app/analytics.py`)

- **Daily / weekly / monthly** stats (`/api/analytics/daily|weekly|monthly`):
  per-period means of PM1/PM2.5/PM10, temp, humidity, gas proxy, CO, CO₂ and
  AQI estimate, with dominant AQI category. Optional `device_code` filter.
- **Station comparison** (`/api/analytics/stations?hours=`): per-node mean/max
  PM2.5, PM10, AQI, temp, CO₂ and reading counts.
- **Heatmap** (`/api/analytics/heatmap`): hour-of-day × day-of-week mean PM2.5
  matrix rendered as a colour grid in the frontend.
- **CSV export**: `/api/readings/export.csv?hours=&device_code=`.
- **Offline report**: `py -m analytics.report --hours 24 --out report.txt`.

## Machine learning (`backend/app/forecasting.py`, `ml/train_model.py`)

- **PM2.5 / PM10 forecasting** — `RandomForestRegressor` (60 trees, depth 8)
  using features: PM1, PM10(or PM2.5), temp, humidity, gas proxy, CO, CO₂,
  hour-of-day, day-of-week. Chronological 80/20 train/test split; reports
  **MAE** and **RMSE** per target. `POST /api/analytics/train` (or
  `py -m ml.train_model`) fits and persists `ml/models/{pm2_5,pm10}_model.pkl`.
- **Prediction** — `GET /api/analytics/forecast?horizon=N&device_code=` uses
  the latest reading's features; naive autoregressive stepping for N steps.
- **Anomaly detection** — `IsolationForest` (contamination 0.05) over the
  feature space; `GET /api/analytics/anomalies` flags outliers with scores.

## Evaluation

MAE/RMSE are computed on the held-out 20% test split (never trained on).
Example training report is returned by `POST /api/analytics/train` and shown
in the Forecast page.

## Data honesty

Model cards and UI labels state that training data is simulated; forecasts
are indicative, not regulatory predictions. TensorFlow Lite was intentionally
skipped — scikit-learn models are small (<1 MB) and sufficient here.
