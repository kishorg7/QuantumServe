
import { useEffect, useState } from "react";

import {
  Leaf, LayoutDashboard, HandHeart, Users,
  Network, Cpu, BarChart3, History, Info,
  ArrowUpRight, RefreshCw, CheckCircle2,
  Package, Target, Clock, Menu, X,
  Play, Download
} from "lucide-react";

import {
  ResponsiveContainer, BarChart, Bar, XAxis,
  YAxis, CartesianGrid, Tooltip, LineChart, Line
} from "recharts";

import ScenarioBuilder from "./ScenarioBuilder";
import QuantumCircuit, { downloadFile } from "./QuantumCircuit";

import "./App.css";

const API = "http://127.0.0.1:5000/api";

const navigation = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Food Donors", icon: HandHeart },
  { name: "Recipients", icon: Users },
  { name: "Scenario Builder", icon: Package },
  { name: "Distribution Network", icon: Network },
  { name: "Optimization Lab", icon: Cpu },
  { name: "Quantum Analytics", icon: BarChart3 },
  { name: "Experiment History", icon: History },
  { name: "About Project", icon: Info }
];

async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, options);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Request failed");
  }

  return data;
}

async function loadSnapshot() {
  const [dashboard, scenario, history] = await Promise.all([
    request("/dashboard"),
    request("/scenario"),
    request("/history")
  ]);

  return { dashboard, scenario, history };
}

function StatCard({ label, value, icon: Icon, note }) {
  return (
    <article className="stat-card">
      <div className="stat-top">
        <span>{label}</span>
        <div className="stat-icon"><Icon size={20} /></div>
      </div>
      <strong>{value ?? "—"}</strong>
      <small>{note}</small>
    </article>
  );
}

function Panel({ title, subtitle, children }) {
  return (
    <section className="panel">
      <h2>{title}</h2>
      {subtitle && <p className="muted">{subtitle}</p>}
      {children}
    </section>
  );
}

function AllocationTable({ result }) {
  if (!result?.allocations) {
    return <p className="muted">No valid allocation available.</p>;
  }

  if (!result.allocations.length) {
    return <p className="muted">No food batches were allocated.</p>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Donor</th>
            <th>Recipient</th>
            <th>Meals</th>
            <th>Distance</th>
            <th>Travel time</th>
          </tr>
        </thead>
        <tbody>
          {result.allocations.map((item, i) => (
            <tr key={i}>
              <td>{item.donor}</td>
              <td>{item.recipient}</td>
              <td>{item.meals}</td>
              <td>{item.distance_km} km</td>
              <td>{item.travel_time_minutes} min</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function App() {
  const [page, setPage] = useState("Overview");
  const [snapshot, setSnapshot] = useState(null);
  const [result, setResult] = useState(null);
  const [experimentId, setExperimentId] = useState(null);
  const [activeScenario, setActiveScenario] = useState(null);
  const [connected, setConnected] = useState(false);
  const [busy, setBusy] = useState(false);
  const [running, setRunning] = useState("");
  const [error, setError] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);

  const scenario = activeScenario ?? snapshot?.scenario;

  const totalSupply = scenario?.donors.reduce(
    (sum, donor) => sum + donor.meals, 0
  ) ?? 0;

  const totalDemand = scenario?.recipients.reduce(
    (sum, recipient) => sum + recipient.demand, 0
  ) ?? 0;

  const shortage = Math.max(0, totalDemand - totalSupply);

  const requiredQubits =
    (scenario?.donors.length ?? 0) *
    (scenario?.recipients.length ?? 0);

  const experiments = snapshot?.history?.experiments ?? [];

  const classical = result?.classical;
  const quantum = result?.quantum;

  const allocation = quantum?.solution_found
    ? quantum
    : classical;

  useEffect(() => {
    document.title = "QuantumServe | Food Redistribution";

    let active = true;

    loadSnapshot()
      .then((data) => {
        if (active) {
          setSnapshot(data);
          setConnected(true);
        }
      })
      .catch(() => {
        if (active) {
          setConnected(false);
          setError("Unable to connect to Flask. Check Terminal 1.");
        }
      });

    return () => { active = false; };
  }, []);

  function navigate(name) {
    setPage(name);
    setMobileOpen(false);
    window.scrollTo(0, 0);
  }

  async function refresh() {
    setError("");

    try {
      const data = await loadSnapshot();
      setSnapshot(data);
      setConnected(true);
    } catch {
      setConnected(false);
      setError("Unable to refresh data. Check the backend.");
    }
  }

  async function applyScenario(customScenario) {
    if (busy) {
      throw new Error("Finish the current optimization first.");
    }

    const data = await request("/scenario/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(customScenario)
    });

    setActiveScenario(data.scenario);
    setResult(null);
    setExperimentId(null);
    setError("");

    navigate("Optimization Lab");
  }

  async function runOptimization(mode) {
    if (busy || !scenario) return;

    setBusy(true);
    setRunning(mode);
    setError("");
    setResult(null);
    setExperimentId(null);

    navigate("Optimization Lab");

    try {
      const data = await request(`/optimize/${mode}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(scenario)
      });

      setExperimentId(data.experiment_id);

      if (mode === "compare") {
        setResult(data);
      } else if (mode === "classical") {
        setResult({ classical: data.result });
      } else {
        setResult({ quantum: data.result });
      }

      await refresh();

    } catch (err) {
      setError(err.message);

    } finally {
      setBusy(false);
      setRunning("");
    }
  }

  function openExperiment(experiment) {
    if (busy) return;

    setActiveScenario(experiment.scenario);
    setExperimentId(experiment.id);
    setError("");

    if (experiment.algorithm === "Comparison") {
      setResult(experiment.result);
    } else if (experiment.algorithm === "Classical") {
      setResult({ classical: experiment.result });
    } else {
      setResult({ quantum: experiment.result });
    }

    navigate("Optimization Lab");
  }

  function exportResults() {
    if (!result) return;

    const report = {
      application: "QuantumServe",
      experiment_id: experimentId,
      exported_at: new Date().toISOString(),
      scenario,
      results: result,
      disclaimer:
        "Educational research prototype using simulated quantum computing."
    };

    downloadFile(
      `QuantumServe_Experiment_${experimentId ?? "Result"}.json`,
      JSON.stringify(report, null, 2),
      "application/json;charset=utf-8"
    );
  }

  const foodChart = [
    { name: "Available", meals: totalSupply },
    { name: "Required", meals: totalDemand },
    { name: "Shortage", meals: shortage }
  ];

  const energyData = (quantum?.energy_history ?? []).map(
    (energy, i) => ({ iteration: i + 1, energy })
  );

  const summary = [
    ["Available meals", totalSupply],
    ["Required meals", totalDemand],
    ["Food shortage", shortage],
    ["Required qubits", requiredQubits]
  ];

  function renderPage() {
    switch (page) {

      case "Overview":
        return (
          <>
            <section className="hero">
              <div className="hero-copy">

                <span className="eyebrow">
                  QUANTUM FOR SOCIAL GOOD
                </span>

                <h1>Less waste.<br />More nourishment.</h1>

                <p>
                  Connecting surplus food with communities
                  through intelligent quantum-classical optimization.
                </p>

                <button className="primary light"
                  onClick={() => navigate("Optimization Lab")}>
                  Explore optimization <ArrowUpRight size={18} />
                </button>
              </div>

              <div className="hero-art">
                <Leaf size={150} strokeWidth={0.8} />
              </div>
            </section>

            <div className="stats-grid">
              <StatCard label="Available meals" value={totalSupply}
                icon={Package} note="Surplus food supply" />

              <StatCard label="Required meals" value={totalDemand}
                icon={Target} note="Community demand" />

              <StatCard label="Food donors"
                value={scenario?.donors.length}
                icon={HandHeart} note="Active donor network" />

              <StatCard label="Experiments"
                value={snapshot?.dashboard?.total_experiments}
                icon={History} note="Saved in SQLite" />
            </div>

            <div className="two-columns">

              <Panel title="Supply and demand"
                subtitle="Current redistribution scenario">
                <div className="chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={foodChart}>
                      <CartesianGrid strokeDasharray="3 3"
                        vertical={false} stroke="#e3e8df" />
                      <XAxis dataKey="name" />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="meals" fill="#36785b"
                        radius={[8, 8, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Panel>

              <Panel title="How QuantumServe works"
                subtitle="From food availability to optimized allocation">

                {[
                  ["01", "Collect", "Identify available surplus meals."],
                  ["02", "Connect", "Match donors with recipient requirements."],
                  ["03", "Optimize", "Evaluate allocations with classical search and QAOA."],
                  ["04", "Redistribute", "Recommend a valid food allocation."]
                ].map(([number, title, description]) => (
                  <div className="process-row" key={number}>
                    <span className="step-number">{number}</span>
                    <div>
                      <strong>{title}</strong>
                      <p>{description}</p>
                    </div>
                  </div>
                ))}

              </Panel>
            </div>
          </>
        );

      case "Food Donors":
        return (
          <Panel title="Available food donors"
            subtitle="Donor records from the active scenario.">

            <div className="entity-grid">
              {scenario?.donors.map((donor) => (
                <article className="entity-card" key={donor.id}>
                  <HandHeart size={30} />
                  <span className="tag">{donor.id}</span>
                  <h3>{donor.name}</h3>
                  <p>{donor.food_type}</p>
                  <strong>{donor.meals} meals</strong>
                  <small>
                    <Clock size={15} />
                    {donor.pickup_deadline_minutes} min time limit
                  </small>
                </article>
              ))}
            </div>

            <button className="primary"
              style={{ marginTop: "20px" }}
              onClick={() => navigate("Scenario Builder")}>
              Edit food donors <ArrowUpRight size={16} />
            </button>
          </Panel>
        );

      case "Recipients":
        return (
          <Panel title="Recipient organizations"
            subtitle="Community requirements in the active scenario.">

            <div className="entity-grid">
              {scenario?.recipients.map((recipient) => (
                <article className="entity-card" key={recipient.id}>
                  <Users size={30} />
                  <span className="tag">{recipient.id}</span>
                  <h3>{recipient.name}</h3>
                  <p>Food recipient</p>
                  <strong>{recipient.demand} meals</strong>
                  <small>Required food quantity</small>
                </article>
              ))}
            </div>

            <button className="primary"
              style={{ marginTop: "20px" }}
              onClick={() => navigate("Scenario Builder")}>
              Edit recipients <ArrowUpRight size={16} />
            </button>
          </Panel>
        );

      case "Scenario Builder":
        return scenario ? (
          busy ? (
            <Panel title="Optimization in progress">
              <p>Finish the current experiment before editing.</p>
            </Panel>
          ) : (
            <ScenarioBuilder
              scenario={scenario}
              defaultScenario={snapshot.scenario}
              onApply={applyScenario}
            />
          )
        ) : (
          <Panel title="Scenario Builder">
            <p>Connect to the backend to load a scenario.</p>
          </Panel>
        );

      case "Distribution Network":
        return (
          <>
            <Panel title="Donor-recipient distance matrix"
              subtitle="Modeled travel distances in kilometres.">

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Donor</th>
                      {scenario?.recipients.map((r) => (
                        <th key={r.id}>{r.name}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {scenario?.donors.map((d, i) => (
                      <tr key={d.id}>
                        <td>{d.name}</td>
                        {scenario.distance_matrix_km[i].map((km, j) => (
                          <td key={j}>{km} km</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Panel>

            <Panel title="Recommended food connections">
              <AllocationTable result={allocation} />

              {!allocation && (
                <button className="primary"
                  onClick={() => navigate("Optimization Lab")}>
                  Open optimization lab
                </button>
              )}
            </Panel>
          </>
        );

      case "Optimization Lab":
        return (
          <>
            <Panel title="Food redistribution experiment"
              subtitle="Run either algorithm or compare both using the active dataset.">

              <div className="scenario-summary">
                {summary.map(([label, value]) => (
                  <div key={label}>
                    <small>{label}</small>
                    <strong>{value}</strong>
                  </div>
                ))}
              </div>

              <p className="muted" style={{ marginTop: "20px" }}>
                Active scenario:{" "}
                <strong>{scenario?.scenario_name}</strong>
              </p>

              <button className="secondary"
                disabled={busy || !scenario}
                onClick={() => navigate("Scenario Builder")}>
                Edit active scenario
              </button>

              <div className="algorithm-grid">
                {[
                  ["classical", "Classical Search", "Exact exhaustive search", Target],
                  ["quantum", "Quantum QAOA", "Hybrid quantum-classical simulation", Cpu],
                  ["compare", "Compare Both", "Evaluate solution quality and runtime", BarChart3]
                ].map(([mode, title, description, Icon]) => (
                  <article className="algorithm-card" key={mode}>
                    <Icon size={30} />
                    <h3>{title}</h3>
                    <p>{description}</p>

                    <button className="primary"
                      disabled={busy || !scenario}
                      onClick={() => runOptimization(mode)}>
                      <Play size={15} /> Run {title}
                    </button>
                  </article>
                ))}
              </div>

              {busy && (
                <div className="running-message" role="status">
                  <span className="spinner" />
                  Running {running} optimization...
                  Results will appear when computation finishes.
                </div>
              )}
            </Panel>

            {result && (
              <Panel title="Optimization results"
                subtitle={`Saved experiment #${experimentId ?? "—"}`}>

                {result.matched_optimum === true && (
                  <div className="success-message">
                    <CheckCircle2 size={20} />
                    QAOA matched the classical optimal solution.
                  </div>
                )}

                {result.matched_optimum === false &&
                  quantum?.solution_found && (
                    <p className="muted">
                      QAOA found a valid approximate solution
                      that differs from the classical optimum.
                    </p>
                )}

                {quantum && !quantum.solution_found && (
                  <p className="muted">
                    No valid quantum allocation was sampled.
                  </p>
                )}

                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Metric</th>
                        {classical && <th>Classical</th>}
                        {quantum && <th>Quantum</th>}
                      </tr>
                    </thead>
                    <tbody>
                      {[
                        ["Meals rescued", "meals_rescued"],
                        ["Unallocated meals", "unallocated_meals"],
                        ["Unmet demand", "unmet_demand"],
                        ["Distance (km)", "total_distance_km"],
                        ["Rescue rate (%)", "rescue_percentage"],
                        ["Runtime (seconds)", "execution_time_seconds"]
                      ].map(([label, key]) => (
                        <tr key={key}>
                          <td>{label}</td>
                          {classical && <td>{classical[key] ?? "—"}</td>}
                          {quantum && <td>{quantum[key] ?? "—"}</td>}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {classical && (
                  <>
                    <h3>Classical allocation</h3>
                    <AllocationTable result={classical} />
                  </>
                )}

                {quantum && (
                  <>
                    <h3>Quantum allocation</h3>
                    <AllocationTable result={quantum} />
                  </>
                )}

                <div className="editor-actions">

                  <button className="primary" onClick={exportResults}>
                    <Download size={17} /> Download results
                  </button>

                  {quantum && (
                    <button className="secondary"
                      onClick={() => navigate("Quantum Analytics")}>
                      View quantum analytics <ArrowUpRight size={16} />
                    </button>
                  )}

                </div>
              </Panel>
            )}
          </>
        );

      case "Quantum Analytics":
        return !quantum ? (
          <Panel title="Quantum experiment analytics">
            <p className="muted">
              Run or reopen a quantum experiment to view results.
            </p>
            <button className="primary"
              onClick={() => navigate("Optimization Lab")}>
              Open optimization lab
            </button>
          </Panel>
        ) : (
          <>
            <div className="stats-grid">
              <StatCard label="Qubits" value={quantum.num_qubits}
                icon={Cpu} note="Quantum decision variables" />

              <StatCard label="QAOA layers" value={quantum.layers}
                icon={Network} note="Cost and mixer layers" />

              <StatCard label="Measurements" value={quantum.shots}
                icon={BarChart3} note="Simulated samples" />

              <StatCard label="Valid samples"
                value={`${quantum.valid_sample_percentage}%`}
                icon={CheckCircle2} note="Feasible allocations" />
            </div>

            <Panel title="Energy convergence"
              subtitle="Best expected QUBO energy during optimization.">

              <div className="chart large-chart">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={energyData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="iteration" minTickGap={35} />
                    <YAxis width={75} />
                    <Tooltip />
                    <Line type="monotone" dataKey="energy"
                      stroke="#36785b" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </Panel>

            <Panel title="Measurement analysis">

              <div className="chart">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={[
                    { name: "Valid", count: quantum.valid_shots },
                    {
                      name: "Invalid",
                      count: quantum.shots - quantum.valid_shots
                    }
                  ]}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#36785b"
                      radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <p className="muted">
                Circuit depth: {quantum.circuit_depth} |
                Gates: {quantum.total_gates} |
                Evaluations: {quantum.optimizer_evaluations}
              </p>
            </Panel>

            <Panel title="Quantum optimization parameters">

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr><th>Parameter</th><th>Value</th></tr>
                  </thead>
                  <tbody>
                    {[
                      ["Initial expected energy", quantum.initial_expected_energy?.toFixed(4)],
                      ["Optimized expected energy", quantum.optimized_expected_energy?.toFixed(4)],
                      ["Unique measured states", quantum.unique_states],
                      ["Valid unique states", quantum.valid_states],
                      ["Selected quantum state", quantum.selected_state],
                      ["Selected state measurements", quantum.selected_state_count],
                      ["Selected state probability (%)", quantum.selected_state_percentage],
                      ["QUBO energy", quantum.qubo_energy],
                      ["Execution time (s)", quantum.execution_time_seconds]
                    ].map(([label, value]) => (
                      <tr key={label}>
                        <td>{label}</td>
                        <td>{value ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Panel>

            <QuantumCircuit
              key={experimentId}
              experimentId={experimentId}
              quantum={quantum}
            />

            <Panel title="Export experiment">
              <p className="muted">
                Download the complete dataset, optimization
                results and quantum measurement information.
              </p>

              <button className="primary" onClick={exportResults}>
                <Download size={17} /> Download experiment JSON
              </button>
            </Panel>
          </>
        );

      case "Experiment History":
        return (
          <Panel title="Saved experiments"
            subtitle="Recent optimization runs retrieved from SQLite.">

            {!experiments.length ? (
              <p className="muted">No saved experiments available.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Algorithm</th>
                      <th>Scenario</th>
                      <th>Date</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {experiments.map((e) => (
                      <tr key={e.id}>
                        <td>#{e.id}</td>
                        <td>{e.algorithm}</td>
                        <td>{e.scenario_name}</td>
                        <td>{new Date(e.created_at).toLocaleString()}</td>
                        <td>
                          <button className="secondary"
                            disabled={busy}
                            onClick={() => openExperiment(e)}>
                            View results
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Panel>
        );

      case "About Project":
        return (
          <>
            <Panel title="About QuantumServe"
              subtitle="Quantum Computing Virtual Internship — Intermediate project">

              <p>
                QuantumServe explores how hybrid quantum-classical
                optimization can improve surplus food allocation.
                The prototype prioritizes rescued meals while
                minimizing transportation distance and respecting
                modeled constraints.
              </p>

              <h3>Quantum methodology</h3>

              <p>
                Binary allocation decisions are formulated as a QUBO,
                converted to an Ising Hamiltonian, and solved using
                simulated QAOA circuits with classical parameter
                optimization.
              </p>

              <h3>Technology stack</h3>

              <div className="tags">
                {[
                  "React", "Flask", "Python", "Qiskit",
                  "Qiskit Aer", "SciPy", "SQLite", "Recharts"
                ].map((tech) => (
                  <span className="tag" key={tech}>{tech}</span>
                ))}
              </div>
            </Panel>

            <Panel title="Research limitations">
              <p>
                This educational prototype uses simulated
                quantum circuits and illustrative scenarios.
              </p>

              <p>
                Scenarios support up to three donors and three
                recipients, with a maximum of nine decision qubits.
                Each food batch goes to at most one recipient.
                Some capacity configurations are unsupported by
                the current QUBO formulation.
              </p>

              <p>
                No quantum speed advantage is claimed.
                Real-world deployment requires verified food safety,
                logistics and partner participation.
              </p>
            </Panel>
          </>
        );

      default:
        return null;
    }
  }

  return (
    <div className="app-shell">

      <aside className={`sidebar ${mobileOpen ? "open" : ""}`}>

        <div className="brand">
          <div className="brand-icon"><Leaf size={25} /></div>
          <div>
            <strong>QuantumServe</strong>
            <small>Technology for humanity</small>
          </div>
        </div>

        {mobileOpen && (
          <button
            className="secondary"
            style={{ marginBottom: 15 }}
            onClick={() => setMobileOpen(false)}
          >
            <X size={17} /> Close menu
          </button>
        )}

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {navigation.map(({ name, icon: Icon }) => (
            <button key={name}
              className={`nav-item ${page === name ? "active" : ""}`}
              onClick={() => navigate(name)}>
              <Icon size={19} />
              <span>{name}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <span className="status-dot" />
          <div>
            <strong>Research prototype</strong>
            <small>Quantum Computing Internship</small>
          </div>
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">

          <div className="header-title">
            <button className="mobile-menu"
              aria-label="Toggle navigation"
              onClick={() => setMobileOpen(!mobileOpen)}>
              {mobileOpen ? <X /> : <Menu />}
            </button>

            <div>
              <small>
                QuantumServe / {scenario?.scenario_name ?? "Workspace"}
              </small>
              <h2>{page}</h2>
            </div>
          </div>

          <div className="header-actions">
            <span className={`connection ${connected ? "online" : "offline"}`}>
              <span />
              {connected ? "Backend connected" : "Backend unavailable"}
            </span>

            <button className="icon-button"
              onClick={refresh}
              aria-label="Refresh backend data">
              <RefreshCw size={18} />
            </button>
          </div>

        </header>

        <div className="page-content">

          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}

          {!snapshot
            ? (!error && <p>Loading QuantumServe...</p>)
            : renderPage()}

        </div>

        <footer>
          QuantumServe · Quantum computing for social good
          <span>Research prototype · Simulated optimization</span>
        </footer>

      </main>
    </div>
  );
}

export default App;
