import { useState } from "react";
import Nav from "../components/Nav.jsx";
import CodeEditor from "../components/CodeEditor.jsx";
import { runKidlang } from "../api.js";

const STARTER = `make score 0:
repeat 5 times:
    change score to score + 1:
    say score:
end`;

const EXAMPLES = {
  hello: `say "Hello from Kidlang!":`,
  loop: `make score 0:\nrepeat 5 times:\n    change score to score + 1:\n    say score:\nend`,
  function: `to add with a and b:\n    give back a + b:\nend\n\nsay add(10, 20):`,
  ifelse: `make score 12:\nif score > 10:\n    say "big score!":\notherwise:\n    say "keep going!":\nend`,
  lists: `make enemies ["slime", "bat", "dragon"]:\nappend(enemies, "wizard"):\nchange enemies[1] to "ghost":\nsay enemies:\nsay length(enemies):`,
  dicts: `make player {"name": "Milo", "health": 100, "level": 1}:\nsay player.name:\nchange player.health to 85:\nsay player["health"]:\nsay keys(player):`,
  builtins: `say square(4):\nsay sqrt(16):\nsay shout("hi"):\nsay replace("kidlang is fun", "fun", "cool"):\nsay pick(1, 10):`,
};

export default function Editor() {
  const [code, setCode] = useState(STARTER);
  const [output, setOutput] = useState(null);
  const [status, setStatus] = useState(null); // { text, kind: "ok" | "error" }
  const [running, setRunning] = useState(false);

  function loadExample(name) {
    if (EXAMPLES[name]) setCode(EXAMPLES[name]);
  }

  function clearOutput() {
    setOutput(null);
    setStatus(null);
  }

  async function handleRun() {
    setRunning(true);
    setStatus(null);
    setOutput(null);
    try {
      const text = await runKidlang(code);
      setOutput({ kind: "ok", text });
      setStatus({ text: "done", kind: "ok" });
    } catch (err) {
      if (err instanceof TypeError) {
        setOutput({
          kind: "error",
          text: "Could not connect to the server. Is the backend running?",
        });
        setStatus({ text: "offline", kind: "error" });
      } else {
        setOutput({ kind: "error", text: err.message });
        setStatus({ text: "error", kind: "error" });
      }
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="editor-page">
      <Nav variant="pages" />

      <div className="editor-layout">
        <div className="panel editor-panel">
          <div className="toolbar">
            <span className="toolbar-title">kidlang editor</span>
            <div className="toolbar-actions">
              <select
                value=""
                onChange={(e) => {
                  loadExample(e.target.value);
                  e.target.value = "";
                }}
              >
                <option value="">Load example…</option>
                <option value="hello">Hello world</option>
                <option value="loop">Repeat loop</option>
                <option value="function">Function</option>
                <option value="ifelse">If / otherwise</option>
                <option value="lists">Lists</option>
                <option value="dicts">Dictionaries</option>
                <option value="builtins">Built-in helpers</option>
              </select>
              <button className="btn-ghost" onClick={clearOutput}>
                Clear
              </button>
              <button className="btn-run" onClick={handleRun} disabled={running}>
                {running ? "Running…" : "Run ▸"}
              </button>
            </div>
          </div>
          <CodeEditor value={code} onChange={setCode} onRun={handleRun} minHeight="560px" />
          <div className="hint">
            Tip: press <kbd>Ctrl</kbd>+<kbd>Enter</kbd> to run.
          </div>
        </div>

        <div className="panel output-panel">
          <div className="toolbar">
            <span className="toolbar-title">output</span>
            <span className={`status${status ? ` status-${status.kind}` : ""}`}>
              {status?.text || ""}
            </span>
          </div>
          <div className="output">
            {output?.kind === "error" && <span className="error">{output.text}</span>}
            {output?.kind === "ok" &&
              (output.text === "" ? (
                <span className="muted">(no output)</span>
              ) : (
                output.text.split("\n").map((line, i) => (
                  <div className="line" key={i}>
                    {line}
                  </div>
                ))
              ))}
          </div>
        </div>
      </div>
    </div>
  );
}
