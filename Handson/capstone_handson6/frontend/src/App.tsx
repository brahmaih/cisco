import { useDeferredValue, useEffect, useState, type FormEvent } from 'react'
import {
  Activity,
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
  Search,
  Server,
  ShieldCheck,
  X,
} from 'lucide-react'
import { addDevice, getDevices, type Device, type DeviceStatus, type DeviceType, type NewDevice } from './api'

const typeIcons: Record<DeviceType, typeof Server> = {
  router: Globe2,
  switch: EthernetPort,
  server: Server,
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [allDevices, setAllDevices] = useState<Device[]>([])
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
      await refreshSummary()
    } catch (error) {
      setFormError(error instanceof Error ? error.message : 'Device could not be registered.')
    } finally {
      setSubmitting(false)
    }
  }

  const onlineCount = allDevices.filter((device) => device.status === 'online').length
  const offlineCount = allDevices.filter((device) => device.status === 'offline').length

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
          <a className="nav-item active" href="#inventory"><Cpu size={17} /> Devices <span className="nav-count">{allDevices.length}</span></a>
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
              <div className="metric-value">{allDevices.length}<span className="metric-unit"> devices</span></div>
              <div className="metric-foot"><span className="metric-bar"><i style={{ width: `${allDevices.length ? 100 : 0}%` }} /></span><span>in inventory</span></div>
            </article>
            <article className="metric-card metric-online">
              <div className="metric-top"><span>Online</span><span className="metric-icon icon-green"><Activity size={17} /></span></div>
              <div className="metric-value">{onlineCount}<span className="metric-unit"> devices</span></div>
              <div className="metric-foot"><span className="status-mini-dot online-dot" /><span>{allDevices.length ? Math.round((onlineCount / allDevices.length) * 100) : 0}% of fleet operational</span></div>
            </article>
            <article className="metric-card metric-offline">
              <div className="metric-top"><span>Offline</span><span className="metric-icon icon-coral"><Activity size={17} /></span></div>
              <div className="metric-value">{offlineCount}<span className="metric-unit"> devices</span></div>
              <div className="metric-foot"><span className="status-mini-dot offline-dot" /><span>{offlineCount ? 'Requires attention' : 'No issues detected'}</span></div>
            </article>
            <article className="metric-note">
              <div className="note-illustration"><span className="note-circle"><Activity size={18} /></span><i /><i /><i /></div>
              <div className="note-content"><b>Network pulse</b><span>Monitoring is active across all registered devices.</span></div>
              <span className="note-live"><i /> ACTIVE</span>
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