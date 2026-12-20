import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import CityMap from '../components/CityMap.jsx'
import { Card, Loading } from '../components/ui.jsx'
import { get, aqiColor } from '../api.js'

export default function CityMapPage() {
  const [stations, setStations] = useState(null)
  useEffect(() => {
    const load = () => get('/api/analytics/stations?hours=1')
      .then(setStations).catch(() => {})
    load(); const t = setInterval(load, 20000); return () => clearInterval(t)
  }, [])

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Smart City Map</h1>
        <p className="text-sm text-slate-500">OpenStreetMap view of all monitoring nodes</p>
      </div>
      <Card title="Node Locations" subtitle="Marker colour = current AQI category">
        <CityMap height={520} />
      </Card>
      <Card title="Station Comparison (last hour)" subtitle="Simulated averages">
        {!stations ? <Loading /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <th className="py-2 pr-4">Station</th><th className="pr-4">PM2.5 avg</th>
                  <th className="pr-4">PM2.5 max</th><th className="pr-4">PM10 avg</th>
                  <th className="pr-4">AQI avg</th><th className="pr-4">Temp</th>
                  <th className="pr-4">CO₂</th><th className="pr-4">Readings</th>
                </tr>
              </thead>
              <tbody>
                {stations.stations.map(s => (
                  <tr key={s.device_code} className="border-b border-slate-100 dark:border-slate-800/60">
                    <td className="py-2 pr-4"><Link className="text-emerald-600 dark:text-emerald-400 font-medium" to={`/sensor/${s.device_code}`}>{s.device_code}</Link></td>
                    <td className="pr-4">{s.pm25_mean}</td><td className="pr-4">{s.pm25_max}</td>
                    <td className="pr-4">{s.pm10_mean}</td>
                    <td className="pr-4 font-semibold" style={{ color: aqiColor(
                      s.aqi_mean <= 50 ? 'Good' : s.aqi_mean <= 100 ? 'Satisfactory'
                      : s.aqi_mean <= 200 ? 'Moderately Polluted' : s.aqi_mean <= 300 ? 'Poor'
                      : s.aqi_mean <= 400 ? 'Very Poor' : 'Severe') }}>{s.aqi_mean}</td>
                    <td className="pr-4">{s.temp_mean}°C</td><td className="pr-4">{s.co2_mean}</td>
                    <td className="pr-4">{s.readings}</td>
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
