// API base: same-origin "/run" in production (behind Nginx), localhost in dev.
// Use 127.0.0.1 (not "localhost") so we force IPv4 — uvicorn on 0.0.0.0 only
// binds IPv4, but browsers often resolve "localhost" to IPv6 (::1), which would
// fail to connect.
const API_BASE =
  location.hostname === "localhost" ||
  location.hostname === "127.0.0.1" ||
  location.hostname === "[::1]" ||
  location.hostname === "::1"
    ? "http://127.0.0.1:8000"
    : "";

// --- Kidlang syntax highlighting -------------------------------------------
CodeMirror.defineSimpleMode("kidlang", {
  start: [
    { regex: /#.*/, token: "comment" },
    { regex: /"(?:[^\\]|\\.)*?"/, token: "string" },
    {
      regex: /\b(make|change|to|with|say|give|back|if|otherwise|repeat|while|times|end|and|or|not|true|false|nil|play|note|beep|at|for|second|seconds)\b/,
      token: "keyword",
    },
    { regex: /\b\d+(\.\d+)?\b/, token: "number" },
    { regex: /[a-zA-Z_]\w*(?=\()/, token: "def" },
    { regex: /[+\-*/=<>!%&|]+/, token: "operator" },
  ],
});

const editor = CodeMirror.fromTextArea(document.getElementById("code"), {
  mode: "kidlang",
  theme: "dracula",
  lineNumbers: true,
  indentUnit: 4,
  lineWrapping: true,
  extraKeys: {
    "Ctrl-Enter": runCode,
    "Cmd-Enter": runCode,
    Tab: (cm) => cm.replaceSelection("    "),
  },
});

// --- Example programs -------------------------------------------------------
const examples = {
  hello: `say "Hello from Kidlang!":`,
  loop: `make score 0:\nrepeat 5 times:\n    change score to score + 1:\n    say score:\nend`,
  function: `to add with a and b:\n    give back a + b:\nend\n\nsay add(10, 20):`,
  ifelse: `make score 12:\nif score > 10:\n    say "big score!":\notherwise:\n    say "keep going!":\nend`,
  builtins: `say square(4):\nsay shout("hi"):\nsay pick(1, 10):\nsay flip():`,
};

function loadExample(name) {
  if (examples[name]) editor.setValue(examples[name]);
}

// --- Run --------------------------------------------------------------------
async function runCode() {
  const code = editor.getValue();
  const output = document.getElementById("output");
  const status = document.getElementById("status");
  const btn = document.getElementById("run-btn");

  btn.textContent = "Running…";
  btn.disabled = true;
  status.textContent = "";
  status.className = "status";
  output.innerHTML = "";

  try {
    const res = await fetch(`${API_BASE}/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
    const data = await res.json();

    if (data.error) {
      output.innerHTML = `<span class="error">${escapeHtml(data.error)}</span>`;
      status.textContent = "error";
      status.classList.add("status-error");
    } else {
      const text = (data.output || "").replace(/\n$/, "");
      output.innerHTML =
        text === ""
          ? `<span class="muted">(no output)</span>`
          : text
              .split("\n")
              .map((line) => `<div class="line">${escapeHtml(line)}</div>`)
              .join("");
      status.textContent = "done";
      status.classList.add("status-ok");
    }
  } catch (e) {
    output.innerHTML = `<span class="error">Could not connect to the server. Is the backend running?</span>`;
    status.textContent = "offline";
    status.classList.add("status-error");
  }

  btn.textContent = "Run ▸";
  btn.disabled = false;
}

function clearOutput() {
  document.getElementById("output").innerHTML = "";
  const status = document.getElementById("status");
  status.textContent = "";
  status.className = "status";
}

function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}
