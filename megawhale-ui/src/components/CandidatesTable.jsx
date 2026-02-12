export default function CandidatesTable({ candidates }) {
  const items = Array.isArray(candidates) ? candidates : [];

  return (
    <div className="bg-gray-900 p-4 rounded-xl shadow-lg">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl text-green-400">Momentum Candidates</h2>
        <div className="text-sm text-gray-400">Items: {items.length}</div>
      </div>

      <table className="w-full text-sm">
        <thead className="text-gray-400 border-b border-gray-700">
          <tr>
            <th className="p-2 text-left">Symbol</th>
            <th className="text-left">Chain</th>
            <th className="text-left">Score</th>
            <th className="text-left">Liq (USD)</th>
            <th className="text-left">Vol 24h</th>
            <th className="text-left">Age (min)</th>
            <th className="text-left">Δ1h%</th>
            <th className="text-left">Link</th>
          </tr>
        </thead>

        <tbody>
          {items.length === 0 ? (
            <tr className="border-b border-gray-800">
              <td className="p-2 text-gray-500" colSpan={8}>
                No candidates yet (filters may be strict).
              </td>
            </tr>
          ) : (
            items.slice(0, 20).map((c, idx) => (
              <tr key={`${c.pair_address || c.symbol}-${idx}`} className="border-b border-gray-800">
                <td className="p-2 font-semibold">{c.symbol ?? "—"}</td>
                <td>{c.chain ?? "—"}</td>
                <td>{typeof c.score === "number" ? c.score.toFixed(3) : "—"}</td>
                <td>{typeof c.liquidity_usd === "number" ? c.liquidity_usd.toLocaleString() : "—"}</td>
                <td>{typeof c.volume_h24 === "number" ? c.volume_h24.toLocaleString() : "—"}</td>
                <td>{typeof c.age_minutes === "number" ? c.age_minutes.toFixed(0) : "—"}</td>
                <td>{typeof c.price_change_h1 === "number" ? c.price_change_h1.toFixed(2) : "—"}</td>
                <td>
                  {c.url ? (
                    <a
                      className="text-blue-400 hover:underline"
                      href={c.url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      Dex
                    </a>
                  ) : (
                    <span className="text-gray-600">—</span>
                  )}
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>

      <div className="text-xs text-gray-500 mt-3">
        Showing top {Math.min(20, items.length)} candidates.
      </div>
    </div>
  );
}
