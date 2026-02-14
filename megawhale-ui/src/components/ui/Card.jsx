
export default function Card({ title, right, children, className = "" }) {
  return (
    <section
      className={[
        "relative overflow-hidden rounded-2xl",
        "bg-white/[0.04] backdrop-blur-xl",
        "ring-1 ring-white/10",
        "shadow-[0_20px_80px_-40px_rgba(0,0,0,.85)]",
        "transition",
        className,
      ].join(" ")}
    >
      {/* soft neon wash */}
      <div className="pointer-events-none absolute inset-0 opacity-70">
        <div className="absolute -top-24 left-1/4 h-56 w-[520px] -translate-x-1/2 rounded-full bg-sky-500/10 blur-3xl" />
        <div className="absolute -top-28 left-2/3 h-56 w-[520px] -translate-x-1/2 rounded-full bg-fuchsia-500/10 blur-3xl" />
      </div>

      {(title || right) && (
        <header className="relative flex items-center justify-between gap-3 px-6 py-4 border-b border-white/10">
          <div className="text-sm font-semibold tracking-wide text-white/90">{title}</div>
          <div className="text-xs text-white/50">{right}</div>
        </header>
      )}

      <div className="relative px-6 py-5">{children}</div>
    </section>
  );
}

