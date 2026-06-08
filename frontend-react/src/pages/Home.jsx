import { useState } from "react";
import { Link } from "react-router-dom";
import Nav from "../components/Nav.jsx";
import Footer from "../components/Footer.jsx";
import CodeEditor from "../components/CodeEditor.jsx";
import RotatingText from "../components/RotatingText.jsx";
import { runKidlang } from "../api.js";

const KIDLANG_STARTER = `make score 0:
repeat 5 times:
    change score to score + 1:
    say "Score: " + score:
end
say "Kidlang finished!":`;

const HERO_SNIPPET = `make score 0:
make window 800 500 "My first game":
    background "yellow":
    make sprite player "player.png" at 400 300:
        move with arrows:
        speed 5:
    end
    when player hits ball:
        play note "D4":
        change score to score + 1:
        say "Hit! score is":
        say score:
    end
end`;

export default function Home() {
  const [code, setCode] = useState(KIDLANG_STARTER);
  const [output, setOutput] = useState(null);
  const [running, setRunning] = useState(false);

  async function handleRun() {
    setRunning(true);
    setOutput({ status: "loading", text: "Sending Kidlang code to the runner..." });
    try {
      const text = await runKidlang(code);
      setOutput({ status: "ok", text });
    } catch (err) {
      const offline = err instanceof TypeError;
      setOutput({
        status: "error",
        text: offline
          ? "Could not connect to the Kidlang backend. Start the FastAPI server on localhost:8000, then try again."
          : err.message,
      });
    } finally {
      setRunning(false);
    }
  }

  return (
    <>
      <Nav variant="landing" />

      <main>
        <section className="hero">
          <div className="pixel-field" aria-hidden="true"></div>
          <div className="container hero-grid">
            <div className="hero-copy">
              <p className="eyebrow">Programming language for young creators</p>
              <h1 className="hero-title hero-code">
                <span className="kid-keyword">say</span>
                <span className="kid-string">&quot;Code your own</span>
                <RotatingText
                  texts={["games", "stories", "songs", "worlds", "magic"]}
                  mainClassName="hero-rotate"
                  staggerFrom="last"
                  initial={{ y: "100%" }}
                  animate={{ y: 0 }}
                  exit={{ y: "-120%" }}
                  staggerDuration={0.025}
                  splitLevelClassName="hero-rotate-line"
                  transition={{ type: "spring", damping: 30, stiffness: 400 }}
                  rotationInterval={2000}
                  splitBy="characters"
                  auto
                  loop
                />
                <span className="kid-string">&quot;</span>
                <span className="kid-colon">:</span>
              </h1>
              <p className="hero-text">
                Kidlang turns programming ideas into readable English-style commands, so
                beginners can learn variables, loops, functions, lists, graphics, sound,
                and even the internet without fighting cryptic syntax first.
              </p>
              <div className="hero-actions">
                <a className="btn glitch-button" href="#live-demo">
                  <span>run kidlang()</span>
                </a>
                <a className="btn btn-ghost" href="#language">
                  See how it works
                </a>
              </div>
              <div className="hero-stats">
                <div>
                  <strong>English-like</strong>
                  <span>syntax</span>
                </div>
                <div>
                  <strong>Live</strong>
                  <span>runner</span>
                </div>
                <div>
                  <strong>Games</strong>
                  <span>and sounds</span>
                </div>
              </div>
            </div>

            <div className="hero-card">
              <div className="window-bar">
                <span></span>
                <span></span>
                <span></span>
                <p>game.kid</p>
              </div>
              <pre>
                <code>{HERO_SNIPPET}</code>
              </pre>
            </div>
          </div>
        </section>

        <section className="section" id="language">
          <div className="container split-section">
            <div>
              <p className="eyebrow">What is Kidlang?</p>
              <h2>A language built for the first win.</h2>
            </div>
            <div className="section-copy">
              <p>
                Kidlang keeps the mental model simple: make things, change values, repeat
                actions, say output, and react when something happens. It is designed for
                learning logic before memorizing punctuation-heavy language rules.
              </p>
              <div className="feature-grid">
                <article className="feature-card">
                  <span>01</span>
                  <h3>Plain commands</h3>
                  <p>
                    <code>make</code>, <code>change</code>, <code>repeat</code>, and{" "}
                    <code>say</code> read like classroom instructions.
                  </p>
                </article>
                <article className="feature-card">
                  <span>02</span>
                  <h3>Grows with the learner</h3>
                  <p>
                    Beyond the basics: lists, dictionaries, functions, file saving, internet
                    requests, sound, and game windows with sprites.
                  </p>
                </article>
                <article className="feature-card">
                  <span>03</span>
                  <h3>Real execution</h3>
                  <p>
                    The playground sends Kidlang code to the backend runner and shows the
                    real output on the page.
                  </p>
                </article>
              </div>
            </div>
          </div>
        </section>

        <section className="section demo-section" id="live-demo">
          <div className="container">
            <div className="section-heading">
              <p className="eyebrow">Live working of Kidlang</p>
              <h2>Try the language right here.</h2>
              <p>
                Change the code, press run, and watch how Kidlang executes. The sample
                starts with variables, loops, and output.
              </p>
            </div>

            <div className="playground">
              <div className="playground-header">
                <div>
                  <span className="status-dot"></span>
                  <strong>Kidlang Playground</strong>
                </div>
                <button className="btn btn-small" onClick={handleRun} disabled={running}>
                  {running ? "Running..." : "Run Code"}
                </button>
              </div>
              <div className="playground-grid">
                <div className="editor-pane">
                  <CodeEditor value={code} onChange={setCode} onRun={handleRun} />
                </div>
                <aside className="output-pane">
                  <div className="output-label">Console output</div>
                  <ConsoleOutput output={output} />
                </aside>
              </div>
            </div>
          </div>
        </section>

        <section className="section" id="syntax">
          <div className="container">
            <div className="section-heading">
              <p className="eyebrow">How it works</p>
              <h2>Kidlang maps ideas to simple verbs.</h2>
            </div>
            <div className="syntax-grid">
              <article className="syntax-card">
                <p className="syntax-label">Create data</p>
                <code>make score 0:</code>
                <span>Stores a value using a readable variable declaration.</span>
              </article>
              <article className="syntax-card">
                <p className="syntax-label">Change data</p>
                <code>change score to score + 1:</code>
                <span>Updates state without new symbols to memorize.</span>
              </article>
              <article className="syntax-card">
                <p className="syntax-label">Repeat logic</p>
                <code>repeat 5 times:</code>
                <span>Introduces loops with wording kids already understand.</span>
              </article>
              <article className="syntax-card">
                <p className="syntax-label">Show output</p>
                <code>say "Score: " + score:</code>
                <span>Prints messages and values to the console.</span>
              </article>
            </div>
          </div>
        </section>

        <section className="section cta-section">
          <div className="container cta-card">
            <div>
              <p className="eyebrow">Ready to build?</p>
              <h2>Move from readable code to real projects.</h2>
              <p>
                Open the full editor or read the docs to learn variables, loops, windows,
                sprites, collisions, and sound.
              </p>
            </div>
            <div className="cta-actions">
              <Link className="btn" to="/editor">
                Open Kidlang Editor
              </Link>
              <Link className="btn btn-ghost" to="/docs">
                Read Docs
              </Link>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </>
  );
}

function ConsoleOutput({ output }) {
  if (!output) {
    return (
      <div className="try-code-output">
        <span className="success">Ready. Run the Kidlang program.</span>
      </div>
    );
  }

  if (output.status === "loading") {
    return (
      <div className="try-code-output">
        <span className="muted">{output.text}</span>
      </div>
    );
  }

  if (output.status === "error") {
    return (
      <div className="try-code-output">
        <span className="error">{output.text}</span>
      </div>
    );
  }

  if (output.text === "") {
    return (
      <div className="try-code-output">
        <span className="muted">(program ran with no output)</span>
      </div>
    );
  }

  return (
    <div className="try-code-output">
      {output.text.split("\n").map((line, i) => (
        <div className="line" key={i}>
          {line}
        </div>
      ))}
    </div>
  );
}
