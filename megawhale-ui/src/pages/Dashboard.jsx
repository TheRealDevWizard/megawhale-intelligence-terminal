
import { useEffect, useState } from "react";
import { getDashboard } from "../lib/api";
import { makeLiveSocket } from "../lib/ws";

import RegimePanel from "../components/RegimePanel";
import AggressionPanel from "../components/AggressionPanel";
import WatchlistTable from "../components/WatchlistTable";
import PerformancePanel from "../components/PerformancePanel";
import SelfAuditPanel from "../components/SelfAuditPanel";
import PortfolioPanel from "../components/PortfolioPanel";
import CandidatesTable from "../components/CandidatesTable";

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [wsStatus, setWsStatus] = useState("disconnected");
  const [error, setError] = useState(null);

  useEffect(() => {
    let socket;

    (async () => {
      try {
        const initial = await getDashboard();
        setData(initial);
      } catch (e) {
        setError(e.message);
      }
    })();

    socket = makeLiveSocket();
    setWsStatus("connecting");

    socket.onopen = () => setWsStatus("connected");
    socket.onclose = () => setWsStatus("disconnected");
    socket.onerror = () => setWsStatus("error");


    socket.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === "live_state") {
          setData((prev) => {
            const next = { ...(prev || {}) };

            if (msg.regime) next.regime = msg.regime;
            if (msg.risk) next.risk = msg.risk;

            next.meta = next.meta || {};
            if (msg.meta?.last_eval) next.meta.last_eval = msg.meta.last_eval;

            return next;
          });
        }
      } catch {
        // ignore
      }
    };
    return () => {
        socket?.close();
    };
    }, []);

  if (error) {
    return (
      <div className="min-h-screen p-6 text-red-400">
        <h1 className="text-2xl font-bold">MegaWhale UI</h1>
        <p className="mt-4">Error: {error}</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen text-gray-200 p-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold text-purple-400">🐋 MegaWhale Intelligence Terminal</h1>
        <div className="text-sm text-gray-400">WS: {wsStatus}</div>
      </div>

      <div className="grid grid-cols-3 gap-6 mb-6">
        <RegimePanel regime={data?.regime} lastEval={data?.meta?.last_eval} />
        <AggressionPanel regime={data?.regime} />
        <PortfolioPanel />
      </div>

      <div className="mb-6">
        <CandidatesTable candidates={data?.candidates} />
      </div>

      <div className="mb-6">
        <WatchlistTable watchlist={data?.risk?.watchlist} />
      </div>

      <div className="grid grid-cols-2 gap-6 mb-6">
        <PerformancePanel />
        <SelfAuditPanel lastEval={data?.meta?.last_eval} />
      </div>
    </div>
  );
}