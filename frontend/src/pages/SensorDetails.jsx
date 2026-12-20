import { useEffect, useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts'
import { get } from '../api.js'
import { Card, Stat, AQIBadge, LedIndicator, Loading, fmtTime } from '../components/ui.jsx'

const METRICS = [
  ['pm2_5', 'PM2.5 (µg/m³)', '#22c55e'],
  ['pm10', 'PM10 (µg/m³)', '#0ea5e9'],
  ['pm1_0', 'PM1.0 (µg/m³)', '#a78bfa'],
  ['temperature_c', 'Temp (°C)', '#f97316'],
  ['humidity_pct', 'Humidity (%)', '#38bdf8'],
  ['gas_proxy', 'Gas proxy', '#eab308'],
  ['co_ppm', 'CO (ppm)', '#ef4444'],
  ['co2_ppm', 'CO₂ (ppm)', '#f472b6'],
]

export default function SensorDetails() {
  const { deviceId } = useParams()
  const [device, setDevice] = useState(null)
  const [history, setHistory] = useState([])
  const [hours, setHours] = useState(24)

  const load = async () => {
    try {
      const [d, h] = await Promise.all([
        get(`/api/devices/${deviceId}`),
        get(`/api/readings/${deviceId}/history?hours=${hours}&limit=1000`),
      ])
      setDevice(d)
      setHistory(h.readings.slice().reverse())
    } catch { /* ignore */ }
  }
  useEffect(() => { load() }, [deviceId, hours])
  useEffect(() => { const t = setInterval(load, 15000); return () => clearInterval(t) }, [deviceId, hours])

  const chartData = useMemo(() => history.map(r => ({
    t: fmtTime(r.timestamp), ...Object.fromEntries(METRICS.map(([k]) => [k, r[k]])),
  })), [history])

  if (!device) return <Loading />
  const last = history[history.length - 1] || {}

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h1 className="text-2xl font-bold">{device.device_id} — {device.name}</h1>
          <p className="text-sm text-slate-500">{device.zone} · {device.description}</p>
        </div>
        <div className="flex items-center gap-3">
          <LedIndicator state={device.led_state ? JSON.parse(device.led_state) : null} />
          <span className={`text-xs px-2 py-1 rounded-full ${device.online ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300' : 'bg-slate-200 text-slate-600'}`}>
            {device.online ? 'Online' : 'Offline'}
          </span>
          <select value={hours} onChange={e => setHours(+e.target.value)}
            className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1">
            <option value={1}>1h</option><option value={6}>6h</option>
            <option value={24}>24h</option><option value={72}>3d</option>
            <option value={168}>7d</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 xl:grid-cols-8 gap-3">
        {METRICS.map(([k, label, color]) => (
          <div key={k} className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-3">
            <div className="text-[11px] text-slate-500">{label}</div>
            <div className="text-lg font-bold" style={{ color }}>{last[k] ?? '—'}</div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card title="Simulated AQI Estimate" subtitle={last.aqi_label || ''} className="lg:col-span-1">
          <AQIBadge aqi={last.aqi} category={last.aqi_category} label={last.aqi_label} size="lg" />
          <div className="mt-4 text-xs text-slate-500 space-y-1">
            <div>Firmware: <span className="font-mono">{device.firmware_version}</span></div>
            <div>Scenario: <span className="font-mono">{device.scenario || '—'}</span></div>
            <div>Buzzer: {device.buzzer ? 'ON' : 'OFF'}</div>
            <div>Last seen: {fmtTime(device.last_seen)}</div>
          </div>
        </Card>

        <Card title="Pollutant Trends" subtitle="µg/m³ and ppm" className="lg:col-span-2">
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
              <XAxis dataKey="t" fontSize={10} interval="preserveStartEnd" />
              <YAxis fontSize={10} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              {METRICS.slice(0, 6).map(([k, , c]) => (
                <Line key={k} type="monotone" dataKey={k} stroke={c} dot={false}
                  name={k} strokeWidth={1.5} />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </Card>
      </div>
    </div>
  )
}
