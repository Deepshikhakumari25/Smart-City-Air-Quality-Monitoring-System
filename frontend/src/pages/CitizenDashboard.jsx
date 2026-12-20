import { useEffect, useState } from 'react'
import { get } from '../api.js'
import { Card, AQIBadge, Loading } from '../components/ui.jsx'
import { aqiColor } from '../api.js'

export default function CitizenDashboard() {
  const [data, setData] = useState(null)
  useEffect(() => {
    const load = () => get('/api/citizen/summary').then(setData).catch(() => {})
    load(); const t = setInterval(load, 20000); return () => clearInterval(t)
  }, [])

  if (!data) return <Loading />

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Citizen Dashboard</h1>
        <p className="text-sm text-slate-500">Plain-language air quality info for residents</p>
      </div>

      <Card title="City Air Quality" subtitle="Simulated AQI Estimate — updated live">
        <div className="flex items-center gap-6 flex-wrap">
          <AQIBadge aqi={data.city_aqi_estimate} category={data.city_category}
            label={data.label} size="lg" />
          <div className="text-sm max-w-md">
            <p className="text-slate-700 dark:text-slate-300">{data.advice}</p>
            <p className="text-xs text-slate-500 mt-2">
              Worst affected zone: <b>{data.worst_zone}</b> · Active alerts: {data.active_alerts}
            </p>
            <p className="text-[11px] text-amber-600 dark:text-amber-400 mt-2">
              Simulated estimate for demonstration — not an official pollution reading.
            </p>
          </div>
        </div>
      </Card>

      <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        {data.zones.map(z => (
          <Card key={z.device_id} title={`${z.name}`} subtitle={`${z.device_id} · ${z.zone || ''}`}>
            <div className="flex items-center gap-4">
              <AQIBadge aqi={z.aqi} category={z.category} label={z.aqi_label} />
              <div className="text-sm space-y-1">
                <div>PM2.5: <b>{z.pm2_5 ?? '—'}</b> µg/m³</div>
                <div>PM10: <b>{z.pm10 ?? '—'}</b> µg/m³</div>
                <div className={`text-xs mt-1 ${z.online ? 'text-emerald-600' : 'text-slate-400'}`}>
                  {z.online ? '● Monitoring' : '○ Offline'}
                </div>
              </div>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400 mt-3 border-t border-slate-100 dark:border-slate-800 pt-2">
              {z.advice}
            </p>
          </Card>
        ))}
      </div>
    </div>
  )
}
