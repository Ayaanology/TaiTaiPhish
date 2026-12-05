
import { useEffect, useState } from "react";
import {
  ShieldCheck, Search, ChartNoAxesColumn,
  Users, SlidersHorizontal, History, AlertTriangle,
  LogOut, Globe, Monitor, Mail, MapPin,
  ThumbsUp, ThumbsDown, DollarSign, ChevronDown,
  ChevronLeft, ChevronRight, Plus, RefreshCw
} from "lucide-react";

const API = "/api";

function App() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [active, setActive] = useState("Overview");

  async function loadHistory() {
    try {
      const response = await fetch(`${API}/history`);
      if (!response.ok) throw new Error("History unavailable");
      setHistory(await response.json());
    } catch {
      setError("Cannot connect to backend. Start the API server.");
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function analyze(e) {
    e.preventDefault();
    if (!url.trim()) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API}/scan`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: url.trim() })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Analysis failed");
      }

      setResult(data);
      await loadHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function clearHistory() {
    if (!confirm("Clear all scan history?")) return;

    await fetch(`${API}/history`, { method: "DELETE" });
    setHistory([]);
    setResult(null);
  }

  function selectScan(item) {
    setResult({
      id: item.id,
      url: item.url,
      verdict: item.verdict,
      probability: item.probability,
      domain: item.domain,
      reasons: typeof item.reasons === "string"
      ? JSON.parse(item.reasons)
      : item.reasons
    });
    setUrl(item.url);
  }

  const probability = result?.probability;
  const verdict = result?.verdict || "REVIEW";

  const riskColor = verdict === "FRAUD"
    ? "#ef4444"
    : verdict === "LEGITIMATE"
    ? "#10b981"
    : "#eab308";

  const percent = probability == null
    ? "—"
    : `${(probability * 100).toFixed(1)}%`;

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="logo">
          <ShieldCheck size={27} />
        </div>

        <nav>
          {[
            [ChartNoAxesColumn, "Overview"],
            [Search, "Scanner"],
            [History, "History"],
            [Users, "Investigations"],
            [SlidersHorizontal, "Settings"]
          ].map(([Icon, name]) => (
            <button
              key={name}
              className={active === name ? "nav active" : "nav"}
              title={name}
              onClick={() => setActive(name)}
            >
              <Icon size={21} />
            </button>
          ))}
        </nav>

        <button className="logout" title="Local dashboard">
          <LogOut size={20} />
        </button>
      </aside>

      <aside className="case-list">
        <div className="search-box">
          <input
            placeholder="Search investigations..."
            value={url}
            onChange={e => setUrl(e.target.value)}
          />
          <Search size={19} />
        </div>

        <div className="list-heading">
          <span>{history.length} SCAN RESULTS</span>
          <button onClick={loadHistory}><RefreshCw size={15}/></button>
        </div>

        <div className="cases">
          {history.map(item => (
            <button
              key={item.id}
              className={
                result?.id === item.id ? "case selected" : "case"
              }
              onClick={() => selectScan(item)}
            >
              <div className="case-top">
                <span>#{String(item.id).padStart(5, "0")}</span>
                <b style={{
                  color: item.verdict === "FRAUD"
                    ? "#ef4444" : "#10b981"
                }}>
                  {item.verdict}
                </b>
              </div>
              <div className="case-url">{item.url}</div>
              <div className="case-bottom">
                <span>{item.domain || "Unknown domain"}</span>
                <strong>
                  {item.probability == null
                    ? "—"
                    : (item.probability * 100).toFixed(0) + "%"}
                </strong>
              </div>
            </button>
          ))}

          {!history.length && (
            <div className="empty">No investigations yet.</div>
          )}
        </div>

        <button className="clear-history" onClick={clearHistory}>
          Clear history
        </button>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h2>FraudURL Investigation</h2>
            <p>Phishing detection and risk analysis</p>
          </div>
          <div className="top-actions">
            <span className="online"><i/> Engine online</span>
            <button className="icon-button" onClick={loadHistory}>
              <RefreshCw size={18}/>
            </button>
          </div>
        </header>

        <div className="tabs">
          {["Overview", "Summary", "Details", "History"].map(tab => (
            <button
              key={tab}
              className={active === tab ? "tab active-tab" : "tab"}
              onClick={() => setActive(tab)}
            >
              {tab}
            </button>
          ))}
        </div>

        <section className="content">
          <div className="left-content">
            <h3>URL Investigation</h3>

            <form className="scanner" onSubmit={analyze}>
              <label>ENTER URL TO ANALYZE</label>
              <div className="input-row">
                <Globe size={19}/>
                <input
                  value={url}
                  onChange={e => setUrl(e.target.value)}
                  placeholder="https://example.com/login"
                  type="text"
                />
                <button disabled={loading}>
                  {loading ? "Scanning..." : "Analyze URL"}
                </button>
              </div>
              <p>Offline URL analysis. The website is never opened.</p>
            </form>

            {error && <div className="error">{error}</div>}

            <h3>Analysis Overview</h3>

            <div className="overview-cards">
              <div className="info-card">
                <MapPin size={19}/>
                <label>DOMAIN</label>
                <strong>{result?.domain || "Awaiting scan"}</strong>
                <small>Registered domain</small>
              </div>

              <div className="info-card">
                <Monitor size={19}/>
                <label>VERDICT</label>
                <strong style={{color: riskColor}}>
                  {result?.verdict || "PENDING"}
                </strong>
                <small>Detection result</small>
              </div>

              <div className="info-card">
                <ShieldCheck size={19}/>
                <label>PROBABILITY</label>
                <strong>{percent}</strong>
                <small>Phishing probability</small>
              </div>
            </div>

            <h3>Investigation Summary</h3>

            <div className="summary">
              <div>
                <label>SCAN ID</label>
                <strong>{result?.id ? `#${result.id}` : "—"}</strong>
                <label>URL</label>
                <strong className="url-value">
                  {result?.url || "No URL selected"}
                </strong>
                <label>DETECTION ENGINE</label>
                <strong>FraudURL Offline Model</strong>
              </div>

              <div className="score">
                <span>RISK PROBABILITY</span>
                <strong style={{color: riskColor}}>{percent}</strong>
                <div className="progress">
                  <div style={{
                    width: probability == null ? "0%" : percent,
                    background: riskColor
                  }}/>
                </div>
                <small>Model-calibrated probability</small>
              </div>
            </div>

            <h3>Detection Reasons</h3>

            <div className="reasons">
              {result?.reasons?.length
                ? result.reasons.map((reason, index) => (
                  <div className="reason" key={index}>
                    <AlertTriangle size={17}/>
                    <span>{reason}</span>
                  </div>
                ))
                : <p>No scan reasons available. Analyze a URL first.</p>
              }
            </div>
          </div>

          <aside className="review">
            <h3>Review</h3>

            <div className="approval" style={{
              background: result
                ? verdict === "FRAUD" ? "#ef4444"
                  : verdict === "LEGITIMATE" ? "#39c99b"
                  : "#eab308"
                : "#8b9bb9"
            }}>
              <ShieldCheck size={32}/>
              <div>
                <strong>
                  {result ? verdict : "Awaiting Analysis"}
                </strong>
                <p>
                  {result
                    ? "Detection result from the FraudURL engine."
                    : "Submit a URL to begin investigation."}
                </p>
              </div>
            </div>

            <div className="panel">
              <div className="panel-title">
                SCAN INFORMATION <ChevronDown size={17}/>
              </div>
              <div className="panel-body">
                <p>Engine: FraudURL</p>
                <p>Mode: Offline</p>
                <p>Site visited: No</p>
                <p>Result: {result?.verdict || "Pending"}</p>
              </div>
            </div>

            <div className="panel">
              <div className="panel-title">
                CASE NOTES <span>{result ? 1 : 0}</span>
              </div>
              <div className="panel-body">
                {result
                  ? `Investigation #${result.id}: ${result.verdict}`
                  : "No case notes yet."}
              </div>
            </div>

            <div className="review-footer">
              <button onClick={() => {
                setResult(null);
                setUrl("");
                setError("");
              }}>
                <Plus size={16}/> New investigation
              </button>
            </div>
          </aside>
        </section>

        <footer>
          <span><b>ENGINE</b> FraudURL</span>
          <span><b>MODE</b> Offline</span>
          <span><b>DATABASE</b> SQLite</span>
          <span className="footer-status">LOCAL DASHBOARD</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
