// Same-origin "/run" in production, localhost during local development.
const API_BASE =
  location.hostname === "localhost" ||
  location.hostname === "127.0.0.1" ||
  location.hostname === "[::1]" ||
  location.hostname === "::1"
    ? "http://127.0.0.1:8000"
    : "";

const kidlangStarter = `make score 0:
repeat 5 times:
    change score to score + 1:
    say "Score: " + score:
end
say "Kidlang finished!":`;

let tryEditor;

if (typeof CodeMirror !== "undefined" && CodeMirror.defineSimpleMode) {
  CodeMirror.defineSimpleMode("kidlang", {
    start: [
      { regex: /#.*/, token: "comment" },
      { regex: /"(?:[^\\]|\\.)*?"/, token: "string" },
      {
        regex: /\b(make|change|to|with|say|give|back|if|otherwise|repeat|while|times|end|and|or|not|true|false|nil|play|note|beep|at|for|second|seconds|window|background|sprite|move|speed|when|hits|bounce|around|in|size)\b/,
        token: "keyword",
      },
      { regex: /\b\d+(\.\d+)?\b/, token: "number" },
      { regex: /[a-zA-Z_]\w*(?=\()/, token: "def" },
      { regex: /[+\-*/=<>!%&|]+/, token: "operator" },
    ],
  });
}

document.addEventListener("DOMContentLoaded", () => {
  const textarea = document.getElementById("try-code-textarea");

  if (!textarea || typeof CodeMirror === "undefined") {
    return;
  }

  tryEditor = CodeMirror.fromTextArea(textarea, {
    mode: "kidlang",
    theme: "dracula",
    lineNumbers: true,
    indentUnit: 4,
    lineWrapping: true,
    viewportMargin: Infinity,
  });

  tryEditor.setValue(kidlangStarter);
});

async function runTryCode() {
  if (!tryEditor) {
    return;
  }

  const code = tryEditor.getValue();
  const consoleEl = document.getElementById("try-code-console");
  const runBtn = document.getElementById("try-run-btn");

  runBtn.disabled = true;
  runBtn.textContent = "Running...";
  consoleEl.innerHTML = '<span class="muted">Sending Kidlang code to the runner...</span>';

  try {
    const res = await fetch(`${API_BASE}/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });

    const data = await res.json();

    if (!res.ok || data.error) {
      consoleEl.innerHTML = `<span class="error">${escapeHtml(data.error || "Kidlang runner returned an error.")}</span>`;
      return;
    }

    const text = (data.output || "").replace(/\n$/, "");
    consoleEl.innerHTML =
      text === ""
        ? '<span class="muted">(program ran with no output)</span>'
        : text
            .split("\n")
            .map((line) => `<div class="line">${escapeHtml(line)}</div>`)
            .join("");
  } catch (error) {
    consoleEl.innerHTML =
      '<span class="error">Could not connect to the Kidlang backend. Start the FastAPI server on localhost:8000, then try again.</span>';
  } finally {
    runBtn.disabled = false;
    runBtn.textContent = "Run Code";
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}
