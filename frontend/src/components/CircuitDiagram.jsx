import { useEffect, useState } from 'react'
import { get } from '../api.js'

// Interactive SVG rendering of the virtual circuit: ESP32 + sensors + GPIO wiring.
export default function CircuitDiagram({ deviceId = 'AIR-001' }) {
  const [model, setModel] = useState(null)
  const [device, setDevice] = useState(null)

  useEffect(() => {
    get('/api/circuit').then(setModel).catch(() => {})
    get(`/api/devices/${deviceId}`).then(setDevice).catch(() => {})
  }, [deviceId])

  if (!model) return <div className="text-slate-400 text-sm">Loading circuit…</div>

  const comp = Object.fromEntries(model.components.map(c => [c.id, c]))
  const W = 100, H = 100

  // Draw wires as straight lines between component centers (conceptual)
  const center = (id) => {
    const c = comp[id]
    return c ? [c.x + c.w / 2, c.y + c.h / 2] : [50, 50]
  }
  const led = device?.led_state ? JSON.parse(device.led_state) : null

  return (
    <div>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full max-w-2xl mx-auto bg-slate-950 rounded-xl border border-slate-700">
        {/* enclosure */}
        <rect x="2" y="2" width="96" height="96" rx="3" fill="none"
          stroke="#475569" strokeWidth="0.6" strokeDasharray="2 1.5" />
        {/* airflow arrows */}
        <path d="M 12 88 Q 30 95 48 90" stroke="#22d3ee" strokeWidth="0.5"
          fill="none" markerEnd="url(#arr)" opacity="0.7" />
        <defs>
          <marker id="arr" markerWidth="6" markerHeight="6" refX="5" refY="3"
            orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#22d3ee" /></marker>
        </defs>
        <text x="30" y="97" fontSize="2.2" fill="#22d3ee">airflow →</text>

        {/* wires */}
        {model.wires.map((w, i) => {
          const [x1, y1] = center(w[0]), [x2, y2] = center(w[1])
          const color = w[4] === 'power' ? '#f59e0b' : w[4] === 'ground' ? '#94a3b8'
            : w[4] === 'uart_rx' || w[4] === 'uart_tx' ? '#a78bfa'
            : w[4] === 'analog_voltage' ? '#34d399' : '#60a5fa'
          return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2}
            stroke={color} strokeWidth="0.4" opacity="0.55" />
        })}

        {/* components */}
        {model.components.map(c => {
          const isMcu = c.type === 'mcu'
          const fill = isMcu ? '#1e3a8a' : c.type === 'sensor' ? '#064e3b'
            : c.type === 'actuator' ? '#7c2d12' : 'none'
          const stroke = isMcu ? '#60a5fa' : c.type === 'sensor' ? '#34d399'
            : c.type === 'actuator' ? '#fb923c' : '#64748b'
          return (
            <g key={c.id}>
              <rect x={c.x} y={c.y} width={c.w} height={c.h} rx="1.5"
                fill={fill} stroke={stroke} strokeWidth={isMcu ? 0.8 : 0.5} />
              <text x={c.x + c.w / 2} y={c.y + c.h / 2 - 1}
                fontSize={c.w > 15 ? 3 : 2.4} fill="#e2e8f0" textAnchor="middle">
                {c.name.split(' ')[0]}
              </text>
              {isMcu && (
                <text x={c.x + c.w / 2} y={c.y + c.h / 2 + 3}
                  fontSize="1.8" fill="#93c5fd" textAnchor="middle">ESP32</text>
              )}
            </g>
          )
        })}

        {/* live LED state on RGB LED */}
        {comp.rgb_led && led && (
          <circle cx={comp.rgb_led.x + comp.rgb_led.w / 2}
            cy={comp.rgb_led.y + comp.rgb_led.h / 2} r="2"
            fill={led.red ? '#ef4444' : led.yellow ? '#eab308' : '#22c55e'}
            opacity="0.9">
            <animate attributeName="opacity" values="0.9;0.4;0.9" dur="1.5s" repeatCount="indefinite" />
          </circle>
        )}
        {/* buzzer waves when active */}
        {device?.buzzer && comp.buzzer && (
          <text x={comp.buzzer.x + comp.buzzer.w / 2} y={comp.buzzer.y - 2}
            fontSize="3" fill="#f97316" textAnchor="middle">♪</text>
        )}
      </svg>

      <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-2 text-xs">
        {Object.entries(model.pin_map).map(([name, p]) => (
          <div key={name} className="bg-slate-100 dark:bg-slate-800 rounded px-2 py-1.5">
            <span className="font-mono text-emerald-600 dark:text-emerald-400">{name}</span>
            <span className="text-slate-500 ml-1">GPIO{p.gpio} · {p.mode}</span>
          </div>
        ))}
      </div>
      <p className="text-[11px] text-slate-500 mt-2">{model.notes?.join(' · ')}</p>
    </div>
  )
}
