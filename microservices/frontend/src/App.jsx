import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowDownRight,
  ArrowUpRight,
  Building2,
  ChevronRight,
  CircleAlert,
  Command,
  Search,
  Users,
  X,
} from "lucide-react";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/$/, "");

async function getJson(path) {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Keep the HTTP status message when the gateway does not return JSON.
    }
    throw new Error(message);
  }
  return response.json();
}

function initials(name = "") {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();
}

function App() {
  const [employees, setEmployees] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [activeDepartment, setActiveDepartment] = useState("all");
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState("");

  const loadDirectory = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [employeeData, departmentData] = await Promise.all([
        getJson("/employees"),
        getJson("/departments"),
      ]);
      setEmployees(employeeData);
      setDepartments(departmentData);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDirectory();
  }, [loadDirectory]);

  const departmentById = useMemo(
    () => new Map(departments.map((department) => [department.id, department])),
    [departments],
  );

  const visibleEmployees = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();
    return employees.filter((employee) => {
      const department = departmentById.get(employee.department_id);
      const matchesDepartment =
        activeDepartment === "all" ||
        String(employee.department_id) === activeDepartment;
      const matchesQuery =
        !normalizedQuery ||
        employee.name.toLowerCase().includes(normalizedQuery) ||
        String(employee.id).includes(normalizedQuery) ||
        department?.name.toLowerCase().includes(normalizedQuery);
      return matchesDepartment && matchesQuery;
    });
  }, [activeDepartment, departmentById, employees, query]);

  async function openEmployee(employee) {
    setSelectedEmployee(null);
    setDetailError("");
    setDetailLoading(true);
    try {
      setSelectedEmployee(await getJson(`/employees/${employee.id}`));
    } catch (requestError) {
      setDetailError(requestError.message);
    } finally {
      setDetailLoading(false);
    }
  }

  const selectedDepartment = selectedEmployee?.department;
  const departmentName = (id) => departmentById.get(id)?.name || "Unassigned";
  const gatewayStatus = loading
    ? "Connecting to API gateway"
    : error
      ? "API gateway unavailable"
      : "Connected to API gateway";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" aria-label="People and Teams home">
          <span className="brand-mark"><Command size={19} strokeWidth={2.5} /></span>
          <span>northstar<span className="brand-period">.</span></span>
        </a>

        <div className="workspace-label">WORKSPACE</div>
        <nav className="navigation" aria-label="Main navigation">
          <a className="nav-item active" href="#directory">
            <Users size={18} />
            <span>People</span>
            <span className="nav-count">{employees.length}</span>
          </a>
          <a
            className="nav-item"
            href="#departments"
            onClick={() => setActiveDepartment("all")}
          >
            <Building2 size={18} />
            <span>Departments</span>
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-note">
            <span className={`service-dot ${error ? "offline" : loading ? "connecting" : ""}`} />
            <span>{gatewayStatus}</span>
          </div>
          <div className="sidebar-footer">
            <div className="mini-avatar">NS</div>
            <div className="profile-copy">
              <strong>Northstar team</strong>
              <span>Organization</span>
            </div>
            <ChevronRight size={16} className="profile-chevron" />
          </div>
        </div>
      </aside>

      <main className="main-content" id="directory">
        <header className="topbar">
          <div className="breadcrumbs">
            <span>Workspace</span><ChevronRight size={14} /><strong>People</strong>
          </div>
          <div className="topbar-right">
            <span className="gateway-status"><span className={`service-dot ${error ? "offline" : loading ? "connecting" : ""}`} /> {loading ? "Connecting" : error ? "Gateway unavailable" : "Gateway online"}</span>
            <div className="user-avatar">JD</div>
          </div>
        </header>

        <section className="page-content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">YOUR ORGANIZATION</div>
              <h1>People &amp; teams</h1>
              <p className="page-description">Get to know the people behind the work.</p>
            </div>
            <button className="refresh-button" onClick={loadDirectory} disabled={loading}>
              <span className={loading ? "refresh-icon spinning" : "refresh-icon"}>↻</span>
              Refresh directory
            </button>
          </div>

          <section className="stats-grid" aria-label="Organization overview">
            <article className="stat-card">
              <div className="stat-top"><span>Total people</span><span className="stat-icon people-icon"><Users size={17} /></span></div>
              <div className="stat-value">{loading ? "—" : employees.length}</div>
              <div className="stat-foot"><span className="trend-up"><ArrowUpRight size={14} /> Active</span><span>in your organization</span></div>
            </article>
            <article className="stat-card">
              <div className="stat-top"><span>Departments</span><span className="stat-icon dept-icon"><Building2 size={17} /></span></div>
              <div className="stat-value">{loading ? "—" : departments.length}</div>
              <div className="stat-foot"><span className="trend-neutral"><ArrowDownRight size={14} /> Teams</span><span>working together</span></div>
            </article>
            <article className="stat-card featured-stat">
              <div className="featured-shape shape-one" />
              <div className="featured-shape shape-two" />
              <div className="stat-top"><span>People spotlight</span><span className="spotlight-spark">✳</span></div>
              <div className="spotlight-copy">Great work<br />starts <em>together.</em></div>
              <div className="spotlight-foot">Explore your directory <ArrowUpRight size={14} /></div>
            </article>
          </section>

          <section className="directory-section">
            <div className="section-heading">
              <div>
                <h2>Directory</h2>
                <p>Browse people and discover their teams.</p>
              </div>
              <div className="directory-meta"><span className="online-dot" /> Live data</div>
            </div>

            <div className="filter-bar">
              <label className="search-box">
                <Search size={17} />
                <input
                  type="search"
                  placeholder="Search people or teams..."
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  aria-label="Search people or teams"
                />
                {query && <button className="clear-search" onClick={() => setQuery("")} aria-label="Clear search"><X size={15} /></button>}
              </label>
              <div className="filter-divider" />
              <div className="department-filters" aria-label="Filter by department">
                <button className={activeDepartment === "all" ? "filter-chip selected" : "filter-chip"} onClick={() => setActiveDepartment("all")}>All people</button>
                {departments.map((department) => (
                  <button
                    className={activeDepartment === String(department.id) ? "filter-chip selected" : "filter-chip"}
                    key={department.id}
                    onClick={() => setActiveDepartment(String(department.id))}
                  >
                    {department.name}
                  </button>
                ))}
              </div>
            </div>

            {error ? (
              <div className="state-card error-state" role="alert">
                <span className="state-icon"><CircleAlert size={20} /></span>
                <div><strong>Couldn’t load your directory</strong><p>{error}. Check that the API gateway and services are running, then try again.</p></div>
                <button className="retry-button" onClick={loadDirectory}>Try again</button>
              </div>
            ) : loading ? (
              <div className="people-grid" aria-label="Loading directory">
                {[1, 2, 3].map((item) => <div className="person-card skeleton-card" key={item}><div className="skeleton skeleton-avatar" /><div className="skeleton-lines"><div className="skeleton skeleton-name" /><div className="skeleton skeleton-line" /></div></div>)}
              </div>
            ) : visibleEmployees.length ? (
              <div className="people-grid">
                {visibleEmployees.map((employee, index) => (
                  <button className="person-card" key={employee.id} onClick={() => openEmployee(employee)}>
                    <span className={`person-avatar avatar-${index % 5}`}>{initials(employee.name)}</span>
                    <span className="person-info">
                      <strong>{employee.name}</strong>
                      <span className="person-role">{departmentName(employee.department_id)} team</span>
                      <span className="person-id">Employee #{employee.id}</span>
                    </span>
                    <span className="card-arrow"><ArrowUpRight size={16} /></span>
                  </button>
                ))}
              </div>
            ) : (
              <div className="state-card empty-state">
                <span className="state-icon"><Search size={19} /></span>
                <div><strong>No people found</strong><p>Try another name or choose a different department.</p></div>
                <button className="retry-button" onClick={() => { setQuery(""); setActiveDepartment("all"); }}>Clear filters</button>
              </div>
            )}
            {!loading && !error && (
              <div className="results-caption">
                Showing <strong>{visibleEmployees.length}</strong> of <strong>{employees.length}</strong> people
              </div>
            )}
          </section>

          <section className="teams-section" id="departments">
            <div className="teams-heading">
              <div><h2>Departments</h2><p>Good things happen when teams connect.</p></div>
              <span className="teams-count">{departments.length} teams</span>
            </div>
            <div className="teams-grid">
              {departments.map((department, index) => {
                const count = employees.filter((person) => person.department_id === department.id).length;
                return (
                  <button
                    className="team-card"
                    key={department.id}
                    onClick={() => { setActiveDepartment(String(department.id)); document.getElementById("directory").scrollIntoView({ behavior: "smooth" }); }}
                  >
                    <span className={`team-icon team-icon-${index % 3}`}><Building2 size={18} /></span>
                    <span className="team-copy"><strong>{department.name}</strong><span>{count} {count === 1 ? "person" : "people"}</span></span>
                    <ChevronRight size={17} className="team-chevron" />
                  </button>
                );
              })}
            </div>
          </section>

          <footer className="page-footer"><span>Made for people, powered by your microservices.</span><span>People &amp; Teams <span className="brand-period">●</span></span></footer>
        </section>
      </main>

      {(selectedEmployee || detailLoading || detailError) && (
        <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) { setSelectedEmployee(null); setDetailError(""); } }}>
          <section className="employee-modal" role="dialog" aria-modal="true" aria-labelledby="employee-title">
            <button className="modal-close" onClick={() => { setSelectedEmployee(null); setDetailError(""); }} aria-label="Close employee details"><X size={18} /></button>
            {detailLoading ? (
              <div className="modal-loading"><span className="spinner" /><p>Loading employee details...</p></div>
            ) : detailError ? (
              <div className="modal-error" role="alert"><CircleAlert size={22} /><h2>Details unavailable</h2><p>{detailError}</p><button className="retry-button" onClick={() => { const employee = employees.find((person) => person.id === Number(selectedEmployee?.employee_id)); if (employee) openEmployee(employee); else setDetailError(""); }}>Close</button></div>
            ) : selectedEmployee && (
              <>
                <div className="modal-cover" />
                <div className="modal-profile">
                  <div className="modal-avatar">{initials(selectedEmployee.employee_name)}</div>
                  <span className="profile-status"><span className="online-dot" /> Active</span>
                  <h2 id="employee-title">{selectedEmployee.employee_name}</h2>
                  <p className="modal-subtitle">{selectedDepartment?.name || "Department"} team</p>
                  <div className="detail-list">
                    <div className="detail-row"><span className="detail-label">Employee ID</span><strong>#{selectedEmployee.employee_id}</strong></div>
                    <div className="detail-row"><span className="detail-label">Department</span><strong>{selectedDepartment?.name || "Unavailable"}</strong></div>
                    <div className="detail-row"><span className="detail-label">Department ID</span><strong>{selectedDepartment?.id ?? "Unavailable"}</strong></div>
                  </div>
                  <p className="detail-source">Employee details retrieved through the API gateway.</p>
                </div>
              </>
            )}
          </section>
        </div>
      )}
    </div>
  );
}

export default App;
