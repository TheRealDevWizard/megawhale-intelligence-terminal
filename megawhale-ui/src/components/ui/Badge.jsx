
export function Badge({ tone = "slate", children, className = "" }) {
  const tones = {
    slate:
      "border-white/10 bg-white/5 text-white/80",
    emerald:
      "border-emerald-400/25 bg-emerald-400/10 text-emerald-200",
    rose:
      "border-rose-400/25 bg-rose-400/10 text-rose-200",
    amber:
      "border-amber-400/25 bg-amber-400/10 text-amber-200",
    sky:
      "border-sky-400/25 bg-sky-400/10 text-sky-200",
    fuchsia:
      "border-fuchsia-400/25 bg-fuchsia-400/10 text-fuchsia-200",
  };

  return (
    <span
      className={[
        "inline-flex items-center gap-1 rounded-full border px-2 py-0.5",
        "text-[11px] leading-none font-semibold tracking-wide",
        tones[tone] || tones.slate,
        className,
      ].join(" ")}
    >
      {children}
    </span>
  );
}

export default Badge;
