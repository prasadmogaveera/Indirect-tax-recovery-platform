import { useEffect, useMemo, useState } from "react";

const API_URL = "http://127.0.0.1:8000";
const initialPrediction = { tax_amount: 500000, claimed_amount: 500000, recovered_amount: 0, risk_score: 50, dispute_flag: 0 };

function formatCurrency(value) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(value || 0);
}

function App() {
  const [claims, setClaims] = useState([]);
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("All");
  const [statusFilter, setStatusFilter] = useState("All");
  const [prediction, setPrediction] = useState(initialPrediction);
  const [predictedPriority, setPredictedPriority] = useState("");
  const [predicting, setPredicting] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");
    try {
      const [claimsResponse, dashboardResponse] = await Promise.all([fetch(`${API_URL}/claims`), fetch(`${API_URL}/dashboard`)]);
      if (!claimsResponse.ok || !dashboardResponse.ok) throw new Error("Backend request failed");
      setClaims(await claimsResponse.json());
      setDashboard(await dashboardResponse.json());
    } catch (requestError) {
      console.error(requestError);
      setError("The recovery service is unavailable. Start FastAPI on port 8000 and refresh.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const initialLoad = window.setTimeout(() => { loadDashboard(); }, 0);
    return () => window.clearTimeout(initialLoad);
  }, []);

  const filteredClaims = useMemo(() => claims.filter((claim) => {
    const text = search.toLowerCase();
    return (claim.taxpayer_name?.toLowerCase().includes(text) || String(claim.id).includes(search)) && (priorityFilter === "All" || claim.priority === priorityFilter) && (statusFilter === "All" || claim.recovery_status === statusFilter);
  }), [claims, priorityFilter, search, statusFilter]);

  function updatePrediction(event) {
    const { name, value } = event.target;
    setPrediction((current) => ({ ...current, [name]: Number(value) }));
  }

  async function runPrediction(event) {
    event.preventDefault();
    setPredicting(true);
    setPredictedPriority("");
    try {
      const response = await fetch(`${API_URL}/predict`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(prediction) });
      if (!response.ok) throw new Error("Prediction failed");
      setPredictedPriority((await response.json()).priority);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setPredicting(false);
    }
  }

  async function uploadPdf(event) {
    const file = event.target.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    setUploadMessage("Processing document...");
    try {
      const response = await fetch(`${API_URL}/upload-pdf-and-create-claim`, { method: "POST", body: formData });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "PDF processing failed");
      setUploadMessage(`${result.claim.taxpayer_name} added to recovery queue.`);
      await loadDashboard();
    } catch (requestError) {
      setUploadMessage(requestError.message);
    }
    event.target.value = "";
  }

  return <main className="app-shell">
    <header className="topbar"><div className="brand-mark">ITR</div><div><p className="eyebrow">Indirect tax operations</p><h1>Recovery command center</h1></div><div className="service-status"><span /> API connected</div></header>
    <section className="intro-row"><div><p className="eyebrow">Portfolio overview</p><h2>Claims that need a clear next move.</h2></div><label className="upload-button">Process PDF<input type="file" accept="application/pdf" onChange={uploadPdf} /></label></section>
    {uploadMessage && <p className="notice">{uploadMessage}</p>}
    {error && <p className="error-banner">{error}</p>}
    <section className="metrics-grid"><article className="metric-card accent-card"><span>Total claims</span><strong>{dashboard?.total_claims ?? "-"}</strong><small>Across all tax types</small></article><article className="metric-card"><span>To recover</span><strong>{dashboard ? formatCurrency(dashboard.total_remaining_amount) : "-"}</strong><small>Outstanding balance</small></article><article className="metric-card"><span>Recovered</span><strong>{dashboard ? formatCurrency(dashboard.total_recovered_amount) : "-"}</strong><small>{dashboard?.overall_recovery_percentage ?? 0}% portfolio recovery</small></article><article className="metric-card"><span>High priority</span><strong>{dashboard?.high_priority_claims ?? "-"}</strong><small>Requires attention first</small></article></section>
    <section className="workspace-grid"><div className="claims-panel panel"><div className="panel-heading"><div><p className="eyebrow">Live queue</p><h3>Tax recovery claims</h3></div><span className="result-count">{filteredClaims.length} records</span></div><div className="filters"><input aria-label="Search claims" placeholder="Search taxpayer or claim ID" value={search} onChange={(event) => setSearch(event.target.value)} /><select value={priorityFilter} onChange={(event) => setPriorityFilter(event.target.value)}><option>All</option><option>High</option><option>Medium</option><option>Low</option></select><select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}><option>All</option><option>Pending</option><option>Partial</option><option>Full</option></select></div>{loading ? <div className="empty-state">Loading recovery queue...</div> : filteredClaims.length === 0 ? <div className="empty-state">No claims match these filters.</div> : <div className="table-wrap"><table><thead><tr><th>Taxpayer</th><th>Tax type</th><th>Claim amount</th><th>Remaining</th><th>Priority</th><th>Status</th></tr></thead><tbody>{filteredClaims.map((claim) => <tr key={claim.id}><td><strong>{claim.taxpayer_name || "Unnamed taxpayer"}</strong><small>Claim #{claim.id}</small></td><td>{claim.tax_type || "Other"}</td><td>{formatCurrency(claim.claimed_amount)}</td><td>{formatCurrency(claim.remaining_amount)}</td><td><span className={`priority priority-${claim.priority?.toLowerCase()}`}>{claim.priority}</span></td><td><span className="status">{claim.recovery_status}</span></td></tr>)}</tbody></table></div>}</div>
      <aside className="side-column"><section className="panel prediction-panel"><p className="eyebrow">Decision support</p><h3>Predict claim priority</h3><form onSubmit={runPrediction}>{[["tax_amount", "Tax amount"], ["claimed_amount", "Claimed amount"], ["recovered_amount", "Recovered amount"], ["risk_score", "Risk score"]].map(([name, label]) => <label key={name}>{label}<input type="number" min="0" name={name} value={prediction[name]} onChange={updatePrediction} /></label>)}<label className="checkbox-row"><input type="checkbox" checked={Boolean(prediction.dispute_flag)} onChange={(event) => setPrediction((current) => ({ ...current, dispute_flag: event.target.checked ? 1 : 0 }))} /> Dispute flagged</label><button type="submit" disabled={predicting}>{predicting ? "Calculating..." : "Run prediction"}</button></form>{predictedPriority && <div className={`prediction-result priority-${predictedPriority.toLowerCase()}`}><small>Predicted priority</small><strong>{predictedPriority}</strong></div>}</section><section className="panel workflow-panel"><p className="eyebrow">Workflow</p><h3>Recovery posture</h3><div className="progress-line"><span style={{ width: `${dashboard?.overall_recovery_percentage || 0}%` }} /></div><div className="workflow-stats"><span>Pending <strong>{dashboard?.pending_claims ?? "-"}</strong></span><span>Complete <strong>{dashboard?.fully_recovered_claims ?? "-"}</strong></span></div></section></aside></section>
  </main>;
}

export default App;
