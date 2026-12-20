import { useEffect, useState } from 'react'
import { get, post } from '../api.js'
import { Card, Loading, fmtDateTime } from '../components/ui.jsx'

const SENSORS = ['MQ135', 'PMS5003', 'DHT22']

export default function CalibrationCenter() {
  const [devices, setDevices] = useState([])
  const [cals, setCals] = useState([])
  const [form, setForm] = useState({ device_code: 'AIR-001', sensor: 'PMS5003', reference_value: '' })
  const [msg, setMsg] = useState('')

  const load = async () => {
    try {
      const [d, c] = await Promise.all([
        get('/api/devices'), get('/api/calibration?limit=100'),
      ])
      setDevices(d.devices); setCals(c.calibrations)
    } catch { /* ignore */ }
  }
  useEffect(() => { load() }, [])

  const submit = async (e) => {
    e.preventDefault()
    setMsg('')
    try {
      const r = await post('/api/calibration', {
        device_code: form.device_code, sensor: form.sensor,
        reference_value: parseFloat(form.reference_value),
      })
      setMsg(`Calibration recorded — offset ${r.calibration.offset}`)
      load()
    } catch (err) { setMsg(`Error: ${err.message}`) }
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Calibration Center</h1>
        <p className="text-sm text-slate-500">Virtual calibration records — not certified physical calibration</p>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card title="New Calibration" className="lg:col-span-1">
          <form onSubmit={submit} className="space-y-3 text-sm">
            <div>
              <label className="text-xs text-slate-500">Device</label>
              <select value={form.device_code}
                onChange={e => setForm({ ...form, device_code: e.target.value })}
                className="mt-1 w-full bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
                {devices.map(d => <option key={d.device_id} value={d.device_id}>{d.device_id} — {d.name}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-500">Sensor</label>
              <select value={form.sensor}
                onChange={e => setForm({ ...form, sensor: e.target.value })}
                className="mt-1 w-full bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
                {SENSORS.map(s => <option key={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-500">Reference value (from reference instrument)</label>
              <input type="number" step="any" required value={form.reference_value}
                onChange={e => setForm({ ...form, reference_value: e.target.value })}
                className="mt-1 w-full bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5" />
            </div>
            <button className="w-full py-2 rounded-lg bg-emerald-600 text-white hover:bg-emerald-500 text-sm">
              Record Calibration
            </button>
            {msg && <p className="text-xs text-slate-500">{msg}</p>}
          </form>
          <p className="text-[11px] text-amber-600 dark:text-amber-400 mt-3">
            Offset = reference − simulated reading. These records support
            maintenance scheduling; they do not certify physical accuracy.
          </p>
        </Card>

        <Card title="Calibration History" className="lg:col-span-2">
          {!cals.length ? <Loading /> : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                    <th className="py-2 pr-3">Time</th><th className="pr-3">Device</th>
                    <th className="pr-3">Sensor</th><th className="pr-3">Reference</th>
                    <th className="pr-3">Simulated</th><th className="pr-3">Offset</th>
                    <th className="pr-3">AQI before→after</th><th className="pr-3">Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {cals.map(c => (
                    <tr key={c.id} className="border-b border-slate-100 dark:border-slate-800/60">
                      <td className="py-2 pr-3 font-mono text-xs">{fmtDateTime(c.created_at)}</td>
                      <td className="pr-3 font-medium">{c.device_code}</td>
                      <td className="pr-3">{c.sensor}</td>
                      <td className="pr-3">{c.reference_value}</td>
                      <td className="pr-3">{c.simulated_value}</td>
                      <td className="pr-3 font-semibold text-emerald-600 dark:text-emerald-400">{c.offset}</td>
                      <td className="pr-3 text-xs">{c.before_aqi ?? '—'} → {c.after_aqi ?? '—'}</td>
                      <td className="pr-3 text-xs text-slate-500 max-w-[200px] truncate">{c.notes}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </div>
    </div>
  )
}
