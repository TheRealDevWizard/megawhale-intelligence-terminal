const BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

async function fetchJson(url, { timeoutMs = 8000, retry = 1 } = {}) {
  for (let attempt = 0; attempt <= retry; attempt++) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);

    try {
      const res = await fetch(url, {
        headers: { "Accept": "application/json" },
        signal: ctrl.signal,
      });

      clearTimeout(timer);

      if (!res.ok) {
        // try to include response body for easier debugging
        let body = "";
        try {
          body = await res.text();
        } catch {
          body = "";
        }
        throw new Error(`HTTP ${res.status} ${res.statusText}${body ? ` — ${body.slice(0, 200)}` : ""}`);
      }

      return res.json();
    } catch (err) {
      clearTimeout(timer);

      const isLast = attempt === retry;
      if (isLast) throw err;

      // small backoff before retry
      await new Promise((r) => setTimeout(r, 250 * (attempt + 1)));
    }
  }
}

export async function getDashboard() {
  return fetchJson(`${BASE}/api/dashboard`, { timeoutMs: 8000, retry: 1 });
}

export { BASE };
