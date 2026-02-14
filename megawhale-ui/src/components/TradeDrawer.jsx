import { useEffect, useMemo, useState } from "react";
import Badge from "./ui/Badge";

function fmtNum(x, digits = 2) {
  if (typeof x !== "number" || Number.isNaN(x)) return "—";
  return x.toLocaleString(undefined, { maximumFractionDigits: digits });
}
function fmtPct(x) {
  if (typeof x !== "number" || Number.isNaN(x)) return "—";
  const sign = x > 0 ? "+" : "";
  return `${sign}${x.toFixed(2)}%`;
}

function toneFromWatchlist(listType) {
  if (listType === "black") return "rose";
  if (listType === "grey") return "amber";
  return "slate";
}

function clamp(n, a, b) {
  return Math.max(a, Math.min(b, n));
}

export default function TradeDrawer({ open, onClose, candidate, riskItem }) {
  // mount/unmount animation
  const [show, setShow] = useState(false);

  useEffect(() => {
    if (open) setShow(true);
    else {
      const t = setTimeout(() => setShow(false), 160);
      return () => clearTimeout(t);
    }
  }, [open]);

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === "Escape") onClose?.();
    };
    if (open) window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const listType = riskItem?.list_type; // "grey" | "black"
  const riskTone = toneFromWatchlist(listType);

  const pair = candidate?.pair_address || "";
  const chain = candidate?.chain || "";

  const volLiq = useMemo(() => {
    if (typeof candidate?.vol_liq_ratio === "number") return candidate.vol_liq_ratio;
    const v = typeof candidate?.volume_h24 === "number" ? candidate.volume_h24 : null;
    const l = typeof candidate?.liquidity_usd === "number" ? candidate.liquidity_usd : null;
    if (v === null || l === null) return null;
    return v / Math.max(l, 1);
  }, [candidate]);

  const setupStrength = useMemo(() => {
    const score = typeof candidate?.score === "number" ? candidate.score : null;
    const liq = typeof candidate?.liquidity_usd === "number" ? candidate.liquidity_usd : null;
    const v = volLiq;

    if (score === null || liq === null || v === null) return { label: "—", pct: 0 };
    // lightweight heuristic "strength meter" (tweak anytime)
    const raw = (score / 40) * 0.55 + clamp(v / 2.5, 0, 1) * 0.35 + clamp(liq / 250000, 0, 1) * 0.10;
    const pct = clamp(Math.round(raw * 100), 0, 100);
    const label = pct >= 75 ? "Strong" : pct >= 50 ? "Decent" : pct >= 30 ? "Weak" : "Low";
    return { label, pct };
  }, [candidate, volLiq]);

  const quickNote = useMemo(() => {
    const s = typeof candidate?.score === "number" ? candidate.score : null;
    const v = volLiq;
    const age = typeof candidate?.age_minutes === "number" ? candidate.age_minutes : null;
    const chg = typeof candidate?.price_change_h1 === "number" ? candidate.price_change_h1 : null;

    if (riskItem?.list_type === "black") return "Hard avoid: watchlist black flag. Do not engage.";
    if (riskItem?.list_type === "grey") return "Proceed carefully: watchlist grey flag. Wait for extra confirmation.";

    if (s !== null && v !== null && s > 20 && v > 0.8) return "Flow is strong vs liquidity — watch for continuation + protect entries.";
    if (chg !== null && Math.abs(chg) > 2.5) return "Very fast tape — likely noisy. Prefer pullback entry or trend confirmation.";
    if (age !== null && age < 60) return "Fresh launch window — spreads/slippage can be nasty. Size down.";
    if (v !== null && v < 0.25) return "Low flow vs liquidity — can chop. Only take A+ structure.";
    return "Neutral read. Use structure + risk gate; don’t force trades.";
  }, [candidate, volLiq, riskItem]);

  const copy = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // ignore
    }
  };

  if (!show) return null;

  return (
    <div className="fixed inset-0 z-40">
      {/* overlay */}
      <div
        className={[
          "absolute inset-0 bg-black/60 backdrop-blur-sm transition-opacity",
          open ? "opacity-100" : "opacity-0",
        ].join(" ")}
        onClick={onClose}
      />

      {/* panel */}
      <div
        className={[
          "absolute right-0 top-0 h-full w-[520px] max-w-[92vw]",
          "border-l border-white/10 bg-[#060915]/85 shadow-2xl",
          "transition-transform duration-200",
          open ? "translate-x-0" : "translate-x-full",
        ].join(" ")}
      >
        {/* top glow */}
        <div className="pointer-events-none absolute inset-x-0 top-0 h-28 bg-gradient-to-b from-fuchsia-500/15 via-sky-400/10 to-transparent" />

        <div className="relative flex h-full flex-col">
          {/* header */}
          <div className="flex items-start justify-between gap-3 border-b border-white/10 px-5 py-4">
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <div className="text-lg font-extrabold tracking-tight text-white truncate">
                  {candidate?.symbol ?? "—"}
                </div>
                <Badge tone="sky">{chain || "—"}</Badge>
                {typeof candidate?.age_minutes === "number" && candidate.age_minutes <= 180 && (
                  <Badge tone="emerald">new</Badge>
                )}
              </div>

              <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-white/60">
                {pair ? (
                  <>
                    <span className="truncate max-w-[340px]">{pair}</span>
                    <button
                      onClick={() => copy(pair)}
                      className="rounded-md border border-white/10 bg-white/5 px-2 py-1 text-[11px] text-white/70 hover:bg-white/10"
                    >
                      Copy
                    </button>
                  </>
                ) : (
                  <span>—</span>
                )}
              </div>

              <div className="mt-3 flex flex-wrap gap-2">
                {candidate?.url ? (
                  <a
                    href={candidate.url}
                    target="_blank"
                    rel="noreferrer"
                    className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-white/80 hover:bg-white/10"
                  >
                    DexScreener ↗
                  </a>
                ) : null}

                {riskItem ? (
                  <Badge tone={riskTone}>
                    ⚠️ {riskItem.list_type?.toUpperCase()} • {riskItem.reason || "flagged"}
                  </Badge>
                ) : (
                  <Badge tone="emerald">✓ No watchlist flag</Badge>
                )}
              </div>
            </div>

            <button
              onClick={onClose}
              className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-white/80 hover:bg-white/10"
              title="Esc"
            >
              Close
            </button>
          </div>

          {/* content */}
          <div className="flex-1 overflow-y-auto px-5 py-5">
            {/* strength meter */}
            <div className="mb-4 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
              <div className="flex items-center justify-between">
                <div className="text-xs font-semibold text-white/70">Setup strength</div>
                <div className="text-xs text-white/60">{setupStrength.label}</div>
              </div>
              <div className="mt-2 h-2 w-full rounded-full bg-black/40">
                <div
                  className="h-2 rounded-full bg-gradient-to-r from-rose-400/70 via-amber-300/70 to-emerald-300/70"
                  style={{ width: `${setupStrength.pct}%` }}
                />
              </div>
              <div className="mt-2 text-[11px] text-white/50">
                Heuristic meter (score + flow + liquidity). Tune thresholds whenever.
              </div>
            </div>

            {/* stats grid */}
            <div className="grid grid-cols-2 gap-3">
              <Stat label="Score" value={fmtNum(candidate?.score)} big />
              <Stat
                label="Δ 1h"
                value={fmtPct(candidate?.price_change_h1)}
                big
                valueClass={
                  typeof candidate?.price_change_h1 === "number"
                    ? candidate.price_change_h1 >= 0
                      ? "text-emerald-200"
                      : "text-rose-200"
                    : ""
                }
              />
              <Stat label="Liquidity" value={`$${fmtNum(candidate?.liquidity_usd, 0)}`} />
              <Stat label="Vol 24h" value={`$${fmtNum(candidate?.volume_h24, 0)}`} />
              <Stat label="Vol/Liq" value={volLiq !== null ? volLiq.toFixed(3) : "—"} />
              <Stat
                label="Age (min)"
                value={typeof candidate?.age_minutes === "number" ? candidate.age_minutes.toFixed(0) : "—"}
              />
            </div>

            {/* quick playbook */}
            <div className="mt-4 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
              <div className="text-xs font-semibold text-white/70">Playbook note</div>
              <div className="mt-2 text-sm leading-relaxed text-white/80">
                <span className="text-white/70">🧠</span> {candidate?.ai_note || quickNote}
              </div>

              <div className="mt-3 flex flex-wrap gap-2">
                <Badge tone="slate">Vol/Liq: {volLiq !== null ? volLiq.toFixed(2) : "—"}</Badge>
                {typeof candidate?.score === "number" && candidate.score > 20 && (
                  <Badge tone="emerald">🔥 setup</Badge>
                )}
                {riskItem?.list_type === "grey" && <Badge tone="amber">⚠️ extra confirm</Badge>}
                {riskItem?.list_type === "black" && <Badge tone="rose">⛔ avoid</Badge>}
              </div>
            </div>

            {/* actions */}
            <div className="mt-4 grid grid-cols-2 gap-3">
              <ActionButton
                label="Copy symbol"
                onClick={() => copy(candidate?.symbol || "")}
                hint={candidate?.symbol ? candidate.symbol : "—"}
              />
              <ActionButton
                label="Copy pair address"
                onClick={() => copy(pair)}
                hint={pair ? `${pair.slice(0, 8)}…${pair.slice(-6)}` : "—"}
                disabled={!pair}
              />
            </div>
          </div>

          {/* footer */}
          <div className="border-t border-white/10 px-5 py-3 text-xs text-white/45">
            Shortcuts: <span className="text-white/70">Esc</span> close •{" "}
            <span className="text-white/70">j/k</span> move •{" "}
            <span className="text-white/70">Enter</span> open •{" "}
            <span className="text-white/70">/</span> search
          </div>
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value, big = false, valueClass = "" }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
      <div className="text-[11px] font-semibold text-white/55">{label}</div>
      <div
        className={[
          "mt-1 font-semibold text-white",
          big ? "text-2xl" : "text-sm",
          valueClass,
        ].join(" ")}
      >
        {value}
      </div>
    </div>
  );
}

function ActionButton({ label, onClick, hint, disabled }) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={[
        "rounded-2xl border border-white/10 bg-white/[0.03] p-4 text-left",
        "hover:bg-white/[0.06] active:scale-[0.99] transition",
        disabled ? "opacity-40 cursor-not-allowed" : "",
      ].join(" ")}
    >
      <div className="text-xs font-semibold text-white/75">{label}</div>
      <div className="mt-1 text-[11px] text-white/45">{hint}</div>
    </button>
  );
}
