import { useEffect, useState } from 'react'
import { get } from '../api.js'
import { Card } from '../components/ui.jsx'
import CircuitDiagram from '../components/CircuitDiagram.jsx'

export default function CircuitSimulator() {
  const [devices, setDevices] = useState([])
  const [device, setDevice] = useState('AIR-001')
  useEffect(() => {
    get('/api/devices').then(d => {
      setDevices(d.devices)
      if (!device && d.devices.length) setDevice(d.devices[0].device_id)
    }).catch(() => {})
  }, [])

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Virtual Circuit Simulator</h1>
          <p className="text-sm text-slate-500">ESP32 pin mapping, sensors, LEDs, buzzer — fully simulated</p>
        </div>
        <select value={device} onChange={e => setDevice(e.target.value)}
          className="text-sm bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1.5">
          {devices.map(d => <option key={d.device_id} value={d.device_id}>{d.device_id} — {d.name}</option>)}
        </select>
      </div>

      <Card title="Circuit Diagram" subtitle="live LED/buzzer state reflected">
        <CircuitDiagram deviceId={device} />
      </Card>

      <Card title="Pin Mapping Reference">
        <div className="grid md:grid-cols-2 gap-2 text-sm">
          {[
            ['MQ135 AO', 'GPIO34', 'ADC1_CH6 — analog gas proxy'],
            ['DHT22 DATA', 'GPIO4', 'single-wire digital'],
            ['PMS5003 RX/TX', 'GPIO16/17', 'UART2 @ 9600 baud'],
            ['Green LED', 'GPIO25', 'PWM status'],
            ['Yellow LED', 'GPIO26', 'PWM status'],
            ['Red LED', 'GPIO27', 'PWM status'],
            ['Buzzer', 'GPIO18', 'PWM alert tone'],
          ].map(([a, b, c]) => (
            <div key={a} className="flex justify-between bg-slate-50 dark:bg-slate-800/60 rounded px-3 py-2">
              <span className="font-medium">{a}</span>
              <span className="font-mono text-emerald-600 dark:text-emerald-400">{b}</span>
              <span className="text-slate-500 text-xs">{c}</span>
            </div>
          ))}
        </div>
      </Card>

      <Card title="Firmware Behaviour">
        <ul className="text-sm text-slate-600 dark:text-slate-400 list-disc pl-5 space-y-1">
          <li>Virtual ADC: 12-bit (0–4095) on GPIO34 for MQ135 AO</li>
          <li>UART2 framing at 9600 baud for PMS5003 telemetry</li>
          <li>Sensor polling loop with configurable interval</li>
          <li>MQTT publish on <code className="font-mono text-xs">airquality/&#123;id&#125;/data</code> + heartbeat every 30 s</li>
          <li>RGB LED + buzzer driven by computed alert level</li>
          <li>Sensor failure injection & recovery simulation</li>
        </ul>
      </Card>
    </div>
  )
}
