import {
  LineChart,
  Line,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";

function smallTime(iso) {
  try {
    const d = new Date(iso);
    return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  } catch {
    return "";
  }
}

function GlassCard({ title, sub, children }) {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-white/10 bg-white/[0.04] shadow-[0_20px_80px_-40px_rgba(0,0,0,.85)] backdrop-blur-xl">
      {/* neon wash */}
      <div className="pointer-events-none absolute inset-0 opacity-80">
        <div className="absolute -top-24 left-1/4 h-56 w-[520px] -translate-x-1/2 rounded-full bg-sky-500/10 blur-3xl" />
        <div className="absolute -top-28 left-1/2 h-56 w-[520px] -translate-x-1/2 rounded-full bg-fuchsia-500/10 blur-3xl" />
        <div className="absolute -bottom-28 left-1/2 h-64 w-[720px] -translate-x-1/2 rounded-full bg-emerald-500/10 blur-3xl" />
      </div>

      <div className="relative flex items-center justify-between px-6 py-5 border-b border-white/10">
        <div className="text-sm font-semibold tracking-wide text-white/90">{title}</div>
        <div className="text-xs text-white/55">{sub}</div>
      </div>

      <div className="relative p-6">{children}</div>
    </div>
  );
}

function SoftTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const p = payload[0];
  return (
    <div className="rounded-xl border border-white/10 bg-black/70 px-3 py-2 text-xs text-white/80 backdrop-blur">
      <div className="text-white/50">{label}</div>
      <div className="mt-1 font-semibold text-white">
        {p?.name}: {p?.value ?? "—"}
      </div>
    </div>
  );
}

function MiniChart({ data, dataKey, domain, compact }) {
  const h = compact ? "h-28" : "h-32";
  return (
    <div className={`w-full ${h}`}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          {/* keep it clean: no grid */}
          <XAxis dataKey="tLabel" hide />
          <YAxis hide domain={domain} />
          <Tooltip content={<SoftTooltip />} />
          <Line
            type="monotone"
            dataKey={dataKey}
            name={dataKey}
            stroke="rgba(168, 85, 247, 0.9)"   // fuchsia-ish
            strokeWidth={2}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default function PerformancePanel({ history, theme, compact }) {
  const isDark = theme === "dark";

  const regime = (history?.regime || []).map((p) => ({ ...p, tLabel: smallTime(p.t) }));
  const topScore = (history?.topScore || []).map((p) => ({ ...p, tLabel: smallTime(p.t) }));
  const count = (history?.candidatesCount || []).map((p) => ({ ...p, tLabel: smallTime(p.t) }));

  const hasAny = regime.length || topScore.length || count.length;

  return (
    <GlassCard title="Performance" sub="Live history (session)">
      <div className="relative">
        {!hasAny && (
          <div
            className={[
              "absolute inset-0 z-10 grid place-items-center rounded-xl",
              "border border-white/10",
              isDark ? "bg-black/30" : "bg-white/60",
              "backdrop-blur",
            ].join(" ")}
          >
            <div className="text-sm text-white/70">
              Waiting for live ticks… (WS updates will populate charts)
            </div>
          </div>
        )}

        <div className={`grid grid-cols-12 ${compact ? "gap-4" : "gap-5"}`}>
          <div className="col-span-12 md:col-span-4">
            <div className="text-xs text-white/55">Regime Score</div>
            <div className="mt-2 rounded-xl border border-white/10 bg-black/20 p-3">
              <MiniChart data={regime} dataKey="score" domain={[-100, 100]} compact={compact} />
            </div>
          </div>

          <div className="col-span-12 md:col-span-4">
            <div className="text-xs text-white/55">Top Score</div>
            <div className="mt-2 rounded-xl border border-white/10 bg-black/20 p-3">
              <MiniChart data={topScore} dataKey="score" domain={["auto", "auto"]} compact={compact} />
            </div>
          </div>

          <div className="col-span-12 md:col-span-4">
            <div className="text-xs text-white/55">Candidates</div>
            <div className="mt-2 rounded-xl border border-white/10 bg-black/20 p-3">
              <MiniChart data={count} dataKey="n" domain={[0, "auto"]} compact={compact} />
            </div>
          </div>
        </div>
      </div>

      <div className="mt-4 text-[11px] text-white/45">
        Next: persist history in backend for multi-day charts (PnL, win rate, drawdown).
      </div>
    </GlassCard>
  );
}
