export default function PortfolioPanel({ regime }) {
  const riskMult = typeof regime?.risk_multiplier === "number" ? regime.risk_multiplier : 1.0;
  const baseRisk = 0.1; // matches your backend BASE_RISK_PERCENT if you want to pass it later
  const suggested = Math.max(0.02, Math.min(0.2, baseRisk * riskMult));

  return (
    <div className="bg-slate-900/60 p-4 rounded-2xl shadow-xl ring-1 ring-white/10">
      <h2 className="text-lg font-extrabold mb-2">Portfolio</h2>

      <div className="grid grid-cols-2 gap-3">
        <K label="Max Exposure" value="35%" />
        <K label="Suggested Risk/Trade" value={`${Math.round(suggested * 100)}%`} />
        <K label="Mode" value="Research" />
        <K label="Next" value="PnL + Positions" />
      </div>

      <div className="text-[11px] text-slate-400 mt-3">
        Next upgrade: wire real portfolio metrics from backend (PnL, open positions, allocation).
      </div>
    </div>
  );
}

function K({ label, value }) {
  return (
    <div className="rounded-xl bg-white/5 ring-1 ring-white/10 px-3 py-2">
      <div className="text-[11px] uppercase tracking-wide text-slate-400">{label}</div>
      <div className="text-sm font-extrabold">{value}</div>
    </div>
  );
}

 