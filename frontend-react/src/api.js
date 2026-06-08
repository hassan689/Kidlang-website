// In dev, Vite proxies "/run" and "/health" to the FastAPI backend
// (see vite.config.js). In production behind Nginx, "/run" is same-origin too.
// So we can always call the same-origin path.
const API_BASE = "";

export async function runKidlang(code) {
  const res = await fetch(`${API_BASE}/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ code }),
  });

  const data = await res.json();

  if (!res.ok || data.error) {
    throw new Error(data.error || "Kidlang runner returned an error.");
  }

  return (data.output || "").replace(/\n$/, "");
}
