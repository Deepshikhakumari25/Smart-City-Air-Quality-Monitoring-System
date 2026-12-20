import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts'
import { get } from '../api.js'
import { Card, Loading } from '../components/ui.jsx'

const SERIES = [
  ['pm2_5', 'PM2.5', '#22c55e'], ['pm10', 'PM10', '#0ea5e9'],
  ['temperature_c', 'Temp°C', '#f97316'], ['humidity_pct', 'Humidity', '#38bdf8'],
  ['gas_proxy', 'Gas proxy', '#eab308'], ['co2_ppm', 'CO₂', '#f472b6'],
  ['aqi', 'AQI est.', '#a78bfa'],
]

export default function HistoricalTrends() {
  const [period, setPeriod] = useState('daily')
  const [device, setDevice] = useState('')
  const [data, setData] = useState(null)

  const load = async () => {
    try {
      const params = device ? `&device_code=${device}` : ''
      const d = await get(`/api/analytics/${period}?${period === 'daily' ? 'days=14' : period === 'weekly' ? 'weeks=8' : 'months=6'}${params}`)
      setData(d)
    } catch { setData(null) }
  }
  useEffect(() => { load() }, [period, device])

  const chartData = (data?.periods || []).map((p, i) => {
    const row = { period: new Date(p).toLocaleDateString() }
    Object.entries(data.metrics).forEach(([m, vals]) => { row[m] = vals[i] })
    return row
  })

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h1 className="text-2xl font-bold">Historical Trends</h1>
          <p className="text-sm text-slate-500">Aggregated simulated readings</p>
        </div>
        <div className="flex gap-2">
          <select value={device} onChange={e => setDevice(e.target.value)}
            className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
            <option value="">All devices</option>
            {['AIR-001','AIR-002','AIR-003','AIR-004','AIR-005'].map(d => <option key={d}>{d}</option>)}
          </select>
          <div className="flex rounded-lg overflow-hidden border border-slate-300 dark:border-slate-700">
            {['daily', 'weekly', 'monthly'].map(p => (
              <button key={p} onClick={() => setPeriod(p)}
                className={`px-3 py-1.5 text-sm capitalize ${period === p ? 'bg-emerald-600 text-white' : 'bg-white dark:bg-slate-800'}`}>
                {p}
              </button>
            ))}
          </div>
        </div>
      </div>

      <Card title={`${period} averages`} subtitle="simulated data">
        {!data ? <Loading /> : chartData.length === 0 ? <Loading /> : (
          <ResponsiveContainer width="100%" height={380}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
              <XAxis dataKey="period" fontSize={10} />
              <YAxis fontSize={10} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              {SERIES.map(([k, name, c]) => (
                <Line key={k} type="monotone" dataKey={k} name={name} stroke={c}
                  dot={false} strokeWidth={1.5} connectNulls />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )}
      </Card>

      <Card title="Pollution Heatmap" subtitle="hour-of-day × day-of-week mean PM2.5 (µg/m³)">
        <HeatmapTable />
      </Card>
    </div>
  )
}

function HeatmapTable() {
  const [hm, setHm] = useState(null)
  useEffect(() => { get('/api/analytics/heatmap?hours=168').then(setHm).catch(() => {}) }, [])
  if (!hm || !hm.matrix?.length) return <Loading />
  const max = Math.max(...hm.matrix.flat().filter(v => v > 0), 1)
  return (
    <div className="overflow-x-auto">
      <table className="text-[10px]">
        <thead>
          <tr>
            <th className="pr-1 text-left text-slate-500">Day\Hr</th>
            {hm.hours.map(h => <th key={h} className="px-0.5 text-slate-500">{h}</th>)}
          </tr>
        </thead>
        <tbody>
          {hm.matrix.map((row, i) => (
            <tr key={i}>
              <td className="pr-1 text-slate-500 font-medium">{hm.days[i]}</td>
              {row.map((v, j) => (
                <td key={j} className="w-4 h-4"
                  style={{ background: `rgba(34,197,94,${v / max})`,
                           outline: v / max > 0.66 ? '1px solid #ef4444' : 'none' }}
                  title={`${hm.days[i]} ${j}:00 — ${v} µg/m³`} />
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-[11px] text-slate-500 mt-2">Green = low PM2.5 · red outline = high. Simulated data.</p>
    </div>
  )
}
