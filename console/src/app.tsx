import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowRight,
  BookOpen,
  ChevronRight,
  CircleAlert,
  Clock3,
  FileSearch,
  History,
  Layers,
  RefreshCw,
  Search,
  TriangleAlert,
} from "lucide-react";
import "./style.css";

type Incident = {
  id: string;
  peer: string;
  severity: "high" | "medium";
  status: "open" | "investigating" | "resolved";
  symptom: string;
  opened_at: string;
  occurrences: number;
};
type Span = {
  service: string;
  peer?: string;
  timestamp: string;
  operation?: string;
  event: string;
  correlation_id: string;
  request_id: string;
  duration_ms: number | null;
  error_kind?: string;
  status_code?: number;
  downstream_status_code?: number;
};
type Detail = Incident & {
  timeline: { status: string; recorded_at: string }[];
  evidence: { spans: Span[] }[];
};
type Report = {
  id: string;
  elapsed_ms: number;
  created_at: string;
  audit: {
    provider: string;
    model: string;
    input_tokens?: number;
    output_tokens?: number;
    cost_nusd?: number;
  };
  evidence: Record<string, Span>;
  sources: Record<string, { title: string; body: string; part: number }>;
  analysis: {
    facts: string[];
    summary: string;
    hypotheses: {
      explanation: string;
      confidence: string;
      support: string[];
      contradictions: string[];
      missing: string;
      diagnostic: string;
    }[];
    unknowns: string[];
    recommendations: string[];
    sources: string[];
  };
};

const api = "/api/incidents";
const pretty = (s: string) =>
  s === "http_error" ? "HTTP error" :
  s.replaceAll("_", " ").replace(/^./, (x) => x.toUpperCase());
const title = (i: Incident) => pretty(i.peer) + " · " + pretty(i.symptom);
const time = (v: string) => new Date(v).toLocaleTimeString("en-GB");
const date = (v: string) =>
  new Date(v).toLocaleString("en-GB", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
const ref = (i: Incident) => "#" + i.id.slice(0, 8).toUpperCase();
const notice = (err: unknown) =>
  err instanceof Error ? err.message : "Request failed";
async function request<T>(url: string, body?: object): Promise<T> {
  const response = await fetch(url, {
    method: body ? "POST" : "GET",
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(55000),
  });
  if (response.status === 429)
    throw new Error("The local OpenAI request or spending limit has been reached.");
  if (!response.ok)
    throw new Error(
      response.status === 409
        ? "Incident changed. Refresh before retrying."
        : response.status === 502
          ? "Investigation unavailable. Check the provider or source validation."
          : "Request failed (HTTP " +
            response.status +
            "). Check the local API and database.",
    );
  return response.json();
}

function Evidence({ rows }: { rows: Record<string, Span> }) {
  const longest = Math.max(
    1,
    ...Object.values(rows).map((e) => e.duration_ms ?? 0),
  );
  return (
    <section className="panel">
      <h3>
        <Layers />
        Correlated evidence
      </h3>
      <p className="mono trace">
        Trace {Object.values(rows)[0].correlation_id}
      </p>
      {Object.entries(rows).map(([key, s]) => (
        <details id={key} key={key}>
          <summary>
            <code>{key}</code>
            <strong>
              {s.service}
              {s.peer ? " → " + s.peer : ""}
            </strong>
            <span>
              {s.error_kind?.replaceAll("_", " ") ||
                s.operation ||
                s.event.replace("dependency_", "")}
            </span>
            <span className="meter">
              <i
                style={{ width: (100 * (s.duration_ms ?? 0)) / longest + "%" }}
              />
            </span>
            <span className="ms">
              {s.duration_ms === null ? "—" : s.duration_ms + " ms"}
            </span>
            <b
              className={
                s.error_kind || (s.status_code ?? 0) >= 400 ? "bad" : ""
              }
            >
              {s.status_code ?? s.downstream_status_code ?? "·"}
            </b>
          </summary>
          <div className="mono line">
            {s.timestamp} · {s.event}
            <br />
            Request {s.request_id}
          </div>
        </details>
      ))}
    </section>
  );
}

function Refs({ ids }: { ids: string[] }) {
  return (
    <>
      {ids.map((id) => (
        <a
          className="ref"
          href={"#" + id}
          key={id}
          onClick={() => {
            const row = document.getElementById(id);
            if (row instanceof HTMLDetailsElement) row.open = true;
          }}
        >
          {id}
        </a>
      ))}
    </>
  );
}

function Investigation({ report: r }: { report: Report }) {
  const a = r.analysis;
  return (
    <section className="panel analysis" aria-label="Investigation report">
      <div className="flex">
        <h3>
          <FileSearch />
          Investigation
        </h3>
        <span className="tag">
          {r.audit.provider === "offline"
            ? "Offline · deterministic"
            : r.audit.provider === "openai"
              ? "OpenAI · " + r.audit.model
              : "Local LLM · " + r.audit.model}
        </span>
      </div>
      <p className="muted">
        {date(r.created_at)} · {r.elapsed_ms} ms · First correlated request
      </p>
      {r.audit.provider === "openai" && r.audit.cost_nusd != null && (
        <p className="muted">
          {r.audit.input_tokens} input · {r.audit.output_tokens} output tokens ·
          estimated ${(r.audit.cost_nusd / 1e9).toFixed(6)}
        </p>
      )}
      <p>{a.summary}</p>
      <strong>Observed records </strong>
      <Refs ids={a.facts} />
      <h4>Competing hypotheses · unconfirmed</h4>
      {a.hypotheses.map((h, i) => (
        <article key={i}>
          <small>
            {i + 1} / {h.confidence} confidence
          </small>
          <h5>{h.explanation}</h5>
          <div>
            Supports <Refs ids={h.support} /> · Contradicts{" "}
            {h.contradictions.length ? <Refs ids={h.contradictions} /> : "—"}
          </div>
          <p>
            <b>Missing</b> · {h.missing}
          </p>
          <p>
            <b>Check</b> · {h.diagnostic}
          </p>
        </article>
      ))}
      <h4>What remains unknown</h4>
      <ul>
        {a.unknowns.map((s) => (
          <li key={s}>{s}</li>
        ))}
      </ul>
      <h4>Recommended diagnostics</h4>
      <ol>
        {a.recommendations.map((s) => (
          <li key={s}>{s}</li>
        ))}
      </ol>
      <h3>
        <BookOpen />
        Runbook sources
      </h3>
      {a.sources.length === 0 && <p>No supporting runbook retrieved.</p>}
      {a.sources.map((k) => (
        <div className="book" key={k} id={k}>
          <code>{k}</code>
          <strong>{r.sources[k].title}</strong> · §{r.sources[k].part}
          <p>{r.sources[k].body}</p>
        </div>
      ))}
    </section>
  );
}

function Workspace({
  id,
  onChange,
}: {
  id: string;
  onChange: (d: Detail) => void;
}) {
  const [item, set] = useState<Detail>();
  const [report, show] = useState<Report | null>(null);
  const [mode, setMode] = useState("");
  const [error, fail] = useState("");
  const [busy, wait] = useState("");
  const [index, pick] = useState(0);
  const path = api + "/" + id;
  useEffect(() => {
    let active = true;
    Promise.all([
      request<Detail>(path),
      request<Report | null>(path + "/investigations/latest"),
      request<string>("/api/investigation-mode"),
    ])
      .then(([i, r, m]) => {
        if (active) {
          setMode(m);
          set(i);
          show(r);
        }
      })
      .catch((e) => {
        if (active) fail(notice(e));
      });
    return () => {
      active = false;
    };
  }, [path]);
  async function action(status?: string) {
    fail("");
    wait(status ? "Updating…" : "Investigating…");
    try {
      if (status) {
        const d = await request<Detail>(path + "/transition", { status });
        set(d);
        onChange(d);
      } else {
        show(await request<Report>(path + "/investigations", {}));
        pick(0);
      }
    } catch (e) {
      fail(notice(e));
    } finally {
      wait("");
    }
  }
  if (!item)
    return error ? (
      <p role="alert">{error}</p>
    ) : (
      <p role="status">Loading evidence…</p>
    );
  const spans = item.evidence[index].spans;
  const rows =
    report && index === 0
      ? report.evidence
      : Object.fromEntries(spans.map((s, i) => ["E" + (i + 1), s]));
  return (
    <main>
      <div className="panel lead">
        <div className="meta">
          <span className={"severity " + item.severity}>
            <TriangleAlert />
            {item.severity}
          </span>
          <span className="mono">{ref(item)}</span> · {pretty(item.status)} ·{" "}
          {date(item.opened_at)}
        </div>
        <h2>{title(item)}</h2>
        <p className="muted">
          Order service <ArrowRight size={14} /> {pretty(item.peer)} ·{" "}
          {item.occurrences} occurrence{item.occurrences === 1 ? "" : "s"}
        </p>
        {mode === "openai" && (
          <p className="muted">Live OpenAI · Each run sends synthetic evidence and may incur charges.</p>
        )}
        {mode === "unavailable" && <p role="alert">Check the server provider settings.</p>}
        <div className="actions">
          <button
            className="primary"
            disabled={!!busy || mode === "unavailable"}
            onClick={() => action()}
          >
            <FileSearch />
            {report ? "Run again" : "Run investigation"}
          </button>
          {item.status !== "resolved" && (
            <button
              disabled={!!busy}
              onClick={() =>
                action(item.status === "open" ? "investigating" : "resolved")
              }
            >
              {item.status === "open" ? "Acknowledge" : "Resolve"}
              <ChevronRight />
            </button>
          )}
          <span role="status">{busy}</span>
        </div>
        {error && <p role="alert">{error}</p>}
      </div>
      {report && index === 0 && <Investigation report={report} />}
      {item.evidence.length > 1 && (
        <label>
          Evidence sample (citations use #1)
          <select value={index} onChange={(e) => pick(Number(e.target.value))}>
            {item.evidence.map((t, i) => (
              <option key={i} value={i}>
                #{i + 1} · {time(t.spans[0].timestamp)}
              </option>
            ))}
          </select>
        </label>
      )}
      {index !== 0 && report && (
        <button onClick={() => pick(0)}>Return to cited evidence</button>
      )}
      <Evidence rows={rows} />
      <section className="panel">
        <h3>
          <History />
          Incident history
        </h3>
        {item.timeline.map((t) => (
          <div className="history" key={t.status}>
            <Clock3 />
            {date(t.recorded_at)} · {pretty(t.status)}
          </div>
        ))}
      </section>
    </main>
  );
}

function App() {
  const [items, setItems] = useState<Incident[]>([]);
  const [selected, select] = useState("");
  const [query, search] = useState("");
  const [epoch, reload] = useState(0);
  const [error, fail] = useState("");
  const [loading, load] = useState(true);
  useEffect(() => {
    load(true);
    fail("");
    request<Incident[]>(api)
      .then((data) => {
        setItems(data);
        select((id) =>
          data.some((x) => x.id === id) ? id : (data[0]?.id ?? ""),
        );
      })
      .catch((e) => fail(notice(e)))
      .finally(() => load(false));
  }, [epoch]);
  const filtered = items.filter((i) =>
    [title(i), ref(i), i.status, i.severity]
      .join(" ")
      .toLowerCase()
      .includes(query.trim().toLowerCase()),
  );
  const active = items.filter((i) => i.status !== "resolved");
  return (
    <>
      <header>
        <div className="wrap flex">
          <div className="brand">
            <Activity />
            Incident Intelligence
          </div>
          <span className="env">Synthetic lab</span>
        </div>
      </header>
      <div className="wrap">
        <div className="flex heading">
          <h1>Incident workspace</h1>
          <button onClick={() => reload(epoch + 1)} disabled={loading}>
            <RefreshCw />
            Refresh
          </button>
        </div>
        {error && <p role="alert">{error}</p>}
        {loading ? (
          <p role="status">Loading incidents…</p>
        ) : (
          <div className="grid">
            <aside>
              <div className="panel queue">
                <h3>
                  <CircleAlert />
                  Latest incidents <span className="count">{items.length}</span>
                </h3>
                <p className="muted">
                  {active.length} active ·{" "}
                  {active.filter((i) => i.severity === "high").length} high
                  severity
                </p>
                <label className="search">
                  <Search />
                  <input
                    aria-label="Filter incidents"
                    placeholder="Filter by service, status or ID"
                    value={query}
                    onChange={(e) => search(e.target.value)}
                  />
                </label>
                <div className="list">
                  {filtered.map((i) => (
                    <button
                      key={i.id}
                      className="row"
                      aria-pressed={i.id === selected}
                      onClick={() => select(i.id)}
                    >
                      <span className="flex">
                        <small className={i.severity}>{i.severity}</small>
                        <span>{date(i.opened_at)}</span>
                      </span>
                      <strong>{title(i)}</strong>
                      <span className="flex">
                        <span className="mono">{ref(i)}</span>
                        {pretty(i.status)}
                      </span>
                    </button>
                  ))}
                  {!filtered.length && (
                    <p>{items.length ? "No matches" : "No incidents yet"}</p>
                  )}
                </div>
              </div>
            </aside>
            {selected ? (
              <Workspace
                key={selected}
                id={selected}
                onChange={(d) =>
                  setItems((old) => old.map((i) => (i.id === d.id ? d : i)))
                }
              />
            ) : (
              <p>Waiting for correlated evidence.</p>
            )}
          </div>
        )}
      </div>
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
