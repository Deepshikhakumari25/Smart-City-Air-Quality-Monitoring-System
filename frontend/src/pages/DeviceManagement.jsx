import { useEffect, useState } from 'react'
import { get, post } from '../api.js'
import { Card, Loading, LedIndicator, fmtDateTime } from '../components/ui.jsx'

export default function DeviceManagement() {
  const [devices, setDevices] = useState([])
  const [logs, setLogs] = useState(null)
  const [busy, setBusy] = useState('')

  const load = async () => {
    try { setDevices((await get('/api/devices')).devices) } catch { /* ignore */ }
  }
  useEffect(() => { load(); const t = setInterval(load, 10000); return () => clearInterval(t) }, [])

  const cmd = async (code, command) => {
    setBusy(code)
    try { await post(`/api/devices/${code}/command?command=${command}`); setTimeout(load, 2000) }
    finally { setBusy('') }
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Device Management</h1>
        <p className="text-sm text-slate-500">Virtual ESP32 nodes — health, firmware & commands</p>
      </div>

      <Card title="Registered Nodes">
        {!devices.length ? <Loading /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <th className="py-2 pr-3">ID</th><th className="pr-3">Name</th>
                  <th className="pr-3">Zone</th><th className="pr-3">Status</th>
                  <th className="pr-3">LED</th><th className="pr-3">Buzzer</th>
                  <th className="pr-3">Firmware</th><th className="pr-3">Scenario</th>
                  <th className="pr-3">Last seen</th><th className="pr-3">Commands</th>
                </tr>
              </thead>
              <tbody>
                {devices.map(d => (
                  <tr key={d.device_id} className="border-b border-slate-100 dark:border-slate-800/60">
                    <td className="py-2 pr-3 font-mono font-medium">{d.device_id}</td>
                    <td className="pr-3">{d.name}</td>
                    <td className="pr-3 text-xs">{d.zone}</td>
                    <td className="pr-3">
                      <span className={`text-xs px-2 py-0.5 rounded-full ${d.online ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300' : 'bg-slate-200 text-slate-600 dark:bg-slate-800'}`}>
                        {d.online ? 'Online' : 'Offline'}
                      </span>
                    </td>
                    <td className="pr-3"><LedIndicator state={JSON.parse(d.led_state || '{}')} /></td>
                    <td className="pr-3 text-xs">{d.buzzer ? 'ON' : 'off'}</td>
                    <td className="pr-3 font-mono text-xs">{d.firmware_version}</td>
                    <td className="pr-3 font-mono text-xs">{d.scenario || '—'}</td>
                    <td className="pr-3 text-xs font-mono">{fmtDateTime(d.last_seen)}</td>
                    <td className="pr-3 whitespace-nowrap">
                      {['recover', 'restart'].map(c => (
                        <button key={c} disabled={busy === d.device_id}
                          onClick={() => cmd(d.device_id, c)}
                          className="text-xs text-emerald-600 dark:text-emerald-400 border border-emerald-300 dark:border-emerald-700 rounded px-1.5 py-0.5 mr-1 hover:bg-emerald-50 dark:hover:bg-emerald-500/10 disabled:opacity-40">
                          {c}
                        </button>
                      ))}
                      <button onClick={() => get(`/api/circuit/firmware-logs/${d.device_id}`)
                          .then(setLogs)}
                        className="text-xs text-slate-500 border border-slate-300 dark:border-slate-700 rounded px-1.5 py-0.5">
                        logs
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      {logs && (
        <Card title={`Firmware logs — ${logs.device_id}`} right={
          <button onClick={() => setLogs(null)} className="text-xs text-slate-500">close</button>}>
          <pre className="text-xs bg-slate-950 text-emerald-300 rounded p-3 overflow-x-auto">
            {logs.logs.join('\n')}
          </pre>
          <p className="text-[11px] text-slate-500 mt-2">{logs.note}</p>
        </Card>
      )}
    </div>
  )
}
