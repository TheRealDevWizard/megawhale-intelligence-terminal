import { BASE } from "./api";

export function makeLiveSocket() {
  const u = new URL(BASE);
  const proto = u.protocol === "https:" ? "wss:" : "ws:";
  return new WebSocket(`${proto}//${u.host}/ws/live`);
}
