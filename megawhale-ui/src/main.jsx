
function showCrash(title, err) {
  const msg =
    typeof err === "string"
      ? err
      : err?.message || String(err);

  const stack =
    err?.stack ||
    err?.error?.stack ||
    err?.reason?.stack ||
    "";

  document.body.innerHTML = `
    <div style="padding:16px;font:14px/1.4 system-ui;white-space:pre-wrap;">
      <h1 style="margin:0 0 12px 0;font-size:18px;">${title}</h1>
      <div style="color:#b91c1c;margin-bottom:10px;">${msg}</div>
      <pre style="background:#0b1220;color:#e5e7eb;padding:12px;border-radius:10px;overflow:auto;">${stack}</pre>
      <div style="margin-top:10px;color:#6b7280;">
        Open DevTools → Console for the full import error from Vite.
      </div>
    </div>
  `;
}

window.addEventListener("error", (e) => {
  showCrash(
    "JS ERROR",
    e?.error || new Error(`${e.message}\n${e.filename}:${e.lineno}:${e.colno}`)
  );
});

window.addEventListener("unhandledrejection", (e) => {
  showCrash("PROMISE REJECTION", e?.reason || e);
});

// ✅ Dynamic import chain so the crash UI shows even if imports fail
(async () => {
  try {
    const React = (await import("react")).default;
    const ReactDOM = (await import("react-dom/client")).default;
    await import("./index.css");

    const App = (await import("./App.jsx")).default;

    ReactDOM.createRoot(document.getElementById("root")).render(
      React.createElement(React.StrictMode, null, React.createElement(App))
    );
  } catch (err) {
    showCrash("BOOT IMPORT FAILED", err);
    // Also log for terminal + console clarity
    console.error("BOOT IMPORT FAILED:", err);
  }
})();
