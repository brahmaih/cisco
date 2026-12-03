import { useEffect, useState } from "react";

type Device = {
  device_id: string;
  name: string;
  device_type: string;
  ip_address: string;
  status: "online" | "offline";
};

type LoadState =
  | { kind: "loading" }
  | { kind: "error"; message: string }
  | { kind: "loaded"; devices: Device[] };

function isDevice(value: unknown): value is Device {
  if (typeof value !== "object" || value === null) return false;
  const device = value as Record<string, unknown>;
  return (
    typeof device.device_id === "string" &&
    typeof device.name === "string" &&
    typeof device.device_type === "string" &&
    typeof device.ip_address === "string" &&
    (device.status === "online" || device.status === "offline")
  );
}

export default function App() {
  const [state, setState] = useState<LoadState>({ kind: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    async function loadDevices() {
      try {
        const response = await fetch("/devices", { signal: controller.signal });
        if (!response.ok) throw new Error(`API request failed (HTTP ${response.status}).`);
        const data: unknown = await response.json();
        if (!Array.isArray(data) || !data.every(isDevice)) {
          throw new Error("The API returned an invalid device list.");
        }
        setState({ kind: "loaded", devices: data });
      } catch (error) {
        if (!controller.signal.aborted) {
          setState({ kind: "error", message: error instanceof Error ? error.message : "Could not load devices." });
        }
      }
    }
    void loadDevices();
    return () => controller.abort();
  }, []);

  const devices = state.kind === "loaded" ? state.devices : [];
  const online = devices.filter((device) => device.status === "online").length;
  const offline = devices.filter((device) => device.status === "offline").length;

  return (
    <main className="container">
      <header className="header">
        <div>
          <p className="eyebrow">NETWORK OPERATIONS</p>
          <h1>NetPulse</h1>
          <p className="subtitle">Your network inventory at a glance.</p>
        </div>
        <span className="header-label">Device dashboard</span>
      </header>

      <section aria-label="Device summary" className="cards">
        {[
          { label: "Total Devices", count: devices.length, className: "total" },
          { label: "Online Devices", count: online, className: "online" },
          { label: "Offline Devices", count: offline, className: "offline" },
        ].map((card) => (
          <article className={`card ${card.className}`} key={card.label}>
            <h2>{card.label}</h2>
            <p>{state.kind === "loaded" ? card.count : "—"}</p>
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
        {state.kind === "loading" && <p className="message" role="status">Loading devices…</p>}
        {state.kind === "error" && (
          <p className="message error" role="alert">
            Unable to load devices. {state.message} Make sure the FastAPI server is running.
          </p>
        )}
        {state.kind === "loaded" && devices.length === 0 && (
          <p className="message" role="status">No devices found. Add devices or run the seed script.</p>
        )}
        {state.kind === "loaded" && devices.length > 0 && (
          <div className="table-scroll">
            <table>
              <thead>
                <tr><th scope="col">ID</th><th scope="col">Name</th><th scope="col">Type</th><th scope="col">IP address</th><th scope="col">Status</th></tr>
              </thead>
              <tbody>
                {devices.map((device) => (
                  <tr key={device.device_id}>
                    <td className="device-id">{device.device_id}</td>
                    <td className="device-name">{device.name}</td>
                    <td className="device-type">{device.device_type}</td>
                    <td>{device.ip_address}</td>
                    <td><span className={`badge ${device.status}`}>{device.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}
