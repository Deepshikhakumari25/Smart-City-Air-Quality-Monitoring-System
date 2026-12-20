import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout.jsx'
import Overview from './pages/Overview.jsx'
import LiveMonitoring from './pages/LiveMonitoring.jsx'
import CityMap from './pages/CityMap.jsx'
import SensorDetails from './pages/SensorDetails.jsx'
import AQIAnalytics from './pages/AQIAnalytics.jsx'
import HistoricalTrends from './pages/HistoricalTrends.jsx'
import Forecast from './pages/Forecast.jsx'
import AnomalyDetection from './pages/AnomalyDetection.jsx'
import AlertCenter from './pages/AlertCenter.jsx'
import CircuitSimulator from './pages/CircuitSimulator.jsx'
import Enclosure from './pages/Enclosure.jsx'
import CalibrationCenter from './pages/CalibrationCenter.jsx'
import DeviceManagement from './pages/DeviceManagement.jsx'
import CitizenDashboard from './pages/CitizenDashboard.jsx'
import Settings from './pages/Settings.jsx'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Overview />} />
        <Route path="/live" element={<LiveMonitoring />} />
        <Route path="/map" element={<CityMap />} />
        <Route path="/sensor/:deviceId" element={<SensorDetails />} />
        <Route path="/aqi" element={<AQIAnalytics />} />
        <Route path="/history" element={<HistoricalTrends />} />
        <Route path="/forecast" element={<Forecast />} />
        <Route path="/anomalies" element={<AnomalyDetection />} />
        <Route path="/alerts" element={<AlertCenter />} />
        <Route path="/circuit" element={<CircuitSimulator />} />
        <Route path="/enclosure" element={<Enclosure />} />
        <Route path="/calibration" element={<CalibrationCenter />} />
        <Route path="/devices" element={<DeviceManagement />} />
        <Route path="/citizen" element={<CitizenDashboard />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
    </Routes>
  )
}
