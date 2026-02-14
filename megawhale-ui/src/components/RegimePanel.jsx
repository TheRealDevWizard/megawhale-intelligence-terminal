import Card from "./ui/Card";
import Badge from "./ui/Badge";

function toneForRegime(r) {
  if (r === "BULL") return "emerald";
  if (r === "BEAR") return "rose";
  if (r === "CHOP") return "amber";
  return "slate";
}

export default function RegimePanel({ regime, lastEval }) {
  const r = regime?.regime ?? "—";
  const score = regime?.regime_score ?? "—";
  const riskMult = regime?.risk_multiplier ?? "—";
  const aggr = regime?.aggression_bias ?? "—";
  const updated = regime?.updated_at ?? "—";

  const loopStatus = lastEval?.status ?? "—";
  const loopTone = loopStatus === "error" ? "rose" : loopStatus === "ok" ? "emerald" : "slate";

  return (
    <Card
      title="Market Regime"
      right={<Badge tone={toneForRegime(r)}>{r}</Badge>}
    >
      <div className="grid grid-cols-2 gap-4">
        <div>
          <div className="text-xs text-slate-400">Regime Score</div>
          <div className="mt-1 text-3xl font-extrabold tracking-tight text-slate-100">
            {score}
          </div>
          <div className="mt-2 text-xs text-slate-500">Updated: {updated}</div>
        </div>

        <div className="space-y-2 text-sm">
          <div className="flex items-center justify-between">
            <span className="text-slate-400">Risk Mult</span>
            <span className="text-slate-100 font-semibold">{riskMult}</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-slate-400">Aggression</span>
            <span className="text-slate-100 font-semibold">{aggr}</span>
          </div>

          <div className="pt-2 mt-2 border-t border-slate-800/60 flex items-center justify-between">
            <span className="text-slate-400">Loop</span>
            <Badge tone={loopTone}>{loopStatus}</Badge>
          </div>
          <div className="text-xs text-slate-500">
            {lastEval?.updated_at ?? "—"}
          </div>
        </div>
      </div>
    </Card>
  );
}
 

