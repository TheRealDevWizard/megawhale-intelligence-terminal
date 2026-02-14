import Card from "./ui/Card";
import Badge from "./ui/Badge";
import { n2 } from "../lib/format";

export default function AggressionPanel({ regime }) {
  const bias = regime?.aggression_bias;

  const guidance =
    typeof bias === "number"
      ? bias >= 1.05
        ? "Lean into momentum. Size up A+ setups."
        : bias <= 0.9
        ? "Trade smaller. Be selective, protect downside."
        : "Balanced posture. Let scoring + risk gates drive selection."
      : "—";

  return (
    <Card title="Aggression" right={<Badge tone="cyan">AUTO</Badge>}>
      <div className="flex items-end justify-between">
        <div>
          <div className="text-xs text-slate-400">Bias</div>
          <div className="mt-1 text-3xl font-extrabold tracking-tight">
            {typeof bias === "number" ? n2(bias, 2) : "—"}
          </div>
        </div>

        <div className="text-xs text-slate-500">(Regime-adjusted)</div>
      </div>

      <div className="mt-4 rounded-xl border border-slate-800/70 bg-slate-900/30 p-4 text-sm text-slate-200">
        {guidance}
      </div>
    </Card>
  );
}


