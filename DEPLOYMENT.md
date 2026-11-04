# Deploying Kidlang for Free (no server, no credit card)

The playground runs the **real Kidlang interpreter inside the visitor's
browser** using [Pyodide](https://pyodide.org) (Python compiled to
WebAssembly). There is no backend to host, so the whole site is plain static
files and can be hosted free on Vercel, Netlify, or GitHub Pages.

How it works:

- `frontend-react/public/kidlang/` holds a copy of the interpreter's `.py`
  files (plus `files.json`, the list of them).
- `frontend-react/public/kidlang-worker.js` loads Pyodide from the jsDelivr
  CDN, writes those files into Pyodide's memory, and runs `main.py` on the
  user's code in a Web Worker.
- `frontend-react/src/api.js` talks to the worker and stops any program that
  runs longer than 5 seconds (infinite loops), then starts a fresh worker.
- `npm run dev` / `npm run build` first run `scripts/sync-kidlang.mjs`, which
  refreshes `public/kidlang/` from the `../Kidlang` submodule. If the
  submodule isn't checked out, the committed copy is used, so deploys work
  either way.

> The old FastAPI `backend/` and `render.yaml` are no longer needed for the
> website. They are kept only for reference.

---

## 1. Push the changes

```bash
git add .
git commit -m "Run Kidlang in the browser with Pyodide (no backend)"
git push origin main
```

When you change the interpreter, run `npm run build` (or `npm run dev`) once in
`frontend-react` so `public/kidlang/` is refreshed, then commit it.

## 2. Deploy on Vercel (free Hobby plan, no card)

1. Go to <https://vercel.com> -> **Sign Up** -> **Continue with GitHub**.
   Choose the **Hobby** (free) plan.
2. **Add New... -> Project** and import **`hassan689/Kidlang-website`**.
3. Set **Root Directory** to **`frontend-react`**. Vercel detects Vite; the
   build settings are already in `frontend-react/vercel.json`.
4. No environment variables are needed. Click **Deploy**.
5. You get a URL like `https://kidlang-website.vercel.app`.

### Alternative: Netlify (also free, no card)

New site -> Import from GitHub -> pick the repo -> **Base directory**
`frontend-react`. `netlify.toml` already sets the build command, publish
folder, and SPA redirects.

## 3. Check it works

1. Open your URL and go to the editor.
2. Click **Run**. The first run takes a few seconds while Pyodide downloads
   (it is cached by the browser afterwards); later runs are instant.
3. Refresh on `/editor` and `/docs`; they should load, not 404.

## Limitations

- Text programs only (variables, loops, functions, lists, dicts, builtins).
  Games (`make window`) and sound need a desktop and won't run in the browser.
- `ask(...)` has no keyboard input in the web editor yet; it returns an empty
  answer.
- Network builtins depend on what the browser allows (CORS), so they may fail.
