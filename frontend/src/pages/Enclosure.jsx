import { Card } from '../components/ui.jsx'
import EnclosureView from '../components/EnclosureView.jsx'

export default function Enclosure() {
  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Virtual Enclosure</h1>
        <p className="text-sm text-slate-500">Mechanical layout, airflow and maintenance access (simulated)</p>
      </div>
      <Card title="Enclosure Layout" subtitle="top-down view — sensors in inlet zone, ESP32 centre-rear">
        <EnclosureView />
      </Card>
      <div className="grid md:grid-cols-3 gap-4">
        <Card title="Sensor Placement">
          <ul className="text-sm space-y-1 text-slate-600 dark:text-slate-400">
            <li><b>MQ135</b> — upper-left inlet zone, direct ambient sampling</li>
            <li><b>PMS5003</b> — lower-left inlet zone, aspirated sample path</li>
            <li><b>DHT22</b> — upper-right, shaded to reduce solar bias</li>
            <li><b>ESP32</b> — centre-rear, isolated from heat sources</li>
          </ul>
        </Card>
        <Card title="Airflow Design">
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Passive convection draws air through lower-left vents across the sensor
            chamber and exhausts at the upper vent. A simulated fan assist can be
            enabled for faster response in dusty conditions.
          </p>
        </Card>
        <Card title="Maintenance Access">
          <ul className="text-sm space-y-1 text-slate-600 dark:text-slate-400">
            <li>Rear clip-on access panel</li>
            <li>Sensor cleaning interval: 30 days</li>
            <li>MQ135 AO accessible via TP1/TP2 test pads</li>
            <li>Calibration reminders tracked in Calibration Center</li>
          </ul>
        </Card>
      </div>
    </div>
  )
}
