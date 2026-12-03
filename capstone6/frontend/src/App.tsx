import { FormEvent, useEffect, useState } from "react";

type Device = {
  device_id: string;
  name: string;
  device_type: "router" | "switch" | "server";
  ip_address: string;
  status: "online" | "offline";
};

type LoadState =
  | { kind: "loading" }
  | { kind: "error"; message: string }
  | { kind: "loaded"; devices: Device[] };

const EMPTY_FORM = { name: "", device_type: "router", ip_address: "", status: "offline" };

function isDevice(value: unknown): value is Device {
  if (typeof value !== "object" || value === null) return false;
  const device = value as Record<string, unknown>;
  return typeof device.device_id === "string" && typeof device.name === "string" &&
    (device.device_type === "router" || device.device_type === "switch" || device.device_type === "server") &&
    typeof device.ip_address === "string" && (device.status === "online" || device.status === "offline");
}

async function readDevices(params: URLSearchParams, signal?: AbortSignal): Promise<Device[]> {
  const query = params.toString();
  const response = await fetch(query ? `/devices?${query}` : "/devices", { signal });
  if (!response.ok) throw new Error(`API request failed (HTTP ${response.status}).`);
  const data: unknown = await response.json();
  if (!Array.isArray(data) || !data.every(isDevice)) throw new Error("The API returned an invalid device list.");
  return data;
}

export default function App() {
  const [inventory, setInventory] = useState<LoadState>({ kind: "loading" });
  const [filtered, setFiltered] = useState<LoadState>({ kind: "loading" });
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [deviceType, setDeviceType] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [formError, setFormError] = useState("");
  const [formSuccess, setFormSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function loadFullInventory() {
    try {
      setInventory({ kind: "loading" });
      setInventory({ kind: "loaded", devices: await readDevices(new URLSearchParams()) });
    } catch (error) {
      setInventory({ kind: "error", message: error instanceof Error ? error.message : "Could not load devices." });
    }
  }

  useEffect(() => {
    void loadFullInventory();
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams();
    if (search.trim()) params.set("search", search.trim());
    if (status) params.set("status", status);
    if (deviceType) params.set("device_type", deviceType);

    async function loadFiltered() {
      setFiltered({ kind: "loading" });
      try {
        setFiltered({ kind: "loaded", devices: await readDevices(params, controller.signal) });
      } catch (error) {
        if (!controller.signal.aborted) {
          setFiltered({ kind: "error", message: error instanceof Error ? error.message : "Could not load devices." });
        }
      }
    }
    void loadFiltered();
    return () => controller.abort();
  }, [search, status, deviceType]);

  const allDevices = inventory.kind === "loaded" ? inventory.devices : [];
  const online = allDevices.filter((device) => device.status === "online").length;
  const offline = allDevices.filter((device) => device.status === "offline").length;
  const devices = filtered.kind === "loaded" ? filtered.devices : [];

  function clearFilters() {
    setSearch("");
    setStatus("");
    setDeviceType("");
  }

  async function submitDevice(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError("");
    setFormSuccess("");
    if (!form.name.trim() || !form.ip_address.trim()) {
      setFormError("Device name and IP address are required.");
      return;
    }
    setSubmitting(true);
    try {
      const response = await fetch("/devices", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: form.name.trim(),
          device_type: form.device_type,
          ip_address: form.ip_address.trim(),
          status: form.status,
        }),
      });
      if (!response.ok) {
        const body = await response.json().catch(() => null) as { detail?: string } | null;
        throw new Error(body?.detail || `Registration failed (HTTP ${response.status}).`);
      }
      setFormSuccess("Device registered successfully.");
      setForm(EMPTY_FORM);
      await loadFullInventory();
      setShowForm(false);
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Could not register the device.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="container">
      <header className="header">
        <div>
          <p className="eyebrow">NETWORK OPERATIONS</p>
          <h1>NetPulse</h1>
          <p className="subtitle">Your network inventory at a glance.</p>
        </div>
        <button className="add-button" type="button" onClick={() => { setFormError(""); setShowForm(true); }}>
          <span aria-hidden="true">+</span> Add Device
        </button>
      </header>

      {formSuccess && <p className="success-banner" role="status">{formSuccess}</p>}

      <section aria-label="Device summary" className="cards">
        {[
          { label: "Total Devices", count: allDevices.length, className: "total" },
          { label: "Online Devices", count: online, className: "online" },
          { label: "Offline Devices", count: offline, className: "offline" },
        ].map((card) => (
          <article className={`card ${card.className}`} key={card.label}>
            <h2>{card.label}</h2>
            <p>{inventory.kind === "loaded" ? card.count : "—"}</p>
          </article>
        ))}
      </section>

      <section className="inventory" aria-labelledby="inventory-title">
        <div className="inventory-heading">
          <div>
            <h2 id="inventory-title">Device inventory</h2>
            <p>Current devices reported by NetPulse.</p>
          </div>
        </div>

        <div className="filters" role="search">
          <label className="search-field">
            <span>Search</span>
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Name or IP address" />
          </label>
          <label>
            <span>Status</span>
            <select value={status} onChange={(event) => setStatus(event.target.value)}>
              <option value="">All</option><option value="online">Online</option><option value="offline">Offline</option>
            </select>
          </label>
          <label>
            <span>Device type</span>
            <select value={deviceType} onChange={(event) => setDeviceType(event.target.value)}>
              <option value="">All</option><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option>
            </select>
          </label>
          <button className="clear-button" type="button" onClick={clearFilters}>Clear Filters</button>
        </div>

        {filtered.kind === "loading" && <p className="message" role="status">Loading devices…</p>}
        {filtered.kind === "error" && <p className="message error" role="alert">Unable to load devices. {filtered.message}</p>}
        {filtered.kind === "loaded" && devices.length === 0 && <p className="message" role="status">No devices match the selected filters.</p>}
        {filtered.kind === "loaded" && devices.length > 0 && (
          <div className="table-scroll">
            <table>
              <thead><tr><th scope="col">ID</th><th scope="col">Name</th><th scope="col">Type</th><th scope="col">IP address</th><th scope="col">Status</th></tr></thead>
              <tbody>
                {devices.map((device) => (
                  <tr key={device.device_id}><td className="device-id">{device.device_id}</td><td className="device-name">{device.name}</td><td className="device-type">{device.device_type}</td><td>{device.ip_address}</td><td><span className={`badge ${device.status}`}>{device.status}</span></td></tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {showForm && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setShowForm(false); }}>
          <section className="modal" role="dialog" aria-modal="true" aria-labelledby="add-device-title">
            <div className="modal-heading"><div><p className="eyebrow">DEVICE REGISTRATION</p><h2 id="add-device-title">Add Device</h2></div><button className="icon-button" type="button" aria-label="Close add device form" onClick={() => setShowForm(false)}>×</button></div>
            <form onSubmit={submitDevice}>
              <label><span>Device name</span><input required maxLength={100} value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} placeholder="e.g. Chennai-Edge-Router" /></label>
              <label><span>Device type</span><select value={form.device_type} onChange={(event) => setForm({ ...form, device_type: event.target.value as typeof form.device_type })}><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
              <label><span>IP address</span><input required value={form.ip_address} onChange={(event) => setForm({ ...form, ip_address: event.target.value })} placeholder="192.168.80.10" /></label>
              <label><span>Status</span><select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value as typeof form.status })}><option value="offline">Offline</option><option value="online">Online</option></select></label>
              {formError && <p className="form-error" role="alert">{formError}</p>}
              <div className="form-actions"><button className="cancel-button" type="button" onClick={() => setShowForm(false)}>Cancel</button><button className="submit-button" type="submit" disabled={submitting}>{submitting ? "Adding…" : "Add Device"}</button></div>
            </form>
          </section>
        </div>
      )}
    </main>
  );
}
