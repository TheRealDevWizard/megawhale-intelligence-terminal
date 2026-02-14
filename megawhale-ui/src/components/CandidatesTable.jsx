import { useEffect, useMemo, useRef, useState } from "react";
import Card from "./ui/Card";
import Badge from "./ui/Badge";

function fmtNum(n, digits = 2) {
  if (typeof n !== "number" || Number.isNaN(n)) return "—";
  return n.toLocaleString(undefined, { maximumFractionDigits: digits });
}

function pickKey(c, fallbackIdx = 0) {
  return `${c?.chain || "?"}:${c?.pair_address || c?.symbol || fallbackIdx}`;
}

function aiNote(c) {
  const liq = typeof c?.liquidity_usd === "number" ? c.liquidity_usd : 0;
  const v24 = typeof c?.volume_h24 === "number" ? c.volume_h24 : 0;

  const volLiq =
    typeof c?.vol_liq_ratio === "number" ? c.vol_liq_ratio : v24 / Math.max(liq, 1);

  const score = typeof c?.score === "number" ? c.score : null;
  const chg = typeof c?.price_change_h1 === "number" ? c.price_change_h1 : null;

  if (score !== null && score > 60 && volLiq > 0.8 && liq >= 50_000) {
    return "Strong flow vs liquidity. Consider only A+ structure + tight risk.";
  }
  if (chg !== null && Math.abs(chg) > 2) {
    return "Fast move. Likely noisy—wait for confirmation / pullback.";
  }
  if (volLiq < 0.2) {
    return "Low flow. Expect chop unless catalyst appears.";
  }
  return "Mixed. Let regime + risk gates decide.";
}

function Sparkline({ points }) {
  // points: [{t, score}] — session only
  if (!Array.isArray(points) || points.length < 2) return null;

  const vals = points.map((p) => p.score).filter((x) => typeof x === "number");
  if (vals.length < 2) return null;

  const min = Math.min(...vals);
  const max = Math.max(...vals);
  const w = 96;
  const h = 26;

  const scaleX = (i) => (i / (vals.length - 1)) * w;
  const scaleY = (v) => {
    if (max === min) return h / 2;
    const t = (v - min) / (max - min);
    return h - t * h;
  };

  const d = vals
    .map((v, i) => `${i === 0 ? "M" : "L"} ${scaleX(i).toFixed(2)} ${scaleY(v).toFixed(2)}`)
    .join(" ");

  return (
    <svg width={w} height={h} className="opacity-80">
      <path d={d} fill="none" stroke="currentColor" strokeWidth="2" />
    </svg>
  );
}

export default function CandidatesTable({
  candidates,
  watchlist,
  selectedKey,
  onSelect,
  onRegisterSearchFocus,
  compact = false,
  series = {},
}) {
  const allItems = Array.isArray(candidates) ? candidates : [];

  const [q, setQ] = useState("");
  const searchRef = useRef(null);

  useEffect(() => {
    onRegisterSearchFocus?.(() => searchRef.current?.focus());
  }, [onRegisterSearchFocus]);

  const items = useMemo(() => {
    const query = q.trim().toLowerCase();
    if (!query) return allItems;

    return allItems.filter((c) => {
      const hay = `${c.symbol || ""} ${c.chain || ""} ${c.pair_address || ""}`.toLowerCase();
      return hay.includes(query);
    });
  }, [allItems, q]);

  const topScore = useMemo(() => {
    const s = items.map((x) => (typeof x.score === "number" ? x.score : -Infinity));
    return s.length ? Math.max(...s) : null;
  }, [items]);

  const rowPadY = compact ? "py-3" : "py-4";

  return (
    <Card
      title={
        <div className="flex items-center gap-2">
          <span className="text-white/95">Momentum Candidates</span>
          <Badge tone="sky">{items.length} items</Badge>
          {topScore !== null && topScore !== -Infinity && (
            <Badge tone="fuchsia">top {topScore.toFixed(1)}</Badge>
          )}
        </div>
      }
      right={
        <div className="flex items-center gap-3">
          <div className="hidden lg:block text-xs text-white/45">
            / search • J/K move • Enter open
          </div>
          <input
            ref={searchRef}
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder='Search symbol / chain / address'
            className={[
              "w-[360px] max-w-[60vw] rounded-2xl border border-white/10 bg-black/25 px-4 py-2.5",
              "text-sm text-white/85 placeholder:text-white/30 outline-none",
              "focus:border-sky-400/30 focus:ring-4 focus:ring-sky-400/10",
            ].join(" ")}
          />
        </div>
      }
      className="p-0"
    >
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-black/20 backdrop-blur border-b border-white/10 text-white/55">
            <tr>
              <th className="px-6 py-4 text-left font-semibold">Token</th>
              <th className="px-2 py-4 text-left font-semibold">Signal</th>
              <th className="px-2 py-4 text-left font-semibold">Chain</th>

              <th className="px-2 py-4 text-right font-semibold">Score</th>
              <th className="px-2 py-4 text-right font-semibold">Vol/Liq</th>
              <th className="px-2 py-4 text-right font-semibold">Liq</th>
              <th className="px-2 py-4 text-right font-semibold">Vol 24h</th>

              <th className="px-2 py-4 text-right font-semibold">Age</th>
              <th className="px-2 py-4 text-right font-semibold">Δ1h</th>

              <th className="px-2 py-4 text-left font-semibold">AI note</th>
              <th className="px-6 py-4 text-left font-semibold">Link</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-white/10">
            {items.length === 0 ? (
              <tr>
                <td className="px-6 py-10 text-white/45" colSpan={11}>
                  No candidates match that search. Try clearing the filter.
                </td>
              </tr>
            ) : (
              items.slice(0, 60).map((c, idx) => {
                const key = pickKey(c, idx);
                const isSelected = selectedKey === key;

                const liq = typeof c?.liquidity_usd === "number" ? c.liquidity_usd : 0;
                const v24 = typeof c?.volume_h24 === "number" ? c.volume_h24 : 0;
                const volLiq =
                  typeof c?.vol_liq_ratio === "number" ? c.vol_liq_ratio : v24 / Math.max(liq, 1);

                const strongSetup =
                  typeof c?.score === "number" &&
                  c.score > 20 &&
                  volLiq > 0.7 &&
                  liq >= 50_000;

                const wl = watchlist?.[c.symbol];
                const riskTone =
                  wl?.list_type === "black" ? "rose" : wl?.list_type === "grey" ? "amber" : null;

                return (
                  <tr
                    key={key}
                    onClick={() => onSelect?.({ key, candidate: c })}
                    className={[
                      "cursor-pointer transition",
                      isSelected
                        ? "bg-sky-400/10 shadow-[inset_0_0_0_1px_rgba(56,189,248,.25)]"
                        : "hover:bg-white/[0.04]",
                    ].join(" ")}
                  >
                    <td className={`px-6 ${rowPadY}`}>
                      <div className="flex items-center gap-3">
                        <div className="min-w-0">
                          <div className="font-semibold text-white/95 leading-tight">
                            {c.symbol ?? "—"}
                          </div>
                          <div className="text-[11px] text-white/35 truncate max-w-[260px]">
                            {c.pair_address ?? ""}
                          </div>
                        </div>
                        {/* optional sparkline */}
                        <div className="hidden xl:block text-sky-200">
                          <Sparkline points={series?.[key]} />
                        </div>
                      </div>
                    </td>

                    <td className={`px-2 ${rowPadY}`}>
                      <div className="flex flex-wrap gap-1.5">
                        {strongSetup && <Badge tone="emerald">🔥 Setup</Badge>}
                        {riskTone && (
                          <Badge tone={riskTone}>⚠ {wl?.list_type?.toUpperCase()} Risk</Badge>
                        )}
                        {typeof c?.age_minutes === "number" && c.age_minutes <= 180 && (
                          <Badge tone="sky">New</Badge>
                        )}
                      </div>
                    </td>

                    <td className={`px-2 ${rowPadY} text-white/80`}>{c.chain ?? "—"}</td>

                    <td className={`px-2 ${rowPadY} text-right tabular-nums font-semibold text-white/95`}>
                      {typeof c.score === "number" ? c.score.toFixed(2) : "—"}
                    </td>

                    <td className={`px-2 ${rowPadY} text-right tabular-nums text-white/70`}>
                      {typeof volLiq === "number" ? volLiq.toFixed(2) : "—"}
                    </td>

                    <td className={`px-2 ${rowPadY} text-right tabular-nums text-white/70`}>
                      ${fmtNum(c.liquidity_usd, 0)}
                    </td>

                    <td className={`px-2 ${rowPadY} text-right tabular-nums text-white/70`}>
                      ${fmtNum(c.volume_h24, 0)}
                    </td>

                    <td className={`px-2 ${rowPadY} text-right tabular-nums text-white/55`}>
                      {typeof c.age_minutes === "number" ? fmtNum(c.age_minutes, 0) : "—"}
                    </td>

                    <td className={`px-2 ${rowPadY} text-right tabular-nums`}>
                      {typeof c.price_change_h1 === "number" ? (
                        <span className={c.price_change_h1 >= 0 ? "text-emerald-200" : "text-rose-200"}>
                          {c.price_change_h1.toFixed(2)}%
                        </span>
                      ) : (
                        <span className="text-white/40">—</span>
                      )}
                    </td>

                    <td className={`px-2 ${rowPadY} text-white/65 text-xs max-w-[520px]`}>
                      <span className="text-white/60">🧠</span> {aiNote(c)}
                    </td>

                    <td className={`px-6 ${rowPadY}`}>
                      {c.url ? (
                        <a className="text-sky-300 hover:underline" href={c.url} target="_blank" rel="noreferrer">
                          Dex ↗
                        </a>
                      ) : (
                        <span className="text-white/30">—</span>
                      )}
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>

        <div className="px-6 py-4 text-xs text-white/40">
          Showing top {Math.min(60, items.length)} candidates (filtered).
        </div>
      </div>
    </Card>
  );
}
