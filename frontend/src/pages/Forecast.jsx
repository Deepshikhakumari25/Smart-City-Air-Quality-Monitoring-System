import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts'
import { get, post } from '../api.js'
import { Card, Loading } from '../components/ui.jsx'

export default function Forecast() {
  const [device, setDevice] = useState('')
  const [horizon, setHorizon] = useState(6)
  const [forecast, setForecast] = useState(null)
  const [trainReport, setTrainReport] = useState(null)
  const [history, setHistory] = useState([])
  const [busy, setBusy] = useState(false)

  const load = async () => {
    try {
      const f = await get(`/api/analytics/forecast?horizon=${horizon}${device ? `&device_code=${device}` : ''}`)
      setForecast(f)
      const h = await get(`/api/readings/${device || 'AIR-001'}/history?hours=6&limit=500`)
      setHistory(h.readings)
    } catch { setForecast(null) }
  }
  useEffect(() => { load() }, [device, horizon])

  const train = async () => {
    setBusy(true)
    try { setTrainReport(await post('/api/analytics/train')) } finally { setBusy(false); load() }
  }

  const histData = history.slice(-60).map(r => ({
    t: new Date(r.timestamp * 1000).toLocaleTimeString(), actual: r.pm2_5,
  }))
  const predData = (forecast?.predictions?.pm2_5?.values || []).map((v, i) => ({
    step: `+${(i + 1) * horizon * 5}s`, predicted: v,
  }))

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h1 className="text-2xl font-bold">Pollution Forecast</h1>
          <p className="text-sm text-slate-500">ML prediction (RandomForest) trained on simulated readings</p>
        </div>
        <div className="flex gap-2 items-center">
          <select value={device} onChange={e => setDevice(e.target.value)}
            className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
            <option value="">Latest device</option>
            {['AIR-001','AIR-002','AIR-003','AIR-004','AIR-005'].map(d => <option key={d}>{d}</option>)}
          </select>
          <select value={horizon} onChange={e => setHorizon(+e.target.value)}
            className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
            {[1, 3, 6, 12, 24].map(h => <option key={h} value={h}>{h} steps</option>)}
          </select>
          <button onClick={train} disabled={busy}
            className="px-3 py-1.5 text-sm rounded-lg bg-emerald-600 text-white hover:bg-emerald-500 disabled:opacity-50">
            {busy ? 'Training…' : 'Train Models'}
          </button>
        </div>
      </div>

      {trainReport && (
        <Card title="Training Report" subtitle="simulated training data">
          <pre className="text-xs bg-slate-100 dark:bg-slate-800 rounded p-3 overflow-x-auto">
            {JSON.stringify(trainReport, null, 2)}
          </pre>
        </Card>
      )}

      <div className="grid lg:grid-cols-2 gap-4">
        <Card title="PM2.5 — recent actuals" subtitle="µg/m³">
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={histData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
              <XAxis dataKey="t" fontSize={10} />
              <YAxis fontSize={10} />
              <Tooltip /><Line type="monotone" dataKey="actual" stroke="#22c55e" dot={false} name="PM2.5 actual" />
            </LineChart>
          </ResponsiveContainer>
        </Card>
        <Card title="PM2.5 — forecast" subtitle="next steps">
          {forecast?.predictions?.pm2_5?.error ? <Loading /> : (
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={predData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis dataKey="step" fontSize={10} />
                <YAxis fontSize={10} />
                <Tooltip /><Legend wrapperStyle={{ fontSize: 11 }} />
                <Line type="monotone" dataKey="predicted" stroke="#a78bfa" name="PM2.5 predicted" />
              </LineChart>
            </ResponsiveContainer>
          )}
        </Card>
      </div>

      <Card title="Prediction Detail">
        {!forecast ? <Loading /> : (
          <div className="grid md:grid-cols-2 gap-4 text-sm">
            {['pm2_5', 'pm10'].map(t => (
              <div key={t} className="bg-slate-50 dark:bg-slate-800/60 rounded-lg p-4">
                <div className="font-semibold mb-2 uppercase text-xs text-slate-500">{t} forecast</div>
                {forecast.predictions?.[t]?.error
                  ? <div className="text-slate-400 text-xs">{forecast.predictions[t].error} — click "Train Models"</div>
                  : <div className="flex gap-2 flex-wrap">
                      {forecast.predictions[t].values.map((v, i) => (
                        <span key={i} className="px-2 py-1 rounded bg-emerald-100 dark:bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 text-xs font-mono">
                          +{(i + 1) * horizon * 5}s: {v} µg/m³
                        </span>
                      ))}
                    </div>}
                <div className="text-[11px] text-slate-400 mt-2">
                  Trained on: {forecast.trained_on}. Model: RandomForestRegressor.
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
