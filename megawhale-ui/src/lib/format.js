export function n2(x, digits = 2) {
  return typeof x === "number" && Number.isFinite(x) ? x.toFixed(digits) : "—";
}
export function n0(x) {
  return typeof x === "number" && Number.isFinite(x) ? Math.round(x).toLocaleString() : "—";
}
export function money(x) {
  return typeof x === "number" && Number.isFinite(x) ? x.toLocaleString(undefined, { maximumFractionDigits: 0 }) : "—";
}
export function shortAddr(addr) {
  if (!addr || typeof addr !== "string") return "—";
  if (addr.length <= 12) return addr;
  return `${addr.slice(0, 6)}…${addr.slice(-4)}`;
}
