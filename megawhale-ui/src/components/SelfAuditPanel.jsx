export default function SelfAuditPanel({ lastEval }) {
  return (
    <div className="bg-gray-900 p-4 rounded-xl shadow-lg">
      <h2 className="text-xl text-purple-400 mb-2">System Feed</h2>
      <div className="text-sm text-gray-300">
        Status: <span className="text-white">{lastEval?.status ?? "—"}</span>
      </div>
      <div className="text-sm text-gray-400 mt-2">
        {lastEval?.notes ?? "No notes yet."}
      </div>
      <div className="text-xs text-gray-500 mt-3">
        Updated: {lastEval?.updated_at ?? "—"}
      </div>
    </div>
  );
}
