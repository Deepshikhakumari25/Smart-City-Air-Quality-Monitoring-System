import { useEffect, useMemo, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, CircleMarker } from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { get, aqiColor } from '../api.js'

// Fix default marker icons under Vite
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
})

export default function CityMap({ height = 420, showControls = true }) {
  const [devices, setDevices] = useState([])

  const load = async () => {
    try {
      const d = await get('/api/devices')
      setDevices(d.devices)
    } catch { /* ignore */ }
  }
  useEffect(() => {
    load()
    const t = setInterval(load, 15000)
    return () => clearInterval(t)
  }, [])

  const markers = useMemo(() => devices.filter(d => d.latitude && d.longitude), [devices])
  const center = markers.length
    ? [markers.reduce((a, m) => a + m.latitude, 0) / markers.length,
       markers.reduce((a, m) => a + m.longitude, 0) / markers.length]
    : [28.62, 77.21]

  return (
    <MapContainer center={center} zoom={12} style={{ height, width: '100%' }}>
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {markers.map(d => {
        const lr = d.last_reading || {}
        const color = aqiColor(lr.aqi_category)
        return (
          <CircleMarker key={d.device_id}
            center={[d.latitude, d.longitude]}
            radius={14}
            pathOptions={{
              fillColor: color, fillOpacity: 0.85,
              color: d.online ? '#fff' : '#64748b', weight: d.online ? 2 : 1,
            }}>
            <Popup>
              <div className="text-sm">
                <b>{d.device_id} — {d.name}</b><br />
                Zone: {d.zone}<br />
                Status: {d.online ? 'Online' : 'Offline'}<br />
                PM2.5: {lr.pm2_5 ?? '—'} µg/m³<br />
                AQI: {lr.aqi ?? '—'} ({lr.aqi_category || 'No Data'})<br />
                <i>{lr.aqi_label || 'Simulated AQI Estimate'}</i>
              </div>
            </Popup>
          </CircleMarker>
        )
      })}
    </MapContainer>
  )
}
