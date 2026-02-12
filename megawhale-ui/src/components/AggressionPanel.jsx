export default function AggressionPanel({ regime }) {
  return (
    <div className="bg-gray-900 p-4 rounded-xl shadow-lg">
      <h2 className="text-xl text-cyan-400 mb-2">Aggression</h2>
      <div className="text-lg">
        Bias: <span className="text-white">{regime?.aggression_bias ?? "—"}</span>
      </div>
      <div className="text-xs text-gray-400 mt-2">
        (Auto-adjusted by regime engine)
      </div>
    </div>
  );
}
