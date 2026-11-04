// Runs the real Kidlang interpreter (Python) inside the browser with Pyodide.
// No backend server is needed: the interpreter's .py files are served as
// static files from /kidlang/ (listed in /kidlang/files.json) and loaded into
// Pyodide's in-memory filesystem.
//
// Messages in:  { id, code }
// Messages out: { type: "ready" } | { type: "loadError", error }
//               { type: "result", id, output, error }

const PYODIDE_VERSION = "0.26.4";
const PYODIDE_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const KIDLANG_DIR = "/home/pyodide/kidlang";

importScripts(`${PYODIDE_URL}pyodide.js`);

const RUNNER = `
import io, sys, builtins, contextlib, importlib

def _kidlang_run(code):
    out, err = io.StringIO(), io.StringIO()
    path = "/tmp/program.kid"
    with open(path, "w", encoding="utf-8") as f:
        f.write(code)

    def _no_input(prompt=""):
        print(prompt, end="")
        raise EOFError

    old_input, old_argv = builtins.input, sys.argv
    builtins.input = _no_input
    sys.argv = ["main.py", path]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                import main as kid_main
                kid_main.main()
            except SystemExit:
                pass
            except Exception as exc:
                print(f"Oops! {type(exc).__name__}: {exc}", file=sys.stderr)
    finally:
        builtins.input, sys.argv = old_input, old_argv
    return out.getvalue(), err.getvalue()
`;

async function setup() {
  const pyodide = await loadPyodide({ indexURL: PYODIDE_URL });

  const base = new URL("kidlang/", self.location.href);
  const files = await (await fetch(new URL("files.json", base))).json();

  await Promise.all(
    files.map(async (rel) => {
      const res = await fetch(new URL(rel, base));
      if (!res.ok) throw new Error(`Could not load ${rel} (${res.status})`);
      const text = await res.text();
      const full = `${KIDLANG_DIR}/${rel}`;
      pyodide.FS.mkdirTree(full.slice(0, full.lastIndexOf("/")));
      pyodide.FS.writeFile(full, text);
    })
  );

  pyodide.runPython(`import sys; sys.path.insert(0, "${KIDLANG_DIR}")`);
  pyodide.runPython(RUNNER);
  return pyodide;
}

const ready = setup().then(
  (py) => {
    self.postMessage({ type: "ready" });
    return py;
  },
  (e) => {
    self.postMessage({ type: "loadError", error: String(e && e.message ? e.message : e) });
    throw e;
  }
);

self.onmessage = async (event) => {
  const { id, code } = event.data;
  let pyodide;
  try {
    pyodide = await ready;
  } catch (e) {
    return; // loadError already reported
  }
  try {
    const run = pyodide.globals.get("_kidlang_run");
    const result = run(code);
    const [output, error] = result.toJs();
    result.destroy();
    run.destroy();
    self.postMessage({ type: "result", id, output, error });
  } catch (e) {
    self.postMessage({ type: "result", id, output: "", error: `Oops! ${e.message || e}` });
  }
};
