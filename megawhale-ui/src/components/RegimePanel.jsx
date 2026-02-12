export default function RegimePanel({ regime, lastEval }) {
  return (
    <div className="bg-gray-900 p-4 rounded-xl shadow-lg">
      <h2 className="text-xl text-blue-400 mb-2">Market Regime</h2>

      <div className="text-lg">
        <div>Regime: <span className="text-white">{regime?.regime ?? "—"}</span></div>
        <div>Score: <span className="text-white">{regime?.regime_score ?? "—"}</span></div>
        <div>Risk Mult: <span className="text-white">{regime?.risk_multiplier ?? "—"}</span></div>
        <div>Aggression: <span className="text-white">{regime?.aggression_bias ?? "—"}</span></div>
        <div className="text-xs text-gray-400 mt-2">Updated: {regime?.updated_at ?? "—"}</div>
      </div>

      <div className="text-xs text-gray-500 mt-3">
        Loop: {lastEval?.status ?? "—"} • {lastEval?.updated_at ?? "—"}
      </div>
    </div>
  );
}
