// DOM-level test of the interactive components under jsdom (behaviour, not visual layout).
// Usage: NODE_PATH=<dir with jsdom> node dom_check.js <site dir> [tamper]
const fs = require("fs"), path = require("path"), { JSDOM } = require("jsdom"), { webcrypto } = require("crypto");
const site = process.argv[2], tamper = process.argv[3] === "tamper";
const js = fs.readFileSync(path.join(__dirname, "assets", "pa-verify.js"), "utf8");
let failures = 0; const ok = (c, m) => { console.log((c ? "ok   " : "FAIL ") + m); if (!c) failures++; };
function open(rel) {
  const file = path.join(site, rel), html = fs.readFileSync(file, "utf8").replace(/<script[^>]*src=[^>]*><\/script>/g, "");
  const dom = new JSDOM(html, { runScripts: "outside-only", url: "http://localhost/" + rel });
  const w = dom.window; Object.defineProperty(w, "crypto", { value: webcrypto });
  w.TextEncoder = TextEncoder;
  w.fetch = async (u) => { const p = path.resolve(path.dirname(file), u); if (!fs.existsSync(p)) return { ok: false, status: 404 }; const b = fs.readFileSync(p); return { ok: true, status: 200, text: async () => b.toString("utf8"), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; };
  w.eval(js); return dom;
}
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  let d = open("evidence.html"), doc = d.window.document; await sleep(50);
  const vis = () => [...doc.querySelectorAll("tr[data-id]")].filter(r => r.style.display !== "none").length;
  ok(vis() === 114, "index lists all 114 units");
  const set = (id, v, ev) => { const e = doc.getElementById(id); e.value = v; e.dispatchEvent(new d.window.Event(ev || "change")); };
  set("f-group", "pd"); ok(vis() === 32, "group filter pd -> 32");
  set("f-group", ""); set("f-q", "decay_ode", "input"); ok(vis() >= 1 && vis() <= 3, "search 'decay_ode' narrows (" + vis() + ")");
  set("f-q", "", "input"); set("f-lean", "no"); ok(vis() === 49, "no-Lean filter -> 49");
  set("f-lean", ""); set("f-gate", "FAIL"); ok(vis() === 0, "FAIL filter -> 0 (no failed gates)");
  ok(/114 units|0 of 114/.test(doc.getElementById("f-count").textContent), "count label updates");
  d.window.close();
  d = open("u/b6.pd.delta_rate.html"); doc = d.window.document; await sleep(50);
  doc.getElementById("pa-run").click(); await sleep(500);
  const res = doc.getElementById("pa-results").textContent;
  if (tamper) ok(/failed/.test(res) && !/0 failed/.test(res), "tampered evidence is reported FAIL: " + res.slice(0, 60));
  else ok(/\d+ passed, 0 failed, 0 could not run/.test(res), "in-browser checks all pass: " + res.slice(0, 50));
  doc.getElementById("pa-toggle").click(); ok([...doc.querySelectorAll("details.blk")].every(x => x.open), "expand all opens every block");
  const f = doc.getElementById("rv-form"); f.elements.reviewer.value = "GPT"; f.elements.evidence.value = "checked l.437";
  f.dispatchEvent(new d.window.Event("submit", { cancelable: true }));
  const out = JSON.parse(doc.getElementById("rv-out").textContent);
  ok(out.unit === "b6.pd.delta_rate" && out.digest.length === 16 && out.gate === "G1", "review entry carries unit and content digest");
  try {  // math rendering: KaTeX 0.16.11 auto-render over the source passage
    const katex = require("katex"), auto = require("katex/contrib/auto-render");
    d.window.katex = katex; global.document = d.window.document; global.Node = d.window.Node; global.window = d.window;
    const el = doc.querySelector("details .tex"); auto(el, { delimiters: [{ left: "$$", right: "$$", display: true }, { left: "$", right: "$", display: false }], throwOnError: false });
    ok(el.querySelectorAll(".katex").length >= 5 && el.querySelectorAll(".katex-error").length === 0, "KaTeX renders the source passage (" + el.querySelectorAll(".katex").length + " formulas, 0 errors)");
  } catch (e) { console.log("skip KaTeX render test: " + e.message); }
  d.window.close(); console.log(failures ? failures + " failures" : "dom checks passed"); process.exit(failures ? 1 : 0);
})();
