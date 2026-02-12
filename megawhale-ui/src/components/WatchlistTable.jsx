export default function WatchlistTable({ watchlist }) {
  const items = watchlist ? Object.entries(watchlist) : [];

  return (
    <div className="bg-gray-900 p-4 rounded-xl shadow-lg">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl text-yellow-400">Risk Watchlist</h2>
        <div className="text-sm text-gray-400">Items: {items.length}</div>
      </div>

      <table className="w-full text-sm">
        <thead className="text-gray-400 border-b border-gray-700">
          <tr>
            <th className="p-2 text-left">Token</th>
            <th className="text-left">Type</th>
            <th className="text-left">Reason</th>
            <th className="text-left">Updated</th>
          </tr>
        </thead>
        <tbody>
          {items.length === 0 ? (
            <tr className="border-b border-gray-800">
              <td className="p-2 text-gray-500" colSpan={4}>No watchlist entries yet.</td>
            </tr>
          ) : (
            items.map(([token, item]) => (
              <tr key={token} className="border-b border-gray-800">
                <td className="p-2">{token}</td>
                <td>{item.list_type}</td>
                <td className="text-gray-300">{item.reason}</td>
                <td className="text-gray-500">{item.last_updated_at}</td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
