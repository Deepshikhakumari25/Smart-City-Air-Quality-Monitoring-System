import { aqiColor } from '../api.js'

export function Card({ title, subtitle, children, className = '', right }) {
  return (
    <div className={`bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm ${className}`}>
      {(title || right) && (
        <div className="flex items-center justify-between px-5 pt-4 pb-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-200">{title}</h3>
            {subtitle && <p className="text-xs text-slate-500">{subtitle}</p>}
          </div>
          {right}
        </div>
      )}
      <div className="p-5 pt-2">{children}</div>
    </div>
  )
}

export function Stat({ label, value, unit, color = 'text-slate-800 dark:text-slate-100' }) {
  return (
    <div>
      <div className="text-xs text-slate-500 dark:text-slate-400">{label}</div>
      <div className={`text-xl font-bold ${color}`}>
        {value ?? '—'}{unit && <span className="text-xs font-normal text-slate-500 ml-1">{unit}</span>}
      </div>
    </div>
  )
}

export function AQIBadge({ aqi, category, label, size = 'md' }) {
  const color = aqiColor(category)
  const pad = size === 'lg' ? 'px-4 py-2 text-lg' : 'px-2.5 py-1 text-sm'
  return (
    <div className="flex flex-col items-center">
      <div className={`${pad} rounded-lg font-bold text-white`} style={{ background: color }}>
        {aqi ?? '—'}
      </div>
      <div className="text-xs mt-1" style={{ color }}>{category || 'No Data'}</div>
      {label && <div className="text-[10px] text-slate-400 mt-0.5">{label}</div>}
    </div>
  )
}

export function LedIndicator({ state }) {
  // state: {"green":0/1,"yellow":0/1,"red":0/1}
  const colors = { green: '#22c55e', yellow: '#eab308', red: '#ef4444' }
  return (
    <div className="flex gap-1">
      {['red', 'yellow', 'green'].map(k => (
        <span key={k} className="w-3 h-3 rounded-full border border-slate-600"
          style={{ background: state?.[k] ? colors[k] : '#1e293b',
                   boxShadow: state?.[k] ? `0 0 6px ${colors[k]}` : 'none' }} />
      ))}
    </div>
  )
}

export function SeverityBadge({ severity }) {
  const map = {
    moderate: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-500/15 dark:text-yellow-300',
    high: 'bg-orange-100 text-orange-800 dark:bg-orange-500/15 dark:text-orange-300',
    critical: 'bg-red-100 text-red-800 dark:bg-red-500/15 dark:text-red-300',
  }
  return (
    <span className={`px-2 py-0.5 rounded text-xs font-medium ${map[severity] || map.moderate}`}>
      {severity}
    </span>
  )
}

export function Loading() {
  return <div className="text-slate-400 text-sm py-8 text-center">Loading…</div>
}

export function fmtTime(ts) {
  if (!ts) return '—'
  return new Date(ts * 1000).toLocaleTimeString()
}

export function fmtDateTime(ts) {
  if (!ts) return '—'
  return new Date(ts * 1000).toLocaleString()
}
