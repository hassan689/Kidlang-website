# Deploying Kidlang for Free (Render + Vercel)

This guide deploys the Kidlang website at **$0 cost**:

- **Backend** (FastAPI runner) -> **Render** free web service
- **Frontend** (`frontend-react`, Vite + React) -> **Vercel** free static hosting

The Kidlang interpreter is included in this repo as a **git submodule** at
`./Kidlang` (from `https://github.com/hassan689/my-language.git`). The backend
runs it via `KIDLANG_PATH`.

> Important free-tier notes:
> - Render's free service **sleeps after ~15 min idle**, so the first "Run Code"
>   after a nap takes ~30-50s to wake. This is normal.
> - Game (`make window`) and sound programs need a display/audio device and will
>   not run on a headless server. Text programs (variables, loops, functions,
>   lists, dicts) run perfectly. The web playground is text-only, so this is fine.

---

## 0. One-time: push these changes

This repo now contains the deployment config. Commit and push everything,
including the submodule:

```bash
git add .
git commit -m "Add Render + Vercel deployment config and Kidlang submodule"
git push origin main
```

Because the interpreter is a submodule, anyone cloning later should use:

```bash
git clone --recursive https://github.com/hassan689/Kidlang-website.git
```

---

## 1. Deploy the backend on Render

1. Go to <https://render.com> and sign in (account: `tonnystark463@gmail.com`).
2. Click **New +** -> **Blueprint**.
3. Connect your GitHub and pick the **`hassan689/Kidlang-website`** repo.
4. Render reads `render.yaml` automatically and proposes a service named
   **`kidlang-api`**. Confirm and click **Apply**.
   - Runtime: Python
   - Root directory: `backend`
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Env var `KIDLANG_PATH=../Kidlang` (already set in the blueprint)
5. Wait for the first deploy to finish. Note the public URL, e.g.
   **`https://kidlang-api.onrender.com`**.
6. Verify it works:
   - Open `https://kidlang-api.onrender.com/health` -> should return
     `{"status":"ok","kidlang_path":"...Kidlang"}`.

> If you prefer the manual path instead of the Blueprint: New + -> Web Service ->
> pick the repo -> set Root Directory `backend`, the build/start commands above,
> and add the `KIDLANG_PATH=../Kidlang` env var by hand.

### Submodule requirement
Render checks out submodules automatically **only if the submodule repo is
public**. Make sure `https://github.com/hassan689/my-language` is public. If it
is private, either make it public or vendor the interpreter into the repo.

---

## 2. Deploy the frontend on Vercel

1. Go to <https://vercel.com> and sign in with GitHub.
2. **Add New... -> Project**, then import **`hassan689/Kidlang-website`**.
3. Set **Root Directory** to **`frontend-react`** (click *Edit* next to root dir).
   Vercel will detect Vite automatically:
   - Build command: `npm run build`
   - Output directory: `dist`
   - Install command: `npm install`
   (`vercel.json` in that folder already pins these plus SPA routing.)
4. Under **Environment Variables**, add:
   - **Name:** `VITE_API_BASE`
   - **Value:** your Render URL, e.g. `https://kidlang-api.onrender.com`
5. Click **Deploy**. You'll get a URL like `https://kidlang-website.vercel.app`.

> If you change `VITE_API_BASE` later, you must **redeploy** the frontend —
> Vite bakes env vars in at build time.

---

## 3. Verify end to end

1. Open your Vercel URL.
2. Go to the playground / editor and click **Run Code**.
3. First run may be slow (Render waking up). You should see real output, e.g.
   `5 5 5`.
4. Navigate directly to `/editor` and `/docs` and refresh — they should load
   (SPA rewrites handle this), not 404.

---

## Pre-deployment checklist / things to watch

- [x] **Interpreter bundled** as submodule at `./Kidlang` (was missing before —
      this was the #1 blocker; `runner.py` had no interpreter to call).
- [x] **`KIDLANG_PATH=../Kidlang`** set in `render.yaml` (verified locally:
      runs `make x 5 / repeat` -> `5 5 5`).
- [x] **Frontend API base** now reads `VITE_API_BASE` (was hardcoded to `""`).
- [x] **SPA routing** via `frontend-react/vercel.json` rewrites.
- [x] **CORS** already open in `backend/main.py` (`allow_origins=["*"]`).
- [x] **Backend deps** are minimal; `arcade`/`pygame` are lazy-imported, so the
      core runs on a headless server with just `fastapi/uvicorn/pydantic`.
- [x] **`backend/__pycache__`** removed from git tracking; `.gitignore` added.

### Known limitations
- Render free tier cold starts (~30-50s after idle).
- No graphics/sound execution on the server (text output only).
- There is an older plain-HTML `frontend/` folder in the repo; this deployment
  uses the React app in `frontend-react/`. The `frontend/` folder is ignored by
  these steps.

### Optional hardening (not required)
- Restrict CORS `allow_origins` to your Vercel domain instead of `*`.
- Add a tiny uptime pinger (e.g. cron-job.org hitting `/health`) to reduce cold
  starts, if you want the playground to feel snappier.
