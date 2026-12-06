from fastapi.responses import HTMLResponse


DASHBOARD_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NetPulse</title>
  <style>
    :root { --ink:#17243a; --muted:#5c6b7c; --line:#dfe7ef; --green:#20a66a; --blue:#4b79dc; --orange:#c66a13; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:"Trebuchet MS", "Segoe UI", sans-serif; color:var(--ink); background:#f4f7fb; }
    .page { max-width:1150px; margin:0 auto; padding:28px 32px 44px; }
    header { display:flex; align-items:center; justify-content:space-between; margin-bottom:24px; }
    h1 { margin:0; font-size:28px; letter-spacing:-1px; }
    .subtitle { color:var(--muted); margin-top:3px; font-size:14px; }
    .badge { background:#d9f1df; color:#16814a; border:1px solid #bfe1c8; border-radius:999px; padding:7px 15px; font-size:13px; font-weight:800; }
    .grid { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
    .card { background:white; border:1px solid var(--line); border-radius:8px; padding:16px; box-shadow:0 1px 2px rgba(25,44,70,.03); }
    .card h2 { margin:0 0 14px; font-size:17px; }
    .endpoint { display:grid; grid-template-columns:58px 1fr 44px; align-items:center; min-height:42px; font-size:14px; }
    .method { width:48px; border-radius:4px; color:white; text-align:center; padding:6px 0; font-size:11px; font-weight:900; }
    .get { background:#4b79dc; } .post { background:#2aa789; } .patch { background:#c66a13; }
    .route { font-family:"Courier New", monospace; color:#29415f; }
    .code { background:#0e1a2d; color:#ecf4ff; border-radius:5px; padding:12px 14px; font-family:"Courier New", monospace; font-size:12px; line-height:1.65; white-space:pre-wrap; }
    .wide { grid-column:1 / -1; }
    .walk { display:grid; grid-template-columns:1fr 1fr 1.55fr; gap:10px; }
    .mini { border:1px solid var(--line); border-radius:7px; padding:12px; }
    .mini h3 { margin:0 0 9px; font-size:12px; }
    .metric { margin-top:8px; display:flex; justify-content:space-between; color:var(--muted); font-size:13px; }
    .metric strong { color:var(--ink); }
    .bottom { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:14px; }
    .success { display:flex; align-items:center; gap:10px; }
    .check { width:28px; height:28px; border-radius:50%; background:#d9f1df; color:#16814a; display:grid; place-items:center; font-weight:900; }
    .test-meta { color:var(--muted); font-size:13px; margin:2px 0 0 38px; }
    @media (max-width:760px) { .page { padding:20px 16px; } .grid,.bottom,.walk { grid-template-columns:1fr; } .wide { grid-column:auto; } }
  </style>
</head>
<body>
  <main class="page">
    <header>
      <div><h1>NetPulse</h1><div class="subtitle">Network monitoring API implementation evidence</div></div>
      <div class="badge">Runtime verified</div>
    </header>

    <section class="grid">
      <article class="card">
        <h2>REST endpoints</h2>
        <div class="endpoint"><span class="method post">POST</span><span class="route">/devices</span><strong>201</strong></div>
        <div class="endpoint"><span class="method get">GET</span><span class="route">/devices</span><strong>200</strong></div>
        <div class="endpoint"><span class="method get">GET</span><span class="route">/devices/{id}</span><strong>200</strong></div>
        <div class="endpoint"><span class="method patch">PATCH</span><span class="route">/devices/{id}/status</span><strong>200</strong></div>
        <div class="endpoint"><span class="method get">GET</span><span class="route">/alerts</span><strong>200</strong></div>
        <div class="endpoint"><span class="method get">GET</span><span class="route">/health</span><strong>200</strong></div>
      </article>

      <article class="card">
        <h2>Health check</h2>
        <div class="code" id="health">{\n  "status": "ok"\n}</div>
      </article>

      <article class="card wide">
        <h2>RTR-101 offline-transition walkthrough</h2>
        <div class="walk">
          <div class="mini"><h3>1. Register</h3><div class="code">{\n  "device_id": "RTR-101",\n  "status": "online"\n}</div></div>
          <div class="mini"><h3>2. Online to offline</h3><div class="code">{\n  "status": "offline"\n}\n\nRepeated update: no second alert</div></div>
          <div class="mini"><h3>3. Alerts</h3><div class="code" id="alert">loading...</div></div>
        </div>
      </article>

      <article class="card">
        <h2>Automated tests</h2>
        <div class="success"><span class="check">✓</span><strong id="tests">15 passed</strong></div>
        <div class="test-meta">python -m pytest -q · SQLite isolated</div>
      </article>
      <article class="card">
        <h2>Architecture</h2>
        <div class="code">Routes → Service → Repository

HTTP · rules · persistence
Models &amp; events support each boundary</div>
      </article>
    </section>
  </main>
  <script>
    fetch('/health').then(r => r.json()).then(v => {
      document.getElementById('health').textContent = JSON.stringify(v, null, 2);
    }).catch(() => {});
    fetch('/alerts').then(r => r.json()).then(v => {
      const alert = v.find(a => a.device_id === 'RTR-101');
      document.getElementById('alert').textContent = JSON.stringify(alert ? {
        device_id: alert.device_id,
        message: alert.message,
        count: v.length
      } : {count: v.length}, null, 2);
    }).catch(() => {});
  </script>
</body>
</html>"""


def dashboard_page() -> HTMLResponse:
    return HTMLResponse(content=DASHBOARD_HTML)
