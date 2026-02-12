const BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

export async function getDashboard() {
  const res = await fetch(`${BASE}/api/dashboard`);
  if (!res.ok) throw new Error(`Dashboard fetch failed: ${res.status}`);
  return res.json();
}

export { BASE };
