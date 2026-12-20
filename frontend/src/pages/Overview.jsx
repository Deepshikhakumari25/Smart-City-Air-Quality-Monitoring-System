import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { useLiveReadings, get, aqiColor } from '../api.js'
import { Card, Stat, AQIBadge, Loading } from '../components/ui.jsx'

export default function Overview() {
  const { latest, connected } = useLiveReadings(10000)
  const [citizen, setCitizen] = useState(null)
  const [alerts, setAlerts] = useState(null)

  useEffect(() => {
    const load = () => {
      get('/api/citizen/summary').then(setCitizen).catch(() => {})
      get('/api/alerts?status=active&limit=10').then(setAlerts).catch(() => {})
    }
    load(); const t = setInterval(load, 20000); return () => clearInterval(t)
  }, [])

  const perDev = {}
  latest.forEach(r => { if (!perDev[r.device_code]) perDev[r.device_code] = r })
  const zones = citizen?.zones || Object.values(perDev).map(r => ({
    device_id: r.device_code, aqi: r.aqi, category: r.aqi_category,
    pm2_5: r.pm2_5, name: r.device_code,
  }))

  const sparkData = latest.slice(0, 40).reverse().map(r => ({
    t: new Date(r.timestamp * 1000).toLocaleTimeString(), pm: r.pm2_5,
  }))

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">City Overview Dashboard</h1>
          <p className="text-sm text-slate-500">AI-enabled IoT air quality monitoring — simulated prototype</p>
        </div>
        <span className={`text-xs px-2 py-1 rounded-full ${connected ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300' : 'bg-slate-200 text-slate-600'}`}>
          {connected ? '● Live' : '○ Offline'}
        </span>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card title="City AQI Estimate" subtitle="average across zones"
          className="lg:col-span-1 flex flex-col items-center justify-center">
          {citizen ? (
            <>
              <AQIBadge aqi={citizen.city_aqi_estimate} category={citizen.city_category}
                label={citizen.label} size="lg" />
              <p className="text-xs text-slate-500 mt-3 text-center">{citizen.advice}</p>
              <p className="text-[10px] text-slate-400 mt-1">Worst zone: {citizen.worst_zone}</p>
            </>
          ) : <Loading />}
        </Card>

        <Card title="Zones" subtitle="tap a card for details" className="lg:col-span-2">
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            {zones.map(z => (
              <Link key={z.device_id} to={`/sensor/${z.device_id}`}
                className="rounded-xl border border-slate-200 dark:border-slate-800 p-3 hover:border-emerald-400 transition">
                <div className="text-xs font-mono text-slate-500">{z.device_id}</div>
                <div className="text-sm font-semibold truncate">{z.name || ''}</div>
                <div className="mt-2 text-2xl font-bold" style={{ color: aqiColor(z.category) }}>
                  {z.aqi ?? '—'}
                </div>
                <div className="text-[11px] text-slate-500">{z.category}</div>
                <div className="text-[11px] text-slate-400 mt-1">PM2.5: {z.pm2_5 ?? '—'}</div>
              </Link>
            ))}
          </div>
        </Card>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card title="PM2.5 Live Stream" subtitle="all nodes, recent readings" className="lg:col-span-2">
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={sparkData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
              <XAxis dataKey="t" fontSize={10} />
              <YAxis fontSize={10} />
              <Tooltip />
              <Line type="monotone" dataKey="pm" stroke="#22c55e" dot={false} name="PM2.5" />
            </LineChart>
          </ResponsiveContainer>
        </Card>
        <Card title="Active Alerts" subtitle={`${alerts?.alerts?.length ?? 0} active`}>
          <div className="space-y-2 max-h-56 overflow-y-auto">
            {(alerts?.alerts || []).slice(0, 8).map(a => (
              <div key={a.id} className="flex items-start gap-2 text-xs border-b border-slate-100 dark:border-slate-800 pb-2">
                <span className={`mt-0.5 w-2 h-2 rounded-full shrink-0 ${a.severity === 'critical' ? 'bg-red-500' : a.severity === 'high' ? 'bg-orange-500' : 'bg-yellow-500'}`} />
                <div>
                  <div className="font-medium">{a.device_id} · {a.metric}</div>
                  <div className="text-slate-500">{a.value} (thr {a.threshold}) — {a.severity}</div>
                </div>
              </div>
            ))}
            {!alerts?.alerts?.length && <div className="text-slate-400 text-sm">No active alerts</div>}
          </div>
          <Link to="/alerts" className="text-xs text-emerald-600 dark:text-emerald-400 mt-2 inline-block">Open Alert Center →</Link>
        </Card>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Card><Stat label="Nodes reporting" value={Object.keys(perDev).length} unit="/5" /></Card>
        <Card><Stat label="Avg PM2.5" value={zones.length ? (zones.reduce((a, z) => a + (z.pm2_5 || 0), 0) / zones.length).toFixed(1) : '—'} unit="µg/m³" /></Card>
        <Card><Stat label="Active alerts" value={alerts?.alerts?.length ?? '—'} /></Card>
        <Card><Stat label="Data mode" value="Simulated" color="text-amber-500" /></Card>
      </div>
    </div>
  )
}
