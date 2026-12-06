import { useEffect, useState } from 'react'
import './App.css'

type Device = {
  id: number | string
  name: string
  device_type: string
  ip_address: string
  status: 'online' | 'offline' | string
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadDevices = async () => {
      try {
        const response = await fetch('/devices')
        if (!response.ok) throw new Error(`API returned ${response.status}`)
        setDevices(await response.json())
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : 'Unable to load devices')
      } finally {
        setLoading(false)
      }
    }
    loadDevices()
  }, [])

  const online = devices.filter((device) => device.status === 'online').length
  const offline = devices.filter((device) => device.status === 'offline').length

  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true"><span /></span>
          <span>NetPulse</span>
        </div>
        <div className="live-status"><span /> Live network</div>
      </header>

      <section className="content" aria-labelledby="dashboard-title">
        <div className="title-row">
          <div>
            <p className="eyebrow">NETWORK OVERVIEW</p>
            <h1 id="dashboard-title">Device Dashboard</h1>
          </div>
          <button className="refresh-button" type="button" onClick={() => window.location.reload()}>
            <span aria-hidden="true">&#8635;</span> Refresh
          </button>
        </div>

        <div className="summary-grid" aria-label="Device summary">
          <article className="summary-card"><div><p>Total Devices</p><strong>{loading ? '—' : devices.length}</strong></div><span className="card-icon total">▦</span></article>
          <article className="summary-card"><div><p>Online Devices</p><strong>{loading ? '—' : online}</strong></div><span className="card-icon online">●</span></article>
          <article className="summary-card"><div><p>Offline Devices</p><strong>{loading ? '—' : offline}</strong></div><span className="card-icon offline">●</span></article>
        </div>

        <section className="inventory" aria-labelledby="inventory-title">
          <div className="inventory-header">
            <div><p className="eyebrow">DEVICE INVENTORY</p><h2 id="inventory-title">All Devices</h2></div>
            {!loading && !error && <span className="device-count">{devices.length} devices</span>}
          </div>

          {loading && <div className="state" role="status">Loading devices...</div>}
          {error && <div className="state error" role="alert">Could not load devices: {error}</div>}
          {!loading && !error && devices.length === 0 && <div className="state">No devices found.</div>}

          {!loading && !error && devices.length > 0 && (
            <div className="table-wrap">
              <table>
                <thead><tr><th>ID</th><th>Device Name</th><th>Type</th><th>IP Address</th><th>Status</th></tr></thead>
                <tbody>{devices.map((device) => (
                  <tr key={String(device.id)}>
                    <td className="device-id">{String(device.id)}</td>
                    <td className="device-name">{device.name}</td>
                    <td><span className="type-badge">{device.device_type}</span></td>
                    <td className="ip-address">{device.ip_address}</td>
                    <td><span className={`status-badge ${device.status}`}><span />{device.status}</span></td>
                  </tr>
                ))}</tbody>
              </table>
            </div>
          )}
        </section>
      </section>
    </main>
  )
}

export default App
