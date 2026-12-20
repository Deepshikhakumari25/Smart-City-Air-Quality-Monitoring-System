import { useEffect, useRef, useState, useCallback } from 'react'

const API = '' // proxied by vite

export async function api(path, opts = {}) {
  const res = await fetch(`${API}${path}`, opts)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json()
}

export const get = (p) => api(p)
export const post = (p, body) =>
  api(p, { method: 'POST', headers: { 'Content-Type': 'application/json' },
         body: body ? JSON.stringify(body) : undefined })

// Live data hook: polls REST + subscribes to WebSocket for pushes
export function useLiveReadings(intervalMs = 10000) {
  const [latest, setLatest] = useState([])
  const [connected, setConnected] = useState(false)
  const wsRef = useRef(null)

  const refresh = useCallback(async () => {
    try {
      const d = await get('/api/readings/latest?limit=50')
      setLatest(d.readings)
    } catch (e) { /* backend may be down */ }
  }, [])

  useEffect(() => {
    refresh()
    const t = setInterval(refresh, intervalMs)
    return () => clearInterval(t)
  }, [refresh, intervalMs])

  useEffect(() => {
    // Backend always listens on :8000; works both in dev (vite-style proxy
    // not needed) and when served by the backend itself.
    const ws = new WebSocket(`ws://${location.hostname}:8000/ws`)
    wsRef.current = ws
    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data)
        if (msg.type === 'reading') refresh()
      } catch { /* ignore */ }
    }
    return () => ws.close()
  }, [refresh])

  return { latest, connected, refresh }
}

export const AQI_COLORS = {
  'Good': '#22c55e',
  'Satisfactory': '#84cc16',
  'Moderately Polluted': '#eab308',
  'Poor': '#f97316',
  'Very Poor': '#ef4444',
  'Severe': '#7c3aed',
  'No Data': '#64748b',
}

export function aqiColor(cat) {
  return AQI_COLORS[cat] || '#64748b'
}
