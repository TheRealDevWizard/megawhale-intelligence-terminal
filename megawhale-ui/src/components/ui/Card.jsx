export default function Card({ title, right, children, className = "" }) {
  return (
    <section
      className={[
        "relative overflow-hidden rounded-2xl",
        "bg-white/[0.035] backdrop-blur-xl",
        "border border-white/10",
        "shadow-[0_22px_90px_-50px_rgba(0,0,0,.9)]",
        "transition duration-200",
        className,
      ].join(" ")}
    >
      {/* softer, wider neon wash */}
      <div className="pointer-events-none absolute inset-0 opacity-80">
        <div className="absolute -top-28 left-1/4 h-72 w-[720px] -translate-x-1/2 rounded-full bg-sky-500/10 blur-3xl" />
        <div className="absolute -top-36 left-2/3 h-72 w-[760px] -translate-x-1/2 rounded-full bg-fuchsia-500/10 blur-3xl" />
        <div className="absolute -bottom-40 left-1/2 h-80 w-[900px] -translate-x-1/2 rounded-full bg-emerald-500/8 blur-3xl" />
      </div>

      {(title || right) && (
        <header className="relative flex items-center justify-between gap-3 px-6 py-4 border-b border-white/10">
          <div className="text-[13px] font-semibold tracking-wide text-white/90">
            {title}
          </div>
          <div className="text-xs text-white/55">{right}</div>
        </header>
      )}

      <div className="relative px-6 py-5">{children}</div>

      {/* subtle inner shine line (helps kill “terminal box” feel) */}
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/10 to-transparent" />
    </section>
  );
}
