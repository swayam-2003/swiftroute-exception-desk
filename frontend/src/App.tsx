import { useCallback, useEffect, useMemo, useState } from "react";
import {
  REASON_LABELS,
  checkHealth,
  draftReply,
  fetchExceptions,
  fetchSummary,
  loadSnapshot,
  saveSnapshot,
  uploadCsv,
  type ExceptionItem,
  type Summary,
} from "./api/client";

const CITIES = ["", "Bridgewater", "Harborford", "Millcrest"];

export function App() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [exceptions, setExceptions] = useState<ExceptionItem[]>([]);
  const [city, setCity] = useState("");
  const [selected, setSelected] = useState<ExceptionItem | null>(null);
  const [draft, setDraft] = useState("");
  const [tone, setTone] = useState<"neutral" | "apologetic">("apologetic");
  const [offline, setOffline] = useState(false);
  const [cacheTime, setCacheTime] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [message, setMessage] = useState("");

  const refresh = useCallback(async () => {
    setLoading(true);
    setMessage("");
    const ok = await checkHealth();
    setOffline(!ok);
    if (!ok) {
      const snap = loadSnapshot();
      if (snap) {
        setSummary(snap.summary);
        setExceptions(snap.exceptions);
        setCacheTime(snap.savedAt);
        setMessage("Using cached snapshot — API unreachable.");
      } else {
        setMessage("Offline and no cache yet. Load data when the API is back.");
      }
      setLoading(false);
      return;
    }
    try {
      const [s, ex] = await Promise.all([
        fetchSummary(),
        fetchExceptions(city || undefined),
      ]);
      setSummary(s);
      setExceptions(ex);
      setCacheTime(new Date().toISOString());
      saveSnapshot(s, ex);
    } catch {
      setOffline(true);
      const snap = loadSnapshot();
      if (snap) {
        setSummary(snap.summary);
        setExceptions(snap.exceptions);
        setCacheTime(snap.savedAt);
        setMessage("Using cached snapshot.");
      }
    } finally {
      setLoading(false);
    }
  }, [city]);

  useEffect(() => {
    refresh();
    const id = setInterval(() => {
      checkHealth().then((ok) => setOffline(!ok));
    }, 15000);
    return () => clearInterval(id);
  }, [refresh]);

  useEffect(() => {
    if (!selected || offline) {
      setDraft("");
      return;
    }
    draftReply(selected.delivery.id, tone)
      .then((r) => setDraft(r.text))
      .catch(() => setDraft(""));
  }, [selected, tone, offline]);

  const filtered = useMemo(() => {
    if (!search.trim()) return exceptions;
    const q = search.toLowerCase();
    return exceptions.filter(
      (e) =>
        e.delivery.order_ref.toLowerCase().includes(q) ||
        e.delivery.id.toLowerCase().includes(q)
    );
  }, [exceptions, search]);

  const copyDraft = async () => {
    if (!draft) return;
    await navigator.clipboard.writeText(draft);
    setMessage("Reply copied to clipboard.");
  };

  const onUpload = async (file: File | undefined) => {
    if (!file) return;
    try {
      const count = await uploadCsv(file);
      setMessage(`Imported ${count} deliveries.`);
      await refresh();
    } catch {
      setMessage("CSV upload failed.");
    }
  };

  return (
    <div className="layout">
      <header className="header">
        <div>
          <h1>SwiftRoute Exception Desk</h1>
          <p className="sub">Exceptions only — not all 500 deliveries.</p>
        </div>
        <div className="chips">
          {summary && (
            <>
              <span className="chip">{summary.on_track} on track</span>
              <span className="chip warn">{summary.exceptions} need attention</span>
            </>
          )}
          {offline && <span className="chip offline">Cached snapshot</span>}
          {cacheTime && offline && (
            <span className="chip muted">Saved {new Date(cacheTime).toLocaleString()}</span>
          )}
        </div>
      </header>

      {message && <p className="banner">{message}</p>}

      <div className="toolbar">
        <label>
          City
          <select value={city} onChange={(e) => setCity(e.target.value)}>
            {CITIES.map((c) => (
              <option key={c || "all"} value={c}>
                {c || "All cities"}
              </option>
            ))}
          </select>
        </label>
        <label>
          Search order
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="SR-HF-10042"
          />
        </label>
        <button type="button" onClick={() => refresh()} disabled={loading}>
          Refresh
        </button>
        <label className="upload">
          Upload CSV
          <input
            type="file"
            accept=".csv"
            onChange={(e) => onUpload(e.target.files?.[0])}
          />
        </label>
      </div>

      <div className="main">
        <section className="queue">
          <h2>Exception queue</h2>
          {loading ? (
            <p>Loading…</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Order</th>
                  <th>City</th>
                  <th>Priority</th>
                  <th>Reasons</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((item) => (
                  <tr
                    key={item.delivery.id}
                    className={selected?.delivery.id === item.delivery.id ? "active" : ""}
                    onClick={() => setSelected(item)}
                  >
                    <td>{item.delivery.order_ref}</td>
                    <td>{item.delivery.city}</td>
                    <td>{item.priority_score}</td>
                    <td className="tags">
                      {item.reasons.map((r) => (
                        <span key={r} className={`tag tag-${r}`}>
                          {REASON_LABELS[r] ?? r}
                        </span>
                      ))}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>

        <section className="detail">
          <h2>Detail</h2>
          {!selected ? (
            <p className="muted">Select an exception to see timeline and reply draft.</p>
          ) : (
            <>
              <dl className="meta">
                <div>
                  <dt>Customer</dt>
                  <dd>{selected.delivery.customer_name}</dd>
                </div>
                <div>
                  <dt>Status</dt>
                  <dd>{selected.delivery.status.replaceAll("_", " ")}</dd>
                </div>
                <div>
                  <dt>Promised by</dt>
                  <dd>{new Date(selected.delivery.promised_by).toLocaleString()}</dd>
                </div>
                <div>
                  <dt>Hub</dt>
                  <dd>{selected.delivery.hub_id}</dd>
                </div>
              </dl>
              <ul className="why">
                {selected.explanation.map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ul>
              <div className="draft-tools">
                <label>
                  Tone
                  <select
                    value={tone}
                    onChange={(e) => setTone(e.target.value as "neutral" | "apologetic")}
                    disabled={offline}
                  >
                    <option value="apologetic">Apologetic</option>
                    <option value="neutral">Neutral</option>
                  </select>
                </label>
                <button type="button" onClick={copyDraft} disabled={!draft}>
                  Copy reply
                </button>
              </div>
              <textarea
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                rows={12}
                readOnly={offline}
                placeholder={offline ? "Draft unavailable offline" : "Generating draft…"}
              />
            </>
          )}
        </section>
      </div>
    </div>
  );
}