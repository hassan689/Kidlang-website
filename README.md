# Kidlang Website

A small website for the [Kidlang](../Kidlang) language: a landing page, an
online editor (CodeMirror), docs, and a FastAPI backend that runs Kidlang code
safely with a timeout.

The frontend is a **React app** (Vite + React Router). The original static
HTML version is kept in `frontend/` for reference; the React app in
`frontend-react/` is the one to develop and deploy.

```
kidlang-website/
├── backend/
│   ├── main.py          # FastAPI server (POST /run, GET /health)
│   ├── runner.py        # runs Kidlang code in a subprocess with a 5s timeout
│   └── requirements.txt
├── frontend-react/      # React frontend (Vite)
│   ├── index.html       # Vite HTML entry
│   ├── package.json
│   ├── vite.config.js   # dev server + /run, /health proxy to the backend
│   └── src/
│       ├── main.jsx         # app entry + router
│       ├── App.jsx          # routes: / , /editor , /docs
│       ├── index.css        # all styles (ported from the static site)
│       ├── api.js           # fetch helper for POST /run
│       ├── kidlangMode.js   # CodeMirror 6 Kidlang syntax highlighting
│       ├── components/      # Nav, Footer, CodeEditor
│       └── pages/           # Home, Editor, Docs
├── frontend/            # original static HTML version (reference)
└── nginx.conf           # production web server config
```

## How the backend finds Kidlang

`runner.py` runs the real interpreter from your Kidlang project instead of
duplicating it. It looks for the folder containing `main.py` in this order:

1. The `KIDLANG_PATH` environment variable, if set.
2. `../Kidlang` (relative to this repo) and `~/Desktop/Kidlang`.

Check what it resolved to at any time via `GET /health`.

## Run it locally (dev)

**Terminal 1 — backend:**

```bash
cd backend
pip install -r requirements.txt
# optional: point at a custom Kidlang location
#   Windows (PowerShell):  $env:KIDLANG_PATH="C:\Users\you\Desktop\Kidlang"
#   Linux/macOS:           export KIDLANG_PATH=~/Desktop/Kidlang
uvicorn main:app --host 0.0.0.0 --port 8000
```

**Terminal 2 — frontend (React):**

```bash
cd frontend-react
npm install
npm run dev
```

Open <http://localhost:3000/>. The Vite dev server proxies `/run` and
`/health` to the backend on `127.0.0.1:8000`, so the app uses same-origin
calls everywhere — no CORS or port juggling in dev either.

Routes: `/` (landing), `/editor` (online editor), `/docs` (documentation).

## Production (Nginx + uvicorn)

1. Build the frontend: `cd frontend-react && npm run build` (outputs `dist/`).
2. Copy `frontend-react/dist/` to `/var/www/kidlang` (or edit `root` in
   `nginx.conf`).
3. Run the backend as a service, e.g.
   `uvicorn main:app --host 127.0.0.1 --port 8000`.
4. Install `nginx.conf` into `/etc/nginx/sites-available/` and reload Nginx.

In production the app calls `/run` on the same origin, which Nginx proxies
to the backend. The `try_files … /index.html` rule lets client-side routes
(`/editor`, `/docs`) work on direct visits and refreshes.

## A note on games, sound, and camera

The web runner is text-only. Programs that open a pygame window, play audio, or
use the camera need a display/audio/camera device and won't work through the
browser (they may also hang and get killed by the 5s timeout). The text
features — `say`, `make`, `repeat`, `if`, functions, and the built-in helpers —
all work great.
