import { useEffect, useState } from 'react'
import { get } from '../api.js'

// Top-down SVG of the virtual weatherproof enclosure.
export default function EnclosureView() {
  const [model, setModel] = useState(null)
  useEffect(() => { get('/api/circuit/enclosure').then(setModel).catch(() => {}) }, [])
  if (!model) return <div className="text-slate-400 text-sm">Loading…</div>

  const W = 120, H = 80
  return (
    <div>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full max-w-xl mx-auto bg-slate-800 rounded-xl border border-slate-600">
        {/* case */}
        <rect x="4" y="4" width="112" height="72" rx="4" fill="#1e293b" stroke="#64748b" strokeWidth="1" />
        {/* vents */}
        {[20, 26, 32].map(y => (
          <rect key={y} x="8" y={y} width="10" height="2" fill="#0ea5e9" opacity="0.7" />
        ))}
        {[52, 58, 64].map(y => (
          <rect key={y} x="8" y={y} width="10" height="2" fill="#0ea5e9" opacity="0.7" />
        ))}
        {/* sun shield lip */}
        <rect x="4" y="4" width="112" height="8" rx="4" fill="#334155" opacity="0.8" />
        <text x="60" y="9.5" fontSize="3" fill="#94a3b8" textAnchor="middle">sun shield</text>

        {/* components */}
        {model.components.map(c => (
          <g key={c.name}>
            <rect x={c.x - 6} y={c.y - 4} width="12" height="8" rx="1"
              fill={c.name.includes('ESP32') ? '#1e3a8a' : '#064e3b'}
              stroke="#34d399" strokeWidth="0.5" />
            <text x={c.x} y={c.y + 1} fontSize="2.6" fill="#e2e8f0" textAnchor="middle">
              {c.name.split(' ')[0]}
            </text>
            <text x={c.x} y={c.y + 9} fontSize="1.8" fill="#94a3b8" textAnchor="middle">
              {c.position.split(',')[0]}
            </text>
          </g>
        ))}

        {/* airflow path */}
        <path d="M 13 30 Q 40 60 60 45 T 105 30" stroke="#22d3ee" strokeWidth="0.5"
          fill="none" strokeDasharray="2 1.5" markerEnd="url(#arr2)" />
        <defs>
          <marker id="arr2" markerWidth="6" markerHeight="6" refX="5" refY="3"
            orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#22d3ee" /></marker>
        </defs>
        <text x="70" y="70" fontSize="2.4" fill="#22d3ee">convective airflow path (simulated)</text>
      </svg>

      <div className="mt-3 grid md:grid-cols-2 gap-3 text-sm">
        <div className="bg-slate-100 dark:bg-slate-800 rounded-lg p-3">
          <div className="font-semibold text-slate-700 dark:text-slate-200 mb-1">Mechanical</div>
          <div className="text-xs text-slate-600 dark:text-slate-400 space-y-0.5">
            <div>Dimensions: {model.dimensions_mm.w}×{model.dimensions_mm.h}×{model.dimensions_mm.d} mm (virtual)</div>
            <div>Material: {model.material}</div>
            <div>Rating: {model.ip_rating}</div>
            <div>Access: {model.maintenance.access_panel}</div>
            <div>Sensor cleaning: every {model.maintenance.sensor_cleaning_interval_days} days</div>
          </div>
        </div>
        <div className="bg-slate-100 dark:bg-slate-800 rounded-lg p-3">
          <div className="font-semibold text-slate-700 dark:text-slate-200 mb-1">Airflow & Placement</div>
          <div className="text-xs text-slate-600 dark:text-slate-400 space-y-0.5">
            <div>{model.airflow.intake}</div>
            <div>{model.airflow.note}</div>
            <div>{model.sun_shield}</div>
            <div className="pt-1 text-amber-600 dark:text-amber-400">
              {model.maintenance.calibration_access}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
