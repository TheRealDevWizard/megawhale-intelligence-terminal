export default function HeaderBar({
  wsStatus,
  theme,
  setTheme,
  compact,
  setCompact,
  lastUpdated,
}) {
  const isDark = theme === "dark";

  const wsTone =
    wsStatus === "connected"
      ? "bg-emerald-500/15 text-emerald-200 ring-1 ring-emerald-400/25"
      : wsStatus?.includes("reconnect") || wsStatus === "connecting"
      ? "bg-amber-500/15 text-amber-200 ring-1 ring-amber-400/25"
      : "bg-rose-500/15 text-rose-200 ring-1 ring-rose-400/25";

  const shell = isDark
    ? "bg-slate-950/35"
    : "bg-white/60";

  const textSub = isDark ? "text-white/50" : "text-slate-600";

  return (
    <div className="sticky top-0 z-50">
      <div className={`relative border-b border-white/10 backdrop-blur-xl ${shell}`}>
        {/* cyber glow */}
        <div className="pointer-events-none absolute inset-0 opacity-80">
          <div className="absolute -top-24 left-1/2 h-72 w-[980px] -translate-x-1/2 rounded-full bg-sky-500/14 blur-3xl" />
          <div className="absolute -top-28 left-[35%] h-72 w-[780px] -translate-x-1/2 rounded-full bg-fuchsia-500/12 blur-3xl" />
          <div className="absolute -top-28 left-[70%] h-72 w-[780px] -translate-x-1/2 rounded-full bg-emerald-500/10 blur-3xl" />
        </div>

        <div className="relative mx-auto w-full max-w-[1400px] px-6 py-4">
          <div className="grid grid-cols-12 items-center gap-3">
            {/* Left */}
            <div className="col-span-4 flex items-center gap-3">
              <div className="grid h-10 w-10 place-items-center rounded-2xl bg-white/5 ring-1 ring-white/10">
                <span className="text-xl">🐋</span>
              </div>
              <div className="hidden sm:block">
                <div className="text-sm font-semibold text-white/90">MegaWhale</div>
                <div className={`text-[11px] ${textSub}`}>
                  {lastUpdated ? String(lastUpdated).replace("T", " ").slice(0, 19) : "—"}
                </div>
              </div>
            </div>

            {/* Center title */}
            <div className="col-span-4 text-center">
              <div className="text-base sm:text-lg font-extrabold tracking-tight">
                <span className="bg-gradient-to-r from-sky-300 via-fuchsia-300 to-emerald-200 bg-clip-text text-transparent drop-shadow">
                  Intelligence Terminal
                </span>
              </div>
              <div className={`mt-0.5 hidden sm:block text-[11px] ${textSub}`}>
                / search • J/K navigate • Enter open • Esc close • T theme • C compact
              </div>
            </div>

            {/* Right controls */}
            <div className="col-span-4 flex justify-end items-center gap-2">
              <span className={`px-3 py-1 rounded-full text-xs font-semibold ${wsTone}`}>
                WS: {wsStatus}
              </span>

              <button
                className="px-3 py-1 rounded-xl text-xs font-semibold bg-white/5 ring-1 ring-white/10 hover:bg-white/10"
                onClick={() => setCompact((x) => !x)}
                title="Toggle Compact (C)"
              >
                {compact ? "Compact: ON" : "Compact: OFF"}
              </button>

              <button
                className="px-3 py-1 rounded-xl text-xs font-semibold bg-white/5 ring-1 ring-white/10 hover:bg-white/10"
                onClick={() => setTheme((x) => (x === "dark" ? "light" : "dark"))}
                title="Toggle Theme (T)"
              >
                {theme === "dark" ? "🌙 Dark" : "☀️ Light"}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}


