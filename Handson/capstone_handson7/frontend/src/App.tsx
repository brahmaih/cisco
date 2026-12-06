import { useDeferredValue, useEffect, useState, type FormEvent } from 'react'
import {
  Activity,
  BellRing,
  ArrowDownUp,
  Check,
  ChevronDown,
  CircleHelp,
  Cpu,
  Database,
  EthernetPort,
  FileStack,
  FilterX,
  Gauge,
  Globe2,
  HardDrive,
  LayoutDashboard,
  LoaderCircle,
  Plus,
  RefreshCw,
  Search,
  Server,
  ShieldCheck,
  X,
} from 'lucide-react'
import { addDevice, getAnalytics, getDevices, type AnalyticsResponse, type Device, type DeviceStatus, type DeviceType, type NewDevice } from './api'

const typeIcons: Record<DeviceType, typeof Server> = {
  router: Globe2,
  switch: EthernetPort,
  server: Server,
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [allDevices, setAllDevices] = useState<Device[]>([])
  const [analytics, setAnalytics] = useState<AnalyticsResponse | null>(null)
  const [analyticsLoading, setAnalyticsLoading] = useState(true)
  const [analyticsError, setAnalyticsError] = useState('')
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<DeviceStatus | ''>('')
  const [deviceType, setDeviceType] = useState<DeviceType | ''>('')
  const [loading, setLoading] = useState(true)
  const [inventoryError, setInventoryError] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState('')
  const [toast, setToast] = useState('')
  const deferredSearch = useDeferredValue(search)
  const hasFilters = Boolean(search || status || deviceType)

  async function refreshSummary() {
    try {
      setAllDevices(await getDevices())
    } catch {
      setInventoryError('Unable to load the full inventory summary.')
    }
  }

  async function refreshAnalytics() {
    setAnalyticsLoading(true)
    setAnalyticsError('')
    try {
      setAnalytics(await getAnalytics())
    } catch {
      setAnalyticsError('Analytics could not be loaded. Check that the NetPulse API is running.')
    } finally {
      setAnalyticsLoading(false)
    }
  }

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setInventoryError('')
    getDevices({ search: deferredSearch, status, device_type: deviceType }, controller.signal)
      .then(setDevices)
      .catch((error: Error) => {
        if (error.name !== 'AbortError') setInventoryError('Inventory could not be loaded. Check that the NetPulse API is running.')
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    return () => controller.abort()
  }, [deferredSearch, status, deviceType])

  useEffect(() => {
    void refreshSummary()
    void refreshAnalytics()
  }, [])

  useEffect(() => {
    if (!toast) return
    const timer = window.setTimeout(() => setToast(''), 3600)
    return () => window.clearTimeout(timer)
  }, [toast])

  function clearFilters() {
    setSearch('')
    setStatus('')
    setDeviceType('')
  }

  async function submitDevice(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setFormError('')
    setSubmitting(true)
    const data = new FormData(event.currentTarget)
    const newDevice: NewDevice = {
      device_id: String(data.get('device_id')).trim(),
      name: String(data.get('name')).trim(),
      device_type: String(data.get('device_type')) as DeviceType,
      ip_address: String(data.get('ip_address')).trim(),
    }
    try {
      const created = await addDevice(newDevice)
      setFormOpen(false)
      setToast(`${created.name} added to inventory`)
      clearFilters()
      setDevices((current) => [...current, created].sort((a, b) => a.device_id.localeCompare(b.device_id, undefined, { numeric: true })))
      await Promise.all([refreshSummary(), refreshAnalytics()])
    } catch (error) {
      setFormError(error instanceof Error ? error.message : 'Device could not be registered.')
    } finally {
      setSubmitting(false)
    }
  }

  const onlineCount = allDevices.filter((device) => device.status === 'online').length
  const offlineCount = allDevices.filter((device) => device.status === 'offline').length
  const totalCount = analytics?.devices.total ?? allDevices.length

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#inventory" aria-label="NetPulse home">
          <span className="brand-mark"><Activity size={21} strokeWidth={2.5} /></span>
          <span>netpulse<span className="brand-period">.</span></span>
        </a>
        <div className="workspace-label">WORKSPACE</div>
        <button className="workspace-switcher" type="button">
          <span className="workspace-glyph">N</span>
          <span className="workspace-name"><b>Northstar IT</b><small>Operations</small></span>
          <ChevronDown size={15} />
        </button>
        <div className="nav-label">MONITOR</div>
        <nav className="side-nav" aria-label="Main navigation">
          <a className="nav-item" href="#overview"><LayoutDashboard size={17} /> Overview</a>
          <a className="nav-item active" href="#inventory"><Cpu size={17} /> Devices <span className="nav-count">{totalCount}</span></a>
          <a className="nav-item" href="#inventory"><Activity size={17} /> Network health</a>
          <a className="nav-item" href="#inventory"><FileStack size={17} /> Activity logs</a>
        </nav>
        <div className="nav-label tools-label">MANAGE</div>
        <nav className="side-nav" aria-label="Management">
          <a className="nav-item" href="#inventory"><Database size={17} /> Sites & locations</a>
          <a className="nav-item" href="#inventory"><ShieldCheck size={17} /> Access control</a>
        </nav>
        <div className="sidebar-bottom">
          <div className="connection-card">
            <span className="connection-icon"><Gauge size={17} /></span>
            <div><b>All systems normal</b><span>Last checked just now</span></div>
            <span className="connection-dot" />
          </div>
          <button type="button" className="help-link"><CircleHelp size={16} /> Help center <span>↗</span></button>
          <div className="profile-row">
            <div className="avatar">AR</div>
            <div className="profile-copy"><b>Alex Rivera</b><span>IT Administrator</span></div>
            <ArrowDownUp size={15} />
          </div>
        </div>
      </aside>

      <main className="main-content" id="inventory">
        <header className="topbar">
          <div className="breadcrumbs"><span>Workspace</span><span className="crumb-slash">/</span><b>Devices</b></div>
          <div className="topbar-right"><span className="live-indicator"><i /> LIVE SYSTEM</span><span className="topbar-divider" /><span className="topbar-date">Operations console</span><div className="top-avatar">AR</div></div>
        </header>

        <div className="page-wrap">
          <section className="page-heading">
            <div>
              <div className="eyebrow"><span className="eyebrow-line" /> NETWORK OPERATIONS</div>
              <h1>Device inventory</h1>
              <p className="page-subtitle">A clear view of every device connected to your network.</p>
            </div>
            <button type="button" className="primary-button" onClick={() => { setFormError(''); setFormOpen(true) }}>
              <Plus size={17} strokeWidth={2.3} /> Add device
            </button>
          </section>

          <section className="metrics" aria-label="Inventory summary">
            <article className="metric-card metric-total">
              <div className="metric-top"><span>Total devices</span><span className="metric-icon icon-slate"><HardDrive size={17} /></span></div>
              <div className="metric-value">{analytics?.devices.total ?? allDevices.length}<span className="metric-unit"> devices</span></div>
              <div className="metric-foot"><span className="metric-bar"><i style={{ width: `${totalCount ? 100 : 0}%` }} /></span><span>in inventory</span></div>
            </article>
            <article className="metric-card metric-online">
              <div className="metric-top"><span>Online</span><span className="metric-icon icon-green"><Activity size={17} /></span></div>
              <div className="metric-value">{analytics?.devices.online ?? onlineCount}<span className="metric-unit"> devices</span></div>
              <div className="metric-foot"><span className="status-mini-dot online-dot" /><span>{totalCount ? Math.round(((analytics?.devices.online ?? onlineCount) / totalCount) * 100) : 0}% of fleet operational</span></div>
            </article>
            <article className="metric-card metric-offline">
              <div className="metric-top"><span>Offline</span><span className="metric-icon icon-coral"><Activity size={17} /></span></div>
              <div className="metric-value">{analytics?.devices.offline ?? offlineCount}<span className="metric-unit"> devices</span></div>
              <div className="metric-foot"><span className="status-mini-dot offline-dot" /><span>{offlineCount ? 'Requires attention' : 'No issues detected'}</span></div>
            </article>
            <article className="metric-note">
              <div className="note-illustration"><span className="note-circle"><Activity size={18} /></span><i /><i /><i /></div>
              <div className="note-content"><b>Network pulse</b><span>Monitoring is active across all registered devices.</span></div>
              <span className="note-live"><i /> ACTIVE</span>
            </article>
          </section>

          <section className="analytics-grid" aria-label="Device and alert analytics">
            <article className="analytics-panel device-analytics">
              <header className="analytics-heading">
                <div><span className="analytics-kicker">FLEET COMPOSITION</span><h2>Device analytics</h2></div>
                <span className="live-tag"><i /> LIVE</span>
              </header>
              {analyticsError ? <div className="analytics-state analytics-error" role="alert">{analyticsError}<button type="button" onClick={() => void refreshAnalytics()} aria-label="Retry analytics"><RefreshCw size={14} /> Retry</button></div> : analyticsLoading && !analytics ? <div className="analytics-state">Loading device analytics...</div> : !analytics?.devices.by_type.length ? <div className="analytics-state">No device records yet.</div> : <>
                <div className="distribution-legend"><span><i className="legend-online" /> Online</span><span><i className="legend-offline" /> Offline</span><span className="legend-total">{analytics.devices.total} total</span></div>
                <div className="type-distribution">
                  {analytics.devices.by_type.map((row) => {
                    const onlineWidth = row.total ? (row.online / row.total) * 100 : 0
                    const offlineWidth = row.total ? (row.offline / row.total) * 100 : 0
                    return <div className="distribution-row" key={row.device_type}>
                      <div className="distribution-label"><b>{row.device_type[0].toUpperCase() + row.device_type.slice(1)}</b><span>{row.online} online · {row.offline} offline</span></div>
                      <div className="distribution-track" role="img" aria-label={`${row.device_type}: ${row.online} online, ${row.offline} offline`}><i className="distribution-online" style={{ width: `${onlineWidth}%` }} /><i className="distribution-offline" style={{ width: `${offlineWidth}%` }} /></div>
                      <span className="distribution-total">{row.total}</span>
                    </div>
                  })}
                </div>
                <div className="distribution-foot"><span>Health by device type</span><span>Online / offline</span></div>
              </>}
            </article>

            <article className="analytics-panel alert-analytics">
              <header className="analytics-heading">
                <div><span className="analytics-kicker">EVENT MONITORING</span><h2>Alert analytics</h2></div>
                <button className="analytics-refresh" type="button" onClick={() => void refreshAnalytics()} disabled={analyticsLoading} title="Refresh analytics" aria-label="Refresh analytics"><RefreshCw size={15} className={analyticsLoading ? 'spin' : ''} /></button>
              </header>
              {analyticsError ? <div className="analytics-state analytics-error" role="alert">{analyticsError}<button type="button" onClick={() => void refreshAnalytics()} aria-label="Retry analytics"><RefreshCw size={14} /> Retry</button></div> : analyticsLoading && !analytics ? <div className="analytics-state">Loading alert analytics...</div> : analytics ? <>
                <div className="alert-summary">
                  <div><span>Total alerts</span><b>{analytics.alerts.total}</b></div>
                  <div><span>Repeat devices</span><b>{analytics.alerts.repeated_devices.length}</b></div>
                  <span className="alert-summary-icon"><BellRing size={17} /></span>
                </div>
                <div className="alert-subheading"><h3>Repeated-alert devices</h3><span>{analytics.alerts.repeated_devices.length} flagged</span></div>
                {analytics.alerts.repeated_devices.length ? <div className="repeat-table-wrap"><table className="repeat-table"><thead><tr><th>DEVICE</th><th>ALERTS</th></tr></thead><tbody>{analytics.alerts.repeated_devices.map((device) => <tr key={device.device_id}><td><b>{device.name}</b><small>{device.device_id}</small></td><td><span className="repeat-count">{device.alert_count}</span></td></tr>)}</tbody></table></div> : <div className="compact-empty">No devices have repeated alerts.</div>}
                <div className="alert-subheading latest-heading"><h3>Latest alerts</h3><span>{analytics.alerts.latest.length} devices</span></div>
                {analytics.alerts.latest.length ? <div className="latest-alert-list">{analytics.alerts.latest.map((alert) => <article className="latest-alert" key={alert.id}>
                  <span className={`severity-mark severity-${alert.severity}`}><BellRing size={14} /></span>
                  <div className="latest-alert-copy"><div className="latest-alert-top"><b>{alert.device_name}</b><time dateTime={alert.created_at}>{new Date(alert.created_at).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })}</time></div><p>{alert.message}</p><span className="alert-category">{alert.category} <i /> {alert.severity}</span></div>
                </article>)}</div> : <div className="compact-empty">No alert records yet.</div>}
              </> : null}
            </article>
          </section>

          <section className="inventory-panel" aria-labelledby="inventory-title">
            <div className="panel-heading">
              <div className="panel-title-wrap"><div className="panel-title-line"><h2 id="inventory-title">All devices</h2><span className="result-count">{devices.length}</span></div><p>Manage and monitor your connected hardware.</p></div>
              <button type="button" className="export-button" title="Device table is sorted by device ID"><ArrowDownUp size={15} /><span>Device ID</span><ChevronDown size={14} /></button>
            </div>
            <div className="filter-toolbar">
              <label className="search-box"><Search size={16} /><input aria-label="Search devices" placeholder="Search name, IP or device ID..." value={search} onChange={(event) => setSearch(event.target.value)} /><kbd>⌘ K</kbd></label>
              <div className="filter-controls">
                <label className="select-wrap"><span className="sr-only">Filter by status</span><select value={status} onChange={(event) => setStatus(event.target.value as DeviceStatus | '')}><option value="">All statuses</option><option value="online">Online</option><option value="offline">Offline</option></select><ChevronDown size={14} /></label>
                <label className="select-wrap type-filter"><span className="sr-only">Filter by device type</span><select value={deviceType} onChange={(event) => setDeviceType(event.target.value as DeviceType | '')}><option value="">All device types</option><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select><ChevronDown size={14} /></label>
                {hasFilters && <button className="clear-button" type="button" onClick={clearFilters}><FilterX size={15} /> Clear filters</button>}
              </div>
            </div>

            {inventoryError && <div className="inline-error" role="alert">{inventoryError}</div>}
            <div className="table-scroll">
              <table className="device-table">
                <thead><tr><th>DEVICE</th><th>TYPE</th><th>IP ADDRESS</th><th>STATUS</th><th className="action-column"><span className="sr-only">Actions</span></th></tr></thead>
                <tbody>
                  {devices.map((device) => {
                    const TypeIcon = typeIcons[device.device_type]
                    return <tr key={device.device_id}>
                      <td><div className="device-cell"><span className={`device-avatar device-${device.device_type.toLowerCase()}`}><TypeIcon size={17} /></span><span className="device-details"><b>{device.name}</b><small>{device.device_id}</small></span></div></td>
                      <td><span className="type-label"><span className={`type-dot type-dot-${device.device_type}`} />{device.device_type[0].toUpperCase() + device.device_type.slice(1)}</span></td>
                      <td><span className="ip-address">{device.ip_address}</span></td>
                      <td><span className={`status-pill status-${device.status}`}><i />{device.status}</span></td>
                      <td className="row-action"><button type="button" aria-label={`More details for ${device.name}`} title="Device details"><ChevronDown size={16} /></button></td>
                    </tr>
                  })}
                </tbody>
              </table>
              {loading && <div className="table-state"><LoaderCircle className="spin" size={21} /> Loading device inventory...</div>}
              {!loading && !inventoryError && devices.length === 0 && <div className="empty-state"><span className="empty-icon"><Search size={21} /></span><b>No devices found</b><span>{hasFilters ? 'Try adjusting your search or filters.' : 'Add a device to start building your inventory.'}</span>{hasFilters && <button type="button" onClick={clearFilters}>Clear filters</button>}</div>}
            </div>
            <footer className="table-footer"><span>Showing <b>{devices.length ? 1 : 0}–{devices.length}</b> of <b>{devices.length}</b> devices</span><span className="updated-label"><i /> Inventory synced</span></footer>
          </section>
          <div className="page-footer"><span>NetPulse Network Management</span><span>API connection <b><i /> Secure</b></span></div>
        </div>
      </main>

      {formOpen && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget && !submitting) setFormOpen(false) }}>
        <section className="device-modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
          <div className="modal-heading"><span className="modal-icon"><Plus size={19} /></span><button className="icon-button" type="button" aria-label="Close dialog" onClick={() => setFormOpen(false)} disabled={submitting}><X size={18} /></button></div>
          <div className="modal-title-area"><span className="eyebrow">DEVICE REGISTRATION</span><h2 id="modal-title">Add a device</h2><p>Register hardware to start monitoring it on your network.</p></div>
          <form onSubmit={submitDevice} className="device-form">
            <label className="form-field"><span>Device ID <b>*</b></span><input name="device_id" placeholder="e.g. RTR-106" minLength={2} maxLength={24} required autoFocus /><small>Use a unique ID for your device.</small></label>
            <label className="form-field"><span>Device name <b>*</b></span><input name="name" placeholder="e.g. Chennai Edge Router" minLength={2} maxLength={80} required /><small>Use a name your team will recognize.</small></label>
            <label className="form-field"><span>Device type <b>*</b></span><div className="form-select"><select name="device_type" defaultValue="router" required><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select><ChevronDown size={16} /></div></label>
            <label className="form-field"><span>IP address <b>*</b></span><input name="ip_address" placeholder="192.168.80.10" inputMode="decimal" required /><small>IPv4 or IPv6 address on your network.</small></label>
            {formError && <div className="form-error" role="alert"><X size={15} />{formError}</div>}
            <div className="form-actions"><button type="button" className="secondary-button" onClick={() => setFormOpen(false)} disabled={submitting}>Cancel</button><button type="submit" className="primary-button" disabled={submitting}>{submitting ? <><LoaderCircle className="spin" size={16} /> Registering...</> : <><Check size={16} /> Register device</>}</button></div>
          </form>
        </section>
      </div>}
      {toast && <div className="toast" role="status"><span><Check size={15} /></span>{toast}</div>}
    </div>
  )
}

export default App