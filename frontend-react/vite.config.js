import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// During local dev, proxy API calls to the FastAPI backend so the frontend can
// use same-origin "/run" everywhere (matching production behind Nginx).
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      "/run": "http://127.0.0.1:8000",
      "/health": "http://127.0.0.1:8000",
    },
  },
});
