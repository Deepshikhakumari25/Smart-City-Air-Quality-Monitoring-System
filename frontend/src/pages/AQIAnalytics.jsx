import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell, Legend } from 'recharts'
import { get } from '../api.js'
import { Card, Loading } from '../components/ui.jsx'
import { aqiColor } from '../api.js'

const CATEGORY_COLORS = {
  'Good': '#22c55e', 'Satisfactory': '#84cc16',
  'Moderately Polluted': '#eab308', 'Poor': '#f97316',
  'Very Poor': '#ef4444', 'Severe': '#7c3aed',
}

export default function AQIAnalytics() {
  const [stations, setStations] = useState(null)
  const [readings, setReadings] = useState([])
  const [device, setDevice] = useState('')

  const load = async () => {
    try {
      const [s, r] = await Promise.all([
        get('/api/analytics/stations?hours=24'),
        get(`/api/readings/latest?limit=500${device ? `&device_code=${device}` : ''}`),
      ])
      setStations(s); setReadings(r.readings)
    } catch { /* ignore */ }
  }
  useEffect(() => { load(); const t = setInterval(load, 30000); return () => clearInterval(t) }, [device])

  // AQI category distribution from latest readings
  const dist = {}
  readings.forEach(r => {
    const c = r.aqi_category || 'No Data'
    dist[c] = (dist[c] || 0) + 1
  })
  const pieData = Object.entries(dist).map(([name, value]) => ({ name, value }))

  const barData = (stations?.stations || []).map(s => ({
    name: s.device_code, aqi: s.aqi_mean,
  }))

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">AQI Analytics</h1>
          <p className="text-sm text-slate-500">Simulated AQI Estimate — CPCB methodology (PM2.5/PM10/CO only)</p>
        </div>
        <select value={device} onChange={e => setDevice(e.target.value)}
          className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
          <option value="">All devices</option>
          {['AIR-001','AIR-002','AIR-003','AIR-004','AIR-005'].map(d => <option key={d}>{d}</option>)}
        </select>
      </div>

      <div className="grid lg:grid-cols-2 gap-4">
        <Card title="AQI Category Distribution" subtitle="from latest readings">
          {pieData.length === 0 ? <Loading /> : (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={95} label>
                  {pieData.map(p => <Cell key={p.name} fill={CATEGORY_COLORS[p.name] || '#64748b'} />)}
                </Pie>
                <Tooltip /><Legend />
              </PieChart>
            </ResponsiveContainer>
          )}
        </Card>

        <Card title="Station AQI (24h avg)" subtitle="Simulated AQI Estimate">
          {!stations ? <Loading /> : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={barData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis dataKey="name" fontSize={11} />
                <YAxis fontSize={11} domain={[0, 500]} />
                <Tooltip />
                <Bar dataKey="aqi" radius={[4, 4, 0, 0]}>
                  {barData.map((d, i) => (
                    <Cell key={i} fill={aqiColor(d.aqi <= 50 ? 'Good' : d.aqi <= 100 ? 'Satisfactory'
                      : d.aqi <= 200 ? 'Moderately Polluted' : d.aqi <= 300 ? 'Poor'
                      : d.aqi <= 400 ? 'Very Poor' : 'Severe')} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </Card>
      </div>

      <Card title="CPCB Category Reference" subtitle="official bands — displayed values are estimates">
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {[
            ['0–50', 'Good', '#22c55e'], ['51–100', 'Satisfactory', '#84cc16'],
            ['101–200', 'Moderately Polluted', '#eab308'], ['201–300', 'Poor', '#f97316'],
            ['301–400', 'Very Poor', '#ef4444'], ['401–500', 'Severe', '#7c3aed'],
          ].map(([range, name, color]) => (
            <div key={name} className="rounded-lg p-3 text-white" style={{ background: color }}>
              <div className="text-lg font-bold">{range}</div>
              <div className="text-sm">{name}</div>
            </div>
          ))}
        </div>
        <p className="text-xs text-slate-500 mt-3">
          AQI is computed via CPCB sub-index interpolation and the highest valid sub-index.
          CO₂ is excluded (not a CPCB pollutant). The MQ135 gas proxy is not a certified
          pollutant and is excluded from official sub-indices. Full 8-pollutant CPCB
          requirements are not met — all values shown are <b>Simulated AQI Estimates</b>.
        </p>
      </Card>
    </div>
  )
}
