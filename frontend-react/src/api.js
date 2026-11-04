// Runs Kidlang code entirely in the browser (no backend server needed).
// The real Python interpreter runs inside a Web Worker with Pyodide
// (see public/kidlang-worker.js). If a program runs too long (e.g. an
// infinite loop) the worker is stopped and a fresh one is started.

const RUN_TIMEOUT_MS = 5000;

let worker = null;
let readyPromise = null;
let nextId = 1;
const pending = new Map();

function startWorker() {
  worker = new Worker(`${import.meta.env.BASE_URL}kidlang-worker.js`);
  readyPromise = new Promise((resolve, reject) => {
    worker.onmessage = (event) => {
      const msg = event.data;
      if (msg.type === "ready") resolve();
      else if (msg.type === "loadError") reject(new Error(`Could not start Kidlang: ${msg.error}`));
      else if (msg.type === "result") {
        const job = pending.get(msg.id);
        if (job) {
          pending.delete(msg.id);
          job.resolve(msg);
        }
      }
    };
    worker.onerror = (e) => reject(new Error(`Could not start Kidlang: ${e.message || "worker error"}`));
  });
  // Avoid "unhandled rejection" noise; callers see the error when they run code.
  readyPromise.catch(() => {});
}

function restartWorker() {
  if (worker) worker.terminate();
  for (const job of pending.values()) job.reject(new Error("Kidlang was restarted."));
  pending.clear();
  startWorker();
}

// Start loading Pyodide as soon as the site opens so the first run is quick.
export function preloadKidlang() {
  if (!worker) startWorker();
  return readyPromise;
}

export async function runKidlang(code) {
  if (!worker) startWorker();
  try {
    await readyPromise;
  } catch (err) {
    restartWorker(); // allow a retry on the next click
    throw err;
  }

  const id = nextId++;
  const msg = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      pending.delete(id);
      restartWorker();
      reject(new Error("Oops! Your program took too long. Check for infinite loops."));
    }, RUN_TIMEOUT_MS);
    pending.set(id, {
      resolve: (m) => {
        clearTimeout(timer);
        resolve(m);
      },
      reject: (e) => {
        clearTimeout(timer);
        reject(e);
      },
    });
    worker.postMessage({ id, code });
  });

  if (msg.error) {
    // Show any output printed before the error, then the error itself.
    const before = (msg.output || "").replace(/\n$/, "");
    throw new Error(before ? `${before}\n${msg.error.trim()}` : msg.error.trim());
  }
  return (msg.output || "").replace(/\n$/, "");
}
