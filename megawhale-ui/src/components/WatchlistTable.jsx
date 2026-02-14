import { useMemo, useState } from "react";
import Card from "./ui/Card";
import Badge from "./ui/Badge";

export default function WatchlistTable({ watchlist, compact = false }) {
  const entries = useMemo(() => (watchlist ? Object.entries(watchlist) : []), [watchlist]);
  const [q, setQ] = useState("");
  const [type, setType] = useState("all");

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    return entries.filter(([token, item]) => {
      if (type !== "all" && item?.list_type !== type) return false;
      if (!query) return true;
      const hay = `${token} ${item?.reason || ""}`.toLowerCase();
      return hay.includes(query);
    });
  }, [entries, q, type]);

  const counts = useMemo(() => {
    const c = { all: entries.length, grey: 0, black: 0 };
    for (const [, item] of entries) {
      if (item?.list_type === "grey") c.grey++;
      if (item?.list_type === "black") c.black++;
    }
    return c;
  }, [entries]);

  const pillBase =
    "rounded-2xl px-4 py-2 text-xs font-semibold border transition";
  const pillOff = "border-white/10 bg-white/5 text-white/70 hover:bg-white/10";
  const pillOnSky = "border-sky-300/30 bg-sky-400/10 text-sky-200";
  const pillOnAmber = "border-amber-300/30 bg-amber-400/10 text-amber-200";
  const pillOnRose = "border-rose-300/30 bg-rose-400/10 text-rose-200";

  return (
    <Card
      title={
        <div className="flex items-center gap-2">
          <span className="text-white/90">Risk Watchlist</span>
          <Badge tone="slate">{counts.all} total</Badge>
        </div>
      }
      right={
        <div className="flex items-center gap-2">
          <Badge tone="amber">Grey: {counts.grey}</Badge>
          <Badge tone="rose">Black: {counts.black}</Badge>
        </div>
      }
    >
      <div className={`flex flex-col gap-3 md:flex-row md:items-center md:justify-between ${compact ? "" : "mb-1"}`}>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => setType("all")} className={[pillBase, type==="all" ? pillOnSky : pillOff].join(" ")}>All</button>
          <button onClick={() => setType("grey")} className={[pillBase, type==="grey" ? pillOnAmber : pillOff].join(" ")}>Grey</button>
          <button onClick={() => setType("black")} className={[pillBase, type==="black" ? pillOnRose : pillOff].join(" ")}>Black</button>
        </div>

        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search token or reason…"
          className="w-full md:w-96 rounded-2xl border border-white/10 bg-black/25 px-4 py-2.5 text-sm text-white/85 outline-none focus:border-sky-400/30 focus:ring-4 focus:ring-sky-400/10"
        />
      </div>

      <div className="mt-5 overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="text-white/55 border-b border-white/10">
            <tr>
              <th className="py-4 pr-3 text-left">Token</th>
              <th className="py-4 pr-3 text-left">Type</th>
              <th className="py-4 pr-3 text-left">Reason</th>
              <th className="py-4 text-left">Updated</th>
            </tr>
          </thead>

          <tbody>
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={4} className="py-10">
                  <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
                    <div className="text-sm font-semibold text-white/85">✅ No matching watchlist entries</div>
                    <div className="mt-1 text-xs text-white/55">
                      Adjust filters/search, or you’re clean right now.
                    </div>
                  </div>
                </td>
              </tr>
            ) : (
              filtered.map(([token, item]) => {
                const tone =
                  item?.list_type === "black"
                    ? "rose"
                    : item?.list_type === "grey"
                    ? "amber"
                    : "slate";

                return (
                  <tr key={token} className="border-b border-white/10 hover:bg-white/[0.03]">
                    <td className="py-4 pr-3 font-semibold text-white/90">{token}</td>
                    <td className="py-4 pr-3"><Badge tone={tone}>{item?.list_type ?? "—"}</Badge></td>
                    <td className="py-4 pr-3 text-white/75">{item?.reason ?? "—"}</td>
                    <td className="py-4 text-white/45">{item?.last_updated_at ?? "—"}</td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </Card>
  );
}
