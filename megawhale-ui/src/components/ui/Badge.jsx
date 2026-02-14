export function Badge({ tone = "slate", children, className = "" }) {
  const tones = {
    slate: "border-white/10 bg-white/5 text-white/80",
    emerald: "border-emerald-400/20 bg-emerald-400/10 text-emerald-200",
    rose: "border-rose-400/20 bg-rose-400/10 text-rose-200",
    amber: "border-amber-400/20 bg-amber-400/10 text-amber-200",
    sky: "border-sky-400/20 bg-sky-400/10 text-sky-200",
    fuchsia: "border-fuchsia-400/20 bg-fuchsia-400/10 text-fuchsia-200",
  };

  return (
    <span
      className={[
        "inline-flex items-center gap-1 rounded-full border px-2.5 py-1",
        "text-[11px] leading-none font-semibold tracking-wide",
        "shadow-[0_0_0_1px_rgba(255,255,255,.04)_inset]",
        tones[tone] || tones.slate,
        className,
      ].join(" ")}
    >
      {children}
    </span>
  );
}

export default Badge;

