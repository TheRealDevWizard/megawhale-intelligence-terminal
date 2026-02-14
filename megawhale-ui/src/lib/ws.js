import { BASE } from "./api";

function makeSocket() {
  const u = new URL(BASE);
  const proto = u.protocol === "https:" ? "wss:" : "ws:";
  return new WebSocket(`${proto}//${u.host}/ws/live`);
}

// ✅ Backward-compatible export (in case any file still imports makeLiveSocket)
export function makeLiveSocket() {
  return makeSocket();
}

/**
 * connectLiveSocket({
 *   onStatus: (statusStr) => void,
 *   onMessage: (msgObj) => void,
 * })
 *
 * returns stop() to close and cancel reconnects
 */
export function connectLiveSocket({ onStatus, onMessage }) {
  let ws = null;
  let stopped = false;
  let attempt = 0;
  let timer = null;

  const setStatus = (s) => onStatus?.(s);

  const cleanup = () => {
    if (timer) {
      clearTimeout(timer);
      timer = null;
    }
    if (ws) {
      try {
        ws.close();
      } catch {}
      ws = null;
    }
  };

  const connect = () => {
    if (stopped) return;

    attempt += 1;
    setStatus(attempt === 1 ? "connecting" : `reconnecting (${attempt - 1})`);

    ws = makeSocket();

    ws.onopen = () => {
      attempt = 0;
      setStatus("connected");
    };

    ws.onclose = () => {
      if (stopped) return;
      setStatus("disconnected");

      const backoffMs = Math.min(15000, 500 * Math.pow(1.7, Math.max(0, attempt)));
      timer = setTimeout(connect, backoffMs);
    };

    ws.onerror = () => {
      setStatus("error");
      // onclose handles reconnect
    };

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        onMessage?.(msg);
      } catch {
        // ignore
      }
    };
  };

  connect();

  return () => {
    stopped = true;
    cleanup();
    setStatus("disconnected");
  };
}
