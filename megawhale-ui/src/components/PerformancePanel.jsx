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

function Panel({ title, sub, children, theme }) {
  const isDark = theme === "dark";
  return (
    <div
      className={[
        "relative overflow-hidden rounded-2xl",
        "bg-white/[0.04] backdrop-blur-xl",
        "ring-1 ring-white/10",
        "shadow-[0_20px_80px_-40px_rgba(0,0,0,.85)]",
        isDark ? "" : "bg-white ring-black/10",
      ].join(" ")}
    >
      {/* soft neon wash */}
      <div className="pointer-events-none absolute inset-0 opacity-70">
        <div className="absolute -top-24 left-1/4 h-56 w-[520px] -translate-x-1/2 rounded-full bg-sky-500/10 blur-3xl" />
        <div className="absolute -top-28 left-2/3 h-56 w-[520px] -translate-x-1/2 rounded-full bg-fuchsia-500/10 blur-3xl" />
        <div className="absolute -bottom-40 left-1/2 h-72 w-[700px] -translate-x-1/2 rounded-full bg-emerald-500/10 blur-3xl" />
      </div>

      <div className="relative flex items-center justify-between px-6 py-4 border-b border-white/10">
        <div className="text-sm font-semibold tracking-wide text-white/90">
          {title}
        </div>
        <div className="text-xs text-white/50">{sub}</div>
      </div>

      <div className="relative px-6 py-5">{children}</div>
    </div>
  );
}

function GlassTooltip({ active, payload, label, theme }) {
  if (!active || !payload?.length) return null;
  const isDark = theme === "dark";
  const box = isDark
    ? "bg-slate-950/80 ring-white/10 text-white"
    : "bg-white/90 ring-black/10 text-slate-900";
  return (
    <div className={`rounded-xl px-3 py-2 text-xs ring-1 backdrop-blur ${box}`}>
      <div className="opacity-70 mb-1">{label}</div>
      {payload.map((p) => (
        <div key={p.dataKey} className="flex items-center gap-2">
          <span
            className="inline-block h-2 w-2 rounded-full"
            style={{ background: p.stroke || "#38bdf8" }}
          />
          <span className="opacity-80">{p.name || p.dataKey}:</span>
          <span className="font-semibold">{p.value}</span>
        </div>
      ))}
    </div>
  );
}

export default function PerformancePanel({ history, theme = "dark", compact }) {
  const isDark = theme === "dark";

  const regime = (history?.regime || []).map((p) => ({
    ...p,
    tLabel: smallTime(p.t),
  }));
  const topScore = (history?.topScore || []).map((p) => ({
    ...p,
    tLabel: smallTime(p.t),
  }));
  const count = (history?.candidatesCount || []).map((p) => ({
    ...p,
    tLabel: smallTime(p.t),
  }));

  const hasAny = regime.length || topScore.length || count.length;

  const gridGap = compact ? "gap-4" : "gap-6";
  const h1 = compact ? "h-36" : "h-44";
  const h2 = compact ? "h-24" : "h-28";

  // chart styling that reads on dark glass
  const axisTick = { fontSize: 10, fill: isDark ? "rgba(255,255,255,.55)" : "rgba(15,23,42,.65)" };
  const gridStroke = isDark ? "rgba(148,163,184,.20)" : "rgba(15,23,42,.12)";

  return (
    <Panel title="Performance" sub="Live history (session)" theme={theme}>
      <div className={`grid grid-cols-12 ${gridGap} relative`}>
        {!hasAny && (
          <div
            className={[
              "absolute inset-0 z-10 grid place-items-center rounded-xl",
              "ring-1 ring-white/10",
              isDark ? "bg-black/20" : "bg-slate-50/60",
              "backdrop-blur",
            ].join(" ")}
          >
            <div className="text-sm text-white/70">
              Waiting for live data… <span className="text-white/45">(WS tick will populate charts)</span>
            </div>
          </div>
        )}

        {/* Regime */}
        <div className="col-span-12 md:col-span-6">
          <div className="text-xs text-white/55 mb-2">Regime Score</div>
          <div className={h1}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={regime} margin={{ top: 8, right: 10, left: 0, bottom: 0 }}>
                <CartesianGrid stroke={gridStroke} strokeDasharray="3 3" opacity={0.7} />
                <XAxis dataKey="tLabel" tick={axisTick} axisLine={false} tickLine={false} interval="preserveStartEnd" />
                <YAxis tick={axisTick} axisLine={false} tickLine={false} domain={[-100, 100]} />
                <Tooltip content={<GlassTooltip theme={theme} />} />
                <Line
                  type="monotone"
                  dataKey="score"
                  name="Regime"
                  stroke="#38bdf8"
                  strokeWidth={2.2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top Score */}
        <div className="col-span-12 md:col-span-6">
          <div className="text-xs text-white/55 mb-2">Top Candidate Score</div>
          <div className={h1}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={topScore} margin={{ top: 8, right: 10, left: 0, bottom: 0 }}>
                <CartesianGrid stroke={gridStroke} strokeDasharray="3 3" opacity={0.7} />
                <XAxis dataKey="tLabel" tick={axisTick} axisLine={false} tickLine={false} interval="preserveStartEnd" />
                <YAxis tick={axisTick} axisLine={false} tickLine={false} />
                <Tooltip content={<GlassTooltip theme={theme} />} />
                <Line
                  type="monotone"
                  dataKey="score"
                  name="Top score"
                  stroke="#a855f7"
                  strokeWidth={2.2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Count */}
        <div className="col-span-12">
          <div className="text-xs text-white/55 mb-2">Candidates Count</div>
          <div className={h2}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={count} margin={{ top: 8, right: 10, left: 0, bottom: 0 }}>
                <CartesianGrid stroke={gridStroke} strokeDasharray="3 3" opacity={0.7} />
                <XAxis dataKey="tLabel" tick={axisTick} axisLine={false} tickLine={false} interval="preserveStartEnd" />
                <YAxis tick={axisTick} axisLine={false} tickLine={false} />
                <Tooltip content={<GlassTooltip theme={theme} />} />
                <Line
                  type="monotone"
                  dataKey="n"
                  name="Candidates"
                  stroke="#22c55e"
                  strokeWidth={2.2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="text-[11px] text-white/45 mt-4">
        Next: persist history in backend for multi-day charts (PnL, win rate, drawdown).
      </div>
    </Panel>
  );
}
