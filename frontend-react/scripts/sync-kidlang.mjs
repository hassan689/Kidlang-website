// Copies the Kidlang interpreter's Python files into public/kidlang/ so the
// browser can load them with Pyodide, and writes public/kidlang/files.json.
//
// Source: ../Kidlang (the interpreter submodule). If it isn't there (e.g. the
// host didn't check out submodules) the already-committed copy in
// public/kidlang/ is used as-is.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const src = path.resolve(here, "..", "..", "Kidlang");
const dest = path.resolve(here, "..", "public", "kidlang");

if (!fs.existsSync(path.join(src, "main.py"))) {
  console.log(`[sync-kidlang] ${src} not found; using existing public/kidlang copy.`);
  process.exit(0);
}

function collect(dir, rel = "") {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === "__pycache__" || entry.name.startsWith(".")) continue;
    const r = rel ? `${rel}/${entry.name}` : entry.name;
    if (entry.isDirectory()) out.push(...collect(path.join(dir, entry.name), r));
    else if (entry.name.endsWith(".py")) out.push(r);
  }
  return out;
}

const files = ["main.py", ...collect(path.join(src, "compiler"), "compiler")];

fs.rmSync(dest, { recursive: true, force: true });
for (const rel of files) {
  const target = path.join(dest, rel);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.copyFileSync(path.join(src, rel), target);
}
fs.writeFileSync(path.join(dest, "files.json"), JSON.stringify(files, null, 2) + "\n");
console.log(`[sync-kidlang] copied ${files.length} files from ${src}`);
