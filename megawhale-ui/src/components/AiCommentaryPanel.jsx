import {
  LineChart,
  Line,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";

function smallTime(iso) {
  try {
    const d = new Date(iso);
    return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  } catch {
    return "";
  }
}

export default function PerformancePanel({ history, theme }) {
  const isDark = theme === "dark";
  const card = isDark ? "bg-slate-900/60 ring-white/10" : "bg-white ring-black/10";
  const sub = isDark ? "text-slate-400" : "text-slate-600";

  const regime = (history?.regime || []).map((p) => ({ ...p, tLabel: smallTime(p.t) }));
  const topScore = (history?.topScore || []).map((p) => ({ ...p, tLabel: smallTime(p.t) }));
  const count = (history?.candidatesCount || []).map((p) => ({ ...p, tLabel: smallTime(p.t) }));

  return (
    <div className={`p-4 rounded-2xl ring-1 shadow-xl ${card}`}>
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-lg font-extrabold">Performance</h2>
        <div className={`text-xs ${sub}`}>Live history (session)</div>
      </div>

      <div className="grid grid-cols-12 gap-4">
        <div className="col-span-12 md:col-span-6">
          <div className={`text-xs ${sub} mb-2`}>Regime Score</div>
          <div className="h-44">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={regime}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                <XAxis dataKey="tLabel" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
                <YAxis tick={{ fontSize: 10 }} domain={[-100, 100]} />
                <Tooltip />
                <Line type="monotone" dataKey="score" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="col-span-12 md:col-span-6">
          <div className={`text-xs ${sub} mb-2`}>Top Candidate Score</div>
          <div className="h-44">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={topScore}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                <XAxis dataKey="tLabel" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip />
                <Line type="monotone" dataKey="score" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="col-span-12">
          <div className={`text-xs ${sub} mb-2`}>Candidates Count</div>
          <div className="h-28">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={count}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                <XAxis dataKey="tLabel" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip />
                <Line type="monotone" dataKey="n" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className={`text-[11px] ${sub} mt-3`}>
        Next: persist history to backend for multi-day charts (PnL, win rate, drawdown).
      </div>
    </div>
  );
}
