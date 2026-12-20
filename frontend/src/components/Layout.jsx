import { NavLink, Outlet } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { get } from '../api.js'

const NAV = [
  ['/', 'Overview'], ['/live', 'Live Monitoring'], ['/map', 'City Map'],
  ['/aqi', 'AQI Analytics'], ['/history', 'Historical Trends'],
  ['/forecast', 'Pollution Forecast'], ['/anomalies', 'Anomaly Detection'],
  ['/alerts', 'Alert Center'], ['/circuit', 'Circuit Simulator'],
  ['/enclosure', 'Virtual Enclosure'], ['/calibration', 'Calibration'],
  ['/devices', 'Device Management'], ['/citizen', 'Citizen Dashboard'],
  ['/settings', 'Settings'],
]

export default function Layout() {
  const [dark, setDark] = useState(() => {
    const s = localStorage.getItem('theme')
    return s ? s === 'dark' : true
  })
  const [simBadge, setSimBadge] = useState(true)
  const [online, setOnline] = useState(0)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  }, [dark])

  useEffect(() => {
    const load = async () => {
      try {
        const d = await get('/api/devices')
        setOnline(d.devices.filter(x => x.online).length)
        setSimBadge(d.simulation !== false)
      } catch { setOnline(0) }
    }
    load()
    const t = setInterval(load, 15000)
    return () => clearInterval(t)
  }, [])

  return (
    <div className="min-h-screen bg-slate-100 text-slate-800 dark:bg-slate-950 dark:text-slate-100">
      <aside className="fixed inset-y-0 left-0 w-60 bg-slate-900 text-slate-200 flex flex-col z-20">
        <div className="px-4 py-5 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 font-bold">AQ</div>
            <div>
              <div className="text-sm font-semibold leading-tight">Air Quality Monitor</div>
              <div className="text-[10px] text-slate-400">Smart City IoT System</div>
            </div>
          </div>
        </div>
        <nav className="flex-1 overflow-y-auto py-2">
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'}
              className={({ isActive }) =>
                `block px-4 py-2 text-sm ${isActive
                  ? 'bg-emerald-500/15 text-emerald-300 border-r-2 border-emerald-400'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'}`}>
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="p-3 border-t border-slate-800 text-[10px] text-slate-500">
          {online}/5 nodes online
        </div>
      </aside>

      <div className="pl-60 min-h-screen flex flex-col">
        <header className="sticky top-0 z-10 bg-white/80 dark:bg-slate-900/80 backdrop-blur border-b border-slate-200 dark:border-slate-800 px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            {simBadge && (
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-amber-100 text-amber-800 dark:bg-amber-500/15 dark:text-amber-300 border border-amber-300/50 dark:border-amber-500/30">
                <span className="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse" />
                Virtual Simulation Prototype
              </span>
            )}
            <span className="text-xs text-slate-500 dark:text-slate-400">
              All readings are simulated - not physical measurements
            </span>
          </div>
          <button onClick={() => setDark(!dark)}
            className="px-3 py-1.5 rounded-lg text-sm bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700">
            {dark ? 'Light' : 'Dark'}
          </button>
        </header>
        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
