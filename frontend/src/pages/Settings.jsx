import { useEffect, useState } from 'react'
import { get } from '../api.js'
import { Card } from '../components/ui.jsx'

export default function Settings() {
  const [info, setInfo] = useState(null)
  const [cats, setCats] = useState(null)
  useEffect(() => {
    get('/api/system/info').then(setInfo).catch(() => {})
    get('/api/aqi/categories').then(setCats).catch(() => {})
  }, [])

  return (
    <div className="space-y-4 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-sm text-slate-500">System configuration and methodology</p>
      </div>

      <Card title="System Information">
        {info && (
          <div className="text-sm space-y-1 font-mono">
            <div>Name: {info.name}</div>
            <div>Version: {info.version}</div>
            <div>Mode: {info.mode}</div>
            <div>Nodes: {info.components.nodes}</div>
            <div>MQTT: {info.components.mqtt.host}:{info.components.mqtt.port} (embedded broker: {String(info.components.mqtt.embedded_broker)})</div>
            <div>Database: {info.components.database}</div>
            <div>AQI: {info.components.aqi_methodology}</div>
          </div>
        )}
      </Card>

      <Card title="Alert Thresholds (demo values)">
        <p className="text-xs text-slate-500 mb-2">
          Configurable via environment variables. These are demonstration
          thresholds — not universal health standards.
        </p>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-2 text-sm">
          {[
            ['PM2.5 warn/crit', '60 / 100 µg/m³'], ['PM10 warn/crit', '100 / 150 µg/m³'],
            ['CO₂ warn/crit', '800 / 1000 ppm'], ['CO warn/crit', '4 / 9 ppm'],
            ['Gas proxy warn/crit', '150 / 250'], ['Temperature warn/crit', '35 / 40 °C'],
          ].map(([k, v]) => (
            <div key={k} className="bg-slate-50 dark:bg-slate-800/60 rounded px-3 py-2">
              <div className="text-xs text-slate-500">{k}</div>
              <div className="font-mono">{v}</div>
            </div>
          ))}
        </div>
      </Card>

      <Card title="CPCB AQI Categories">
        <div className="space-y-1 text-sm">
          {(cats?.categories || []).map(c => (
            <div key={c.name} className="flex justify-between border-b border-slate-100 dark:border-slate-800 py-1">
              <span>0–{c.max} → {c.name}</span>
            </div>
          ))}
        </div>
        <p className="text-xs text-slate-500 mt-3">
          Sub-index interpolation per CPCB; AQI = highest valid sub-index.
          CO₂ excluded from official AQI. MQ135 gas proxy is not a certified
          pollutant. All displayed values are Simulated AQI Estimates.
        </p>
      </Card>

      <Card title="Data & Compliance">
        <ul className="text-sm text-slate-600 dark:text-slate-400 list-disc pl-5 space-y-1">
          <li>Every payload carries <code className="font-mono text-xs">"simulation": true</code></li>
          <li>Readings are synthetic — no physical sensor measurements</li>
          <li>MQTT transport is real (Eclipse Mosquitto protocol) over localhost</li>
          <li>AQI shown is an estimate, not a regulatory certification</li>
          <li>Calibrations are virtual records for maintenance planning</li>
        </ul>
      </Card>
    </div>
  )
}
