import { useEffect, useMemo, useRef, useState } from "react";
import { getDashboard } from "../lib/api";
import { connectLiveSocket } from "../lib/ws";

import RegimePanel from "../components/RegimePanel";
import AggressionPanel from "../components/AggressionPanel";
import WatchlistTable from "../components/WatchlistTable";
import PerformancePanel from "../components/PerformancePanel";
import SelfAuditPanel from "../components/SelfAuditPanel";
import PortfolioPanel from "../components/PortfolioPanel";
import CandidatesTable from "../components/CandidatesTable";

import TradeDrawer from "../components/TradeDrawer";
import ToastStack from "../components/ToastStack";
import HeaderBar from "../components/HeaderBar";

function pickKey(c, fallbackIdx = 0) {
  return `${c?.chain || "?"}:${c?.pair_address || c?.symbol || fallbackIdx}`;
}

function nowIso() {
  return new Date().toISOString();
}

function pushSeries(series, point, max = 180) {
  const next = [...series, point];
  return next.length > max ? next.slice(next.length - max) : next;
}

function deriveTopScore(cands) {
  if (!Array.isArray(cands) || cands.length === 0) return null;
  const s = cands[0]?.score;
  return typeof s === "number" ? s : null;
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [wsStatus, setWsStatus] = useState("disconnected");
  const [error, setError] = useState(null);

  // session history for charts
  const [history, setHistory] = useState({
    regime: [], // [{t, score}]
    topScore: [], // [{t, score}]
    candidatesCount: [], // [{t, n}]
  });

  const [selectedKey, setSelectedKey] = useState(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [selectedCandidate, setSelectedCandidate] = useState(null);

  const [toasts, setToasts] = useState([]);
  const lastTopRef = useRef({ key: null, score: null });

  const [theme, setTheme] = useState("dark");
  const [compact, setCompact] = useState(false);

  const searchFocusRef = useRef(null);
  const registerSearchFocus = (fn) => {
    searchFocusRef.current = fn;
  };

  const candidates = useMemo(
    () => (Array.isArray(data?.candidates) ? data.candidates : []),
    [data]
  );
  const watchlist = data?.risk?.watchlist;

  const openCandidate = (c) => {
    if (!c) return;
    setSelectedCandidate(c);
    setDrawerOpen(true);
  };

  // theme marker (optional)
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  // keyboard shortcuts: / focus search, j/k move, enter open, esc close, t theme, c compact
  useEffect(() => {
    const onKey = (e) => {
      if (e.key === "/" && !e.metaKey && !e.ctrlKey && !e.altKey) {
        e.preventDefault();
        searchFocusRef.current?.();
        return;
      }
      if (e.key === "Escape") {
        setDrawerOpen(false);
        return;
      }
      if (e.key.toLowerCase() === "t" && !e.metaKey && !e.ctrlKey) {
        setTheme((x) => (x === "dark" ? "light" : "dark"));
        return;
      }
      if (e.key.toLowerCase() === "c" && !e.metaKey && !e.ctrlKey) {
        setCompact((x) => !x);
        return;
      }

      if (!candidates.length) return;

      const keys = candidates.map((c, i) => pickKey(c, i));
      const idx = selectedKey ? keys.indexOf(selectedKey) : -1;

      if (e.key === "j") {
        e.preventDefault();
        const next = Math.min(keys.length - 1, idx < 0 ? 0 : idx + 1);
        setSelectedKey(keys[next]);
        return;
      }
      if (e.key === "k") {
        e.preventDefault();
        const next = Math.max(0, idx < 0 ? 0 : idx - 1);
        setSelectedKey(keys[next]);
        return;
      }
      if (e.key === "Enter") {
        if (!selectedKey) return;
        const i = keys.indexOf(selectedKey);
        if (i >= 0) openCandidate(candidates[i]);
      }
    };

    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [candidates, selectedKey]);

  // toast when new leader appears
  const maybeToastNewLeader = (nextCandidates) => {
    if (!Array.isArray(nextCandidates) || nextCandidates.length === 0) return;
    const top = nextCandidates[0];
    const topKey = pickKey(top, 0);
    const topScore = typeof top?.score === "number" ? top.score : null;

    const prev = lastTopRef.current;
    const isNewLeader = prev.key && prev.key !== topKey;
    const scoreJump =
      prev.score !== null && topScore !== null ? topScore - prev.score : 0;

    const shouldToast =
      (!prev.key && topScore !== null) ||
      (isNewLeader && topScore !== null) ||
      scoreJump > 15;

    if (shouldToast) {
      const id = `${Date.now()}-${Math.random()}`;
      setToasts((t) =>
        [
          {
            id,
            title: "New top candidate",
            body: `${top.symbol} (${top.chain}) • score ${
              topScore?.toFixed?.(2) ?? "—"
            }`,
            tone: "good",
            ttlMs: 4500,
          },
          ...t,
        ].slice(0, 3)
      );
      setTimeout(() => {
        setToasts((t) => t.filter((x) => x.id !== id));
      }, 4500);
    }

    lastTopRef.current = { key: topKey, score: topScore };
  };

  // push chart points from a snapshot
  const ingestSnapshotIntoHistory = (snapshot) => {
    const t = nowIso();

    const score =
      typeof snapshot?.regime?.regime_score === "number"
        ? snapshot.regime.regime_score
        : null;

    const top = deriveTopScore(snapshot?.candidates);
    const n = Array.isArray(snapshot?.candidates) ? snapshot.candidates.length : 0;

    setHistory((h) => ({
      regime: score === null ? h.regime : pushSeries(h.regime, { t, score }, 240),
      topScore: top === null ? h.topScore : pushSeries(h.topScore, { t, score: top }, 240),
      candidatesCount: pushSeries(h.candidatesCount, { t, n }, 240),
    }));
  };

  // WS connection (with reconnect/backoff handled inside connectLiveSocket)
  useEffect(() => {
    let stop = null;

    (async () => {
      try {
        const initial = await getDashboard();
        setData(initial);
        ingestSnapshotIntoHistory(initial);
        maybeToastNewLeader(initial?.candidates);
      } catch (e) {
        setError(e?.message || String(e));
      }
    })();

    stop = connectLiveSocket({
      onStatus: setWsStatus,
      onMessage: (msg) => {
        if (msg?.type !== "live_state") return;

        setData((prev) => {
          const next = { ...(prev || {}) };

          if (msg.regime) next.regime = msg.regime;
          if (msg.risk) next.risk = msg.risk;
          if (msg.candidates) next.candidates = msg.candidates;

          next.meta = next.meta || {};
          if (msg.meta?.last_eval) next.meta.last_eval = msg.meta.last_eval;
          if (msg.meta?.last_data_pull) next.meta.last_data_pull = msg.meta.last_data_pull;
          if (msg.meta?.heartbeat) next.meta.heartbeat = msg.meta.heartbeat;

          ingestSnapshotIntoHistory(next);
          maybeToastNewLeader(next.candidates);

          return next;
        });
      },
    });

    return () => stop?.();
  }, []);

  const riskItemForSelected = useMemo(() => {
    if (!selectedCandidate?.symbol) return null;
    return watchlist?.[selectedCandidate.symbol] || null;
  }, [watchlist, selectedCandidate]);

  if (error) {
    return (
      <div className="min-h-screen p-6 text-rose-300">
        <h1 className="text-2xl font-bold">MegaWhale UI</h1>
        <p className="mt-4">Error: {error}</p>
      </div>
    );
  }

  const pageBg =
    theme === "dark"
      ? "bg-[#050714] text-white"
      : "bg-[#f6f7fb] text-black";

  return (
    <div className={`min-h-screen ${pageBg}`}>
      <ToastStack
        toasts={toasts}
        onDismiss={(id) => setToasts((t) => t.filter((x) => x.id !== id))}
      />

      <HeaderBar
        wsStatus={wsStatus}
        theme={theme}
        setTheme={setTheme}
        compact={compact}
        setCompact={setCompact}
        lastUpdated={data?.meta?.heartbeat}
      />

      <div className={`mx-auto max-w-[1400px] px-6 ${compact ? "py-6" : "py-10"}`}>
        <div className={`grid grid-cols-12 ${compact ? "gap-5" : "gap-8"}`}>
          <div className="col-span-12 lg:col-span-4">
            <RegimePanel regime={data?.regime} lastEval={data?.meta?.last_eval} compact={compact} />
          </div>
          <div className="col-span-12 lg:col-span-4">
            <AggressionPanel regime={data?.regime} compact={compact} />
          </div>
          <div className="col-span-12 lg:col-span-4">
            <PortfolioPanel compact={compact} />
          </div>

          <div className="col-span-12">
            <CandidatesTable
              candidates={data?.candidates}
              watchlist={watchlist}
              selectedKey={selectedKey}
              compact={compact}
              onSelect={({ key, candidate }) => {
                setSelectedKey(key);
                openCandidate(candidate);
              }}
              onRegisterSearchFocus={registerSearchFocus}
            />
          </div>

          <div className="col-span-12">
            <WatchlistTable watchlist={watchlist} compact={compact} />
          </div>

          <div className="col-span-12 lg:col-span-6">
            <PerformancePanel history={history} theme={theme} compact={compact} />
          </div>

          <div className="col-span-12 lg:col-span-6">
            <SelfAuditPanel lastEval={data?.meta?.last_eval} compact={compact} />
          </div>
        </div>
      </div>

      <TradeDrawer
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        candidate={selectedCandidate}
        riskItem={riskItemForSelected}
      />
    </div>
  );
}
