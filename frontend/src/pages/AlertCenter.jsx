import { useEffect, useState } from 'react'
import { get, post } from '../api.js'
import { Card, Loading, SeverityBadge, fmtDateTime } from '../components/ui.jsx'

export default function AlertCenter() {
  const [alerts, setAlerts] = useState([])
  const [status, setStatus] = useState('')
  const [summary, setSummary] = useState(null)

  const load = async () => {
    try {
      const [a, s] = await Promise.all([
        get(`/api/alerts${status ? `?status=${status}` : ''}&limit=200`),
        get('/api/alerts/summary'),
      ])
      setAlerts(a.alerts); setSummary(s.summary)
    } catch { /* ignore */ }
  }
  useEffect(() => { load(); const t = setInterval(load, 10000); return () => clearInterval(t) }, [status])

  const act = async (id, action) => { await post(`/api/alerts/${id}/${action}`); load() }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Alert Center</h1>
        <p className="text-sm text-slate-500">Threshold breaches with hysteresis, cooldown & dedup (demo thresholds)</p>
      </div>

      {summary && (
        <div className="grid grid-cols-3 md:grid-cols-6 gap-3">
          {[['Active', summary.active, 'text-red-500'], ['Acknowledged', summary.acknowledged, 'text-yellow-500'],
            ['Resolved', summary.resolved, 'text-emerald-500'],
            ['Critical', summary.by_severity?.critical || 0, 'text-red-600'],
            ['High', summary.by_severity?.high || 0, 'text-orange-500'],
            ['Moderate', summary.by_severity?.moderate || 0, 'text-yellow-600']].map(([l, v, c]) => (
            <Card key={l}><div className="text-xs text-slate-500">{l}</div>
              <div className={`text-2xl font-bold ${c}`}>{v}</div></Card>
          ))}
        </div>
      )}

      <Card title="Alerts" right={
        <select value={status} onChange={e => setStatus(e.target.value)}
          className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1">
          <option value="">All statuses</option>
          <option value="active">Active</option>
          <option value="acknowledged">Acknowledged</option>
          <option value="resolved">Resolved</option>
        </select>}>
        {!alerts.length ? <Loading /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <th className="py-2 pr-3">Time</th><th className="pr-3">Device</th>
                  <th className="pr-3">Metric</th><th className="pr-3">Value</th>
                  <th className="pr-3">Threshold</th><th className="pr-3">Severity</th>
                  <th className="pr-3">Status</th><th className="pr-3">Message</th><th></th>
                </tr>
              </thead>
              <tbody>
                {alerts.map(a => (
                  <tr key={a.id} className="border-b border-slate-100 dark:border-slate-800/60">
                    <td className="py-2 pr-3 font-mono text-xs">{fmtDateTime(a.created_at)}</td>
                    <td className="pr-3 font-medium">{a.device_id}</td>
                    <td className="pr-3 font-mono text-xs">{a.metric}</td>
                    <td className="pr-3">{a.value}</td>
                    <td className="pr-3 text-slate-500">{a.threshold}</td>
                    <td className="pr-3"><SeverityBadge severity={a.severity} /></td>
                    <td className="pr-3 text-xs">{a.status}</td>
                    <td className="pr-3 text-xs text-slate-500 max-w-xs truncate">{a.message}</td>
                    <td className="pr-3 whitespace-nowrap">
                      {a.status === 'active' && (
                        <button onClick={() => act(a.id, 'acknowledge')}
                          className="text-xs text-emerald-600 dark:text-emerald-400 mr-2">Ack</button>)}
                      {a.status !== 'resolved' && (
                        <button onClick={() => act(a.id, 'resolve')}
                          className="text-xs text-slate-500">Resolve</button>)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  )
}
