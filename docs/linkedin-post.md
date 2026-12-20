# LinkedIn Post

Thrilled to share my final-year smart-city project: an **AI-Enabled IoT-Based
Smart City Air Quality & Pollution Monitoring System** — built end-to-end as a
fully runnable simulation prototype. Huge thanks to **Umesh sir** for the
guidance and support throughout this project.

🌍 **The problem:** cities need granular, real-time air-quality insight, but
physical sensor networks are expensive and slow to deploy.

💡 **My solution:** a complete IoT + AI pipeline where **five virtual ESP32
nodes** — Residential, Industrial, Traffic Junction, School and Green Zone —
stream simulated sensor telemetry (MQ135 gas proxy, PMS5003 particulates,
DHT22 temp/humidity, virtual CO/CO₂) over **real MQTT** into a FastAPI backend
with PostgreSQL/SQLite persistence.

✨ **What it does:**
• **CPCB-method AQI** — breakpoint tables + sub-index interpolation, honestly
  labelled "Simulated AQI Estimate" (CO₂ and gas proxies excluded)
• **Smart alerts** — configurable thresholds with hysteresis, dedup,
  acknowledgement and virtual RGB LED/buzzer actuation
• **Virtual circuit simulator** — GPIO-level pin mapping (GPIO34/4/16/17/25-27/18),
  virtual ADC/UART, firmware logs, sensor failure & recovery
• **AI analytics** — RandomForest PM2.5/PM10 forecasting (MAE/RMSE evaluated),
  IsolationForest anomaly detection, daily/weekly/monthly trends, pollution heatmap
• **React dashboard** — 15 pages: live monitoring, Leaflet/OpenStreetMap city
  map, sensor details, forecast, anomaly detection, alert center, calibration
  center, citizen dashboard and more

🧪 **Engineering honesty:** every payload is flagged `simulation: true`, the
MQ135 proxy is never treated as a certified pollutant, and all ML trains on
simulated data only. 44 automated tests pass (pytest + Playwright E2E).

🔧 **Stack:** Python · FastAPI · SQLAlchemy · paho-mqtt · scikit-learn ·
pandas · React · Tailwind · Recharts · Leaflet · esbuild-wasm

📦 **GitHub:** https://github.com/Deepshikhakumari25/Smart-City-Air-Quality-Monitoring-System

#SmartCities #IoT #AirQuality #EmbeddedSystems #MQTT #FastAPI #React
#MachineLearning #AQI #StudentProject #Portfolio
