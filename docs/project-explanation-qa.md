# Project Explanation — Q&A

**Q: What does the system do?**
A: It simulates a smart-city air-quality monitoring network: five virtual
ESP32 nodes publish sensor telemetry over real MQTT; a FastAPI backend
stores readings, computes a CPCB-method AQI estimate, raises alerts, and
serves a React dashboard with analytics, forecasting and anomaly detection.

**Q: Is any data real?**
A: No. Every payload carries `"simulation": true` and is validated at
ingestion. Sensors are mathematical models with noise, drift and failure
behaviour. UI labels say "Simulated AQI Estimate" everywhere.

**Q: Is the AQI official?**
A: No. It uses the CPCB breakpoint/interpolation method on the pollutants
we can estimate (PM2.5, PM10, CO). The full CPCB index needs 8 pollutants,
so results are explicitly labelled estimates, never regulatory values.
CO₂ and the MQ135 gas proxy are excluded from official sub-indices.

**Q: How does MQTT work here?**
A: Nodes publish to `airquality/{id}/{data,status,alerts,commands}`. The
backend embeds an amqtt broker by default (real MQTT on localhost:1883);
Docker Mosquitto + PostgreSQL are provided for a production-like setup.

**Q: How do alerts work?**
A: Configurable demo thresholds produce moderate/high/critical severities
with hysteresis (resolve 10% below threshold), dedup per device+metric,
acknowledgement and resolution via API/UI, virtual LED/buzzer state, and
offline detection after 90 s of silence.

**Q: What ML is used?**
A: scikit-learn RandomForest regressors forecast PM2.5/PM10 (MAE/RMSE on a
chronological split) and an IsolationForest flags anomalies — all trained
on simulated data only.

**Q: Why esbuild-wasm instead of Vite?**
A: This machine's Application Control policy blocks native Node binaries
(rollup/esbuild `.node`/`.exe`). esbuild-wasm is pure WebAssembly/JS and
works; the output is a standard static bundle.

**Q: How do I run it?**
A: `py -m pip install -r requirements.txt`, `npm --prefix frontend install`,
`npm --prefix frontend run build`, then `scripts\start_all.bat` (or the two
commands in the README). Dashboard at http://localhost:8000.

**Q: What is NOT included?**
A: Physical hardware, certified calibration, real regulatory monitoring,
authentication/authorisation, external notification services, and large
hosted LLMs (intentionally excluded).
