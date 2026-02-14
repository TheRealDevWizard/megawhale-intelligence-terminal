import { useEffect, useMemo, useState } from "react";

function toneStyles(tone) {
  switch (tone) {
    case "good":
      return "border-emerald-400/20 bg-emerald-400/10";
    case "warn":
      return "border-amber-400/20 bg-amber-400/10";
    case "bad":
      return "border-rose-400/20 bg-rose-400/10";
    default:
      return "border-white/10 bg-white/[0.04]";
  }
}

function toneIcon(tone) {
  switch (tone) {
    case "good":
      return "✅";
    case "warn":
      return "⚠️";
    case "bad":
      return "🚨";
    default:
      return "🔔";
  }
}

export default function ToastStack({ toasts, onDismiss }) {
  return (
    <div className="fixed right-4 top-4 z-50 flex w-[380px] max-w-[92vw] flex-col gap-2">
      {toasts.map((t) => (
        <Toast key={t.id} t={t} onDismiss={onDismiss} />
      ))}
    </div>
  );
}

function Toast({ t, onDismiss }) {
  // Optional: allow caller to pass tone + ttl; defaults keep current behavior
  const tone = t.tone || "default";
  const ttlMs = typeof t.ttlMs === "number" ? t.ttlMs : 4500;

  const [pct, setPct] = useState(100);
  const started = useMemo(() => Date.now(), []);

  useEffect(() => {
    const tick = () => {
      const elapsed = Date.now() - started;
      const next = 100 - (elapsed / ttlMs) * 100;
      setPct(Math.max(0, next));
    };
    const i = setInterval(tick, 50);
    return () => clearInterval(i);
  }, [started, ttlMs]);

  return (
    <div
      className={[
        "relative overflow-hidden rounded-2xl border p-3 shadow-2xl backdrop-blur",
        "bg-black/60",
        toneStyles(tone),
      ].join(" ")}
    >
      {/* progress bar */}
      <div className="absolute inset-x-0 bottom-0 h-[2px] bg-white/10">
        <div
          className="h-[2px] bg-white/40"
          style={{ width: `${pct}%` }}
        />
      </div>

      <div className="flex items-start justify-between gap-3">
        <div className="flex gap-3">
          <div className="mt-[1px] text-lg">{toneIcon(tone)}</div>
          <div>
            <div className="text-sm font-semibold text-white">{t.title}</div>
            <div className="mt-1 text-xs text-white/70">{t.body}</div>
          </div>
        </div>

        <button
          onClick={() => onDismiss?.(t.id)}
          className="rounded-md border border-white/10 bg-white/5 px-2 py-1 text-xs text-white/70 hover:bg-white/10"
          title="Dismiss"
        >
          ✕
        </button>
      </div>
    </div>
  );
}

