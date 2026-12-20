import { useEffect, useState } from 'react'
import { get } from '../api.js'
import { Card, Loading } from '../components/ui.jsx'

export default function AnomalyDetection() {
  const [data, setData] = useState(null)
  const [trained, setTrained] = useState(false)

  const load = async () => {
    try {
      const d = await get('/api/analytics/anomalies?limit=100')
      setData(d)
    } catch { /* ignore */ }
  }
  useEffect(() => { load(); const t = setInterval(load, 30000); return () => clearInterval(t) }, [])

  const train = async () => {
    const res = await fetch('/api/analytics/train', { method: 'POST' })
    setTrained(res.ok)
    load()
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Anomaly Detection</h1>
          <p className="text-sm text-slate-500">IsolationForest on simulated telemetry features</p>
        </div>
        <button onClick={train}
          className="px-3 py-1.5 text-sm rounded-lg bg-emerald-600 text-white hover:bg-emerald-500">
          Train / Retrain
        </button>
      </div>

      <Card title="Detected Anomalies" subtitle="readings flagged as unusual vs. learned distribution">
        {!data ? <Loading /> : data.note ? (
          <div className="text-sm text-slate-500">
            {data.note}. Click "Train / Retrain" after enough readings accumulate.
          </div>
        ) : (
          <>
            <p className="text-xs text-slate-500 mb-2">Checked {data.checked} recent readings — {data.anomalies.length} anomalies</p>
            {data.anomalies.length === 0 ? <div className="text-sm text-emerald-600">No anomalies detected</div> : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                      <th className="py-2 pr-3">Time</th><th className="pr-3">Device</th>
                      <th className="pr-3">PM2.5</th><th className="pr-3">PM10</th>
                      <th className="pr-3">Score</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.anomalies.map((a, i) => (
                      <tr key={i} className="border-b border-slate-100 dark:border-slate-800/60">
                        <td className="py-2 pr-3 font-mono text-xs">{a.ts}</td>
                        <td className="pr-3 font-medium">{a.device_code}</td>
                        <td className="pr-3">{a.pm2_5}</td>
                        <td className="pr-3">{a.pm10}</td>
                        <td className="pr-3 font-mono text-xs">{a.score}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </Card>
    </div>
  )
}
