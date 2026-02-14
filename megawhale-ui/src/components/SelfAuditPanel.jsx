import Card from "./ui/Card";
import Badge from "./ui/Badge";

export default function SelfAuditPanel({ lastEval }) {
  const status = lastEval?.status ?? "—";
  const notes = lastEval?.notes ?? "No notes yet.";
  const updated = lastEval?.updated_at ?? "—";

  const tone = status === "error" ? "rose" : status === "ok" ? "emerald" : "slate";

  return (
    <Card title="System Feed" right={<Badge tone={tone}>{status}</Badge>}>
      <div className="text-xs text-slate-500">Updated: {updated}</div>

      <div className="mt-3 rounded-xl border border-slate-800/70 bg-slate-900/30 p-4 text-sm">
        <div className={status === "error" ? "text-rose-200" : "text-slate-200"}>
          {notes}
        </div>
      </div>

      <div className="mt-3 text-xs text-slate-500">
        Tip: when status is <span className="text-rose-300">error</span>, paste the notes and we can trace it fast.
      </div>
    </Card>
  );
}
 
