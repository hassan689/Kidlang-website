import { Link } from "react-router-dom";
import Nav from "../components/Nav.jsx";

// Features that need a terminal, audio device, screen, or filesystem and so
// only work when you run Kidlang on your own computer (not the browser runner).
function MachineOnly({ children }) {
  return (
    <div className="doc-note">
      <span aria-hidden="true">💻</span>
      <p style={{ margin: 0 }}>
        <strong>Runs on your computer.</strong> {children}
      </p>
    </div>
  );
}

export default function Docs() {
  return (
    <div className="docs-page">
      <Nav variant="pages" />

      <div className="docs-layout">
        <nav className="sidebar">
          <a href="#start">Getting started</a>
          <a href="#say">Saying things</a>
          <a href="#variables">Variables</a>
          <a href="#math">Math &amp; text</a>
          <a href="#lists">Lists</a>
          <a href="#dicts">Dictionaries</a>
          <a href="#loops">Loops</a>
          <a href="#ifelse">If / otherwise</a>
          <a href="#functions">Functions</a>
          <a href="#input">Asking questions</a>
          <a href="#builtins">Built-in helpers</a>
          <a href="#files">Files</a>
          <a href="#internet">The internet</a>
          <a href="#sound">Sound</a>
          <a href="#games">Games &amp; windows</a>
        </nav>

        <main className="doc-content">
          <section id="start">
            <h2>Getting started</h2>
            <p>
              Kidlang is a tiny language that reads like English. Every statement ends with
              a colon <code>:</code>, blocks close with <code>end</code>, and comments start
              with <code>#</code>.
            </p>
            <pre>{`# this is a comment
say "Hello from Kidlang!":`}</pre>
            <p>
              Try any text snippet on this page by pasting it into the{" "}
              <Link to="/editor">online editor</Link>. Features marked{" "}
              <strong style={{ color: "#ffe66d" }}>💻 Runs on your computer</strong> need a
              terminal, speakers, a screen, or files, so run those with the Kidlang
              interpreter on your own machine.
            </p>
          </section>

          <section id="say">
            <h2>Saying things</h2>
            <p>
              Use <code>say</code> to print a value to the screen.
            </p>
            <pre>{`say "Welcome!":
say 42:
say 3 + 4:`}</pre>
          </section>

          <section id="variables">
            <h2>Variables</h2>
            <p>
              Create a value with <code>make</code>, and update it later with{" "}
              <code>change … to</code>. Values can be numbers, text, <code>true</code>,{" "}
              <code>false</code>, or <code>nil</code> (nothing).
            </p>
            <pre>{`make score 0:
make name "Ali":
make pi 3.14:
make ready true:

change score to 10:`}</pre>
          </section>

          <section id="math">
            <h2>Math &amp; text</h2>
            <p>
              Kidlang understands the usual operators: <code>+ - * / % **</code> and
              comparisons <code>{"== != < > <= >="}</code>. Combine conditions with{" "}
              <code>and</code>, <code>or</code>, and <code>not</code>.
            </p>
            <pre>{`say 10 + 5:
say 10 / 2:
say 2 ** 3:
say 10 % 3:
say "Hi, " + name:`}</pre>
          </section>

          <section id="lists">
            <h2>Lists</h2>
            <p>
              A list holds many values in order. Write one with square brackets, read an
              item with <code>list[index]</code> (counting from <code>0</code>), and change
              an item with <code>change list[index] to …</code>.
            </p>
            <pre>{`make enemies ["slime", "bat", "dragon"]:
say enemies[0]:
change enemies[1] to "ghost":

append(enemies, "wizard"):
say enemies:
say length(enemies):`}</pre>
          </section>

          <section id="dicts">
            <h2>Dictionaries</h2>
            <p>
              A dictionary pairs <em>keys</em> with <em>values</em> — perfect for describing
              one thing with many properties. Read or change a value with{" "}
              <code>thing.key</code> or <code>thing["key"]</code>.
            </p>
            <pre>{`make player {"name": "Milo", "health": 100, "level": 1}:
say player.name:
say player["health"]:

change player.health to 85:
change player["level"] to player.level + 1:

say has(player, "name"):
say keys(player):`}</pre>
          </section>

          <section id="loops">
            <h2>Loops</h2>
            <p>
              Repeat a block a fixed number of times with <code>repeat … times</code>.
            </p>
            <pre>{`make score 0:
repeat 5 times:
    change score to score + 1:
    say score:
end`}</pre>
            <p>
              Or keep going while a condition is true with <code>repeat while</code>.
            </p>
            <pre>{`repeat while score > 0:
    change score to score - 1:
    say score:
end`}</pre>
          </section>

          <section id="ifelse">
            <h2>If / otherwise</h2>
            <p>
              Make decisions with <code>if</code> and an optional <code>otherwise</code>.
            </p>
            <pre>{`if score > 10:
    say "big score!":
otherwise:
    say "keep going!":
end`}</pre>
          </section>

          <section id="functions">
            <h2>Functions</h2>
            <p>
              Define a function with <code>to</code> … <code>with</code>, and return a value
              using <code>give back</code>. Separate parameters with <code>and</code>.
            </p>
            <pre>{`to add with a and b:
    give back a + b:
end

say add(10, 20):`}</pre>
          </section>

          <section id="input">
            <h2>Asking questions</h2>
            <MachineOnly>
              <code>ask</code> and <code>ask_number</code> read what someone types, so they
              need a terminal and won't work in the browser playground.
            </MachineOnly>
            <p>
              Use <code>ask</code> to get text back, or <code>ask_number</code> to get a
              number you can do math with.
            </p>
            <pre>{`make name ask("What is your name? "):
say "Hello, " + name + "!":

make age ask_number("How old are you? "):
say "Next year you will be:":
say age + 1:`}</pre>
          </section>

          <section id="builtins">
            <h2>Built-in helpers</h2>
            <p>Kidlang ships with helpers for math, text, lists, dictionaries, and luck.</p>

            <p className="doc-subhead">Math</p>
            <table className="doc-table">
              <tbody>
                <tr>
                  <th>Function</th>
                  <th>What it does</th>
                </tr>
                <tr><td><code>square(n)</code></td><td>n × n</td></tr>
                <tr><td><code>cube(n)</code></td><td>n × n × n</td></tr>
                <tr><td><code>half(n)</code></td><td>n ÷ 2</td></tr>
                <tr><td><code>round(n)</code></td><td>nearest whole number</td></tr>
                <tr><td><code>floor(n)</code></td><td>round down</td></tr>
                <tr><td><code>ceiling(n)</code></td><td>round up</td></tr>
                <tr><td><code>abs(n)</code></td><td>distance from zero (always positive)</td></tr>
                <tr><td><code>sqrt(n)</code></td><td>square root</td></tr>
                <tr><td><code>min(a, b)</code></td><td>the smaller of two numbers</td></tr>
                <tr><td><code>max(a, b)</code></td><td>the bigger of two numbers</td></tr>
                <tr><td><code>sin(a)</code>, <code>cos(a)</code>, <code>tan(a)</code></td><td>trig, with the angle in degrees</td></tr>
              </tbody>
            </table>

            <p className="doc-subhead">Text</p>
            <table className="doc-table">
              <tbody>
                <tr>
                  <th>Function</th>
                  <th>What it does</th>
                </tr>
                <tr><td><code>shout(text)</code></td><td>UPPERCASE the text</td></tr>
                <tr><td><code>whisper(text)</code></td><td>lowercase the text</td></tr>
                <tr><td><code>copy(text, n)</code></td><td>repeat text n times</td></tr>
                <tr><td><code>length(text)</code></td><td>how many characters</td></tr>
                <tr><td><code>contains(text, part)</code></td><td>is part somewhere inside?</td></tr>
                <tr><td><code>find(text, part)</code></td><td>position of part (or -1)</td></tr>
                <tr><td><code>replace(text, old, new)</code></td><td>swap every old for new</td></tr>
                <tr><td><code>split(text, separator)</code></td><td>break text into a list</td></tr>
                <tr><td><code>join(list, separator)</code></td><td>glue a list into text</td></tr>
              </tbody>
            </table>

            <p className="doc-subhead">Lists &amp; dictionaries</p>
            <table className="doc-table">
              <tbody>
                <tr>
                  <th>Function</th>
                  <th>What it does</th>
                </tr>
                <tr><td><code>length(thing)</code></td><td>how many items</td></tr>
                <tr><td><code>append(list, item)</code></td><td>add an item to the end</td></tr>
                <tr><td><code>pop(list)</code></td><td>remove and return the last item</td></tr>
                <tr><td><code>contains(thing, value)</code></td><td>is the value/key inside?</td></tr>
                <tr><td><code>remove(thing, index_or_key)</code></td><td>take an item out</td></tr>
                <tr><td><code>keys(dict)</code></td><td>list of the dictionary's keys</td></tr>
                <tr><td><code>values(dict)</code></td><td>list of the dictionary's values</td></tr>
                <tr><td><code>has(dict, key)</code></td><td>does the dictionary have this key?</td></tr>
              </tbody>
            </table>

            <p className="doc-subhead">Random</p>
            <table className="doc-table">
              <tbody>
                <tr>
                  <th>Function</th>
                  <th>What it does</th>
                </tr>
                <tr><td><code>pick(low, high)</code></td><td>random whole number in range</td></tr>
                <tr><td><code>flip()</code></td><td>random "yes" or "no"</td></tr>
              </tbody>
            </table>

            <pre>{`say sqrt(16):
say max(4, 9):
say replace("kidlang is fun", "fun", "cool"):
say split("a,b,c", ","):
say pick(1, 10):`}</pre>
          </section>

          <section id="files">
            <h2>Files</h2>
            <MachineOnly>
              Reading and writing files happens on the computer running Kidlang.
            </MachineOnly>
            <p>Save text to a file, read it back, add to it, or check if it exists.</p>
            <table className="doc-table">
              <tbody>
                <tr>
                  <th>Function</th>
                  <th>What it does</th>
                </tr>
                <tr><td><code>write_file(name, text)</code></td><td>save text (replaces the file)</td></tr>
                <tr><td><code>append_file(name, text)</code></td><td>add text to the end</td></tr>
                <tr><td><code>read_file(name)</code></td><td>read the whole file as text</td></tr>
                <tr><td><code>file_exists(name)</code></td><td>true if the file is there</td></tr>
              </tbody>
            </table>
            <pre>{`write_file("scores.txt", "Milo: 100"):
say file_exists("scores.txt"):
say read_file("scores.txt"):`}</pre>
          </section>

          <section id="internet">
            <h2>The internet</h2>
            <MachineOnly>
              These reach out to the web, so run them on your own machine (the browser
              playground stops programs after a few seconds).
            </MachineOnly>
            <p>Grab a web page, read JSON data, or download a file.</p>
            <table className="doc-table">
              <tbody>
                <tr>
                  <th>Function</th>
                  <th>What it does</th>
                </tr>
                <tr><td><code>get_url(address)</code></td><td>fetch a web page as text</td></tr>
                <tr><td><code>get_json(address)</code></td><td>fetch JSON as a dictionary/list</td></tr>
                <tr><td><code>download(address, name)</code></td><td>save a file from the web</td></tr>
              </tbody>
            </table>
            <pre>{`make todo get_json("https://jsonplaceholder.typicode.com/todos/1"):
say todo.title:
say todo["completed"]:`}</pre>
          </section>

          <section id="sound">
            <h2>Sound</h2>
            <MachineOnly>
              Sound needs an audio device, so it may stay silent on a shared server or the
              browser playground.
            </MachineOnly>
            <p>Play musical notes, beep at a frequency, or play and stop a sound file.</p>
            <pre>{`say "Playing a little tune...":
play note "C4" for 0.5 seconds:
play note "E4":
play note "G4":

beep at 880 for 1 second:

play "song.wav":
stop sound:`}</pre>
          </section>

          <section id="games">
            <h2>Games &amp; windows</h2>
            <MachineOnly>
              Game windows open a real window with sprites, so they need a screen — run them
              with Kidlang installed on your computer.
            </MachineOnly>
            <p>
              Open a window with <code>make window</code>, paint a{" "}
              <code>background</code>, add a <code>sprite</code> with an image, let it{" "}
              <code>move with arrows</code> or <code>bounce around</code> at a{" "}
              <code>speed</code>, and react <code>when</code> one sprite <code>hits</code>{" "}
              another. A styled <code>say "…" at x y</code> draws a live label (great for a
              score).
            </p>
            <pre>{`make score 0:
make window 800 500 "My first game":
    background "yellow":
    make sprite player "player.png" at 400 300:
        move with arrows:
        speed 5:
    end
    make sprite ball "ball.png" at 100 100:
        bounce around:
        speed 3:
    end
    say "Score: " + score at 20 20 in "white" size 18:
    when player hits ball:
        play note "D4":
        change score to score + 1:
    end
end`}</pre>
          </section>
        </main>
      </div>
    </div>
  );
}
