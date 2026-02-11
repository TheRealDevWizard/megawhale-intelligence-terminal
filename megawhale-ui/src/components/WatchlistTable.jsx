export default function WatchlistTable() {
  return (
    <div className="bg-gray-900 p-4 rounded-xl shadow-lg">
      <h2 className="text-xl text-yellow-400 mb-4">Watchlist Intelligence</h2>

      <table className="w-full text-sm">
        <thead className="text-gray-400 border-b border-gray-700">
          <tr>
            <th className="p-2 text-left">Token</th>
            <th>Chain</th>
            <th>EV</th>
            <th>Risk</th>
            <th>Momentum</th>
            <th>Class</th>
          </tr>
        </thead>
        <tbody>
          <tr className="border-b border-gray-800">
            <td className="p-2">--</td>
            <td>--</td>
            <td>--</td>
            <td>--</td>
            <td>--</td>
            <td>--</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}
