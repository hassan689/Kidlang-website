// In dev, Vite proxies "/run" and "/health" to the FastAPI backend
// (see vite.config.js), so the same-origin path works locally.
// In production (e.g. Vercel), set VITE_API_BASE to the deployed backend URL
// (e.g. https://kidlang-api.onrender.com). The trailing slash is stripped so
// both "https://host" and "https://host/" work.
const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");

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
