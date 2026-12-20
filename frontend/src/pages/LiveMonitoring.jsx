import { useLiveReadings, aqiColor, get } from '../api.js'
import { Card, Stat, AQIBadge, LedIndicator, fmtTime, Loading } from '../components/ui.jsx'
import { useEffect, useState } from 'react'

export default function LiveMonitoring() {
  const { latest, connected } = useLiveReadings(8000)
  const [devices, setDevices] = useState({})

  useEffect(() => {
    get('/api/devices').then(d => {
      setDevices(Object.fromEntries(d.devices.map(x => [x.device_id, x])))
    }).catch(() => {})
  }, [latest])

  // latest reading per device
  const perDev = {}
  latest.forEach(r => { if (!perDev[r.device_code]) perDev[r.device_code] = r })
  const rows = Object.values(perDev)

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Live Monitoring</h1>
          <p className="text-sm text-slate-500">Real-time simulated sensor telemetry</p>
        </div>
        <span className={`text-xs px-2 py-1 rounded-full ${connected ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300' : 'bg-slate-200 text-slate-600 dark:bg-slate-800'}`}>
          {connected ? '● Live (WebSocket)' : '○ Polling'}
        </span>
      </div>

      {rows.length === 0 ? <Card><Loading /></Card> : (
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
          {rows.map(r => {
            const dev = devices[r.device_code] || {}
            return (
              <Card key={r.device_code}
                title={`${r.device_code} — ${r.device_code === r.device_code ? (dev.name || r.device_code) : ''}`}
                subtitle={`updated ${fmtTime(r.timestamp)}`}
                right={<LedIndicator state={dev.led_state ? JSON.parse(dev.led_state) : null} />}>
                <div className="flex items-center gap-4">
                  <AQIBadge aqi={r.aqi} category={r.aqi_category} label={r.aqi_label} />
                  <div className="grid grid-cols-2 gap-x-6 gap-y-1.5 text-sm flex-1">
                    <Stat label="PM2.5" value={r.pm2_5} unit="µg/m³" />
                    <Stat label="PM10" value={r.pm10} unit="µg/m³" />
                    <Stat label="PM1.0" value={r.pm1_0} unit="µg/m³" />
                    <Stat label="Temp" value={r.temperature_c} unit="°C" />
                    <Stat label="Humidity" value={r.humidity_pct} unit="%" />
                    <Stat label="Gas proxy" value={r.gas_proxy} unit="" />
                    <Stat label="CO" value={r.co_ppm} unit="ppm" />
                    <Stat label="CO₂" value={r.co2_ppm} unit="ppm" />
                  </div>
                </div>
              </Card>
            )
          })}
        </div>
      )}

      <Card title="Recent Readings Stream" subtitle="latest 50 across all nodes">
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <th className="py-2 pr-3">Time</th><th className="pr-3">Device</th>
                <th className="pr-3">PM2.5</th><th className="pr-3">PM10</th>
                <th className="pr-3">Temp</th><th className="pr-3">Humidity</th>
                <th className="pr-3">Gas</th><th className="pr-3">CO</th>
                <th className="pr-3">CO₂</th><th className="pr-3">AQI</th>
              </tr>
            </thead>
            <tbody>
              {latest.slice(0, 30).map(r => (
                <tr key={r.id} className="border-b border-slate-100 dark:border-slate-800/60">
                  <td className="py-1.5 pr-3 font-mono">{fmtTime(r.timestamp)}</td>
                  <td className="pr-3 font-medium">{r.device_code}</td>
                  <td className="pr-3">{r.pm2_5}</td><td className="pr-3">{r.pm10}</td>
                  <td className="pr-3">{r.temperature_c}</td><td className="pr-3">{r.humidity_pct}</td>
                  <td className="pr-3">{r.gas_proxy}</td><td className="pr-3">{r.co_ppm}</td>
                  <td className="pr-3">{r.co2_ppm}</td>
                  <td className="pr-3 font-semibold" style={{ color: aqiColor(r.aqi_category) }}>{r.aqi}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  )
}
