// Presentation checks under jsdom: typesetting of every statement, library filters, experiments compute and plot, no external resources.
// Usage: NODE_PATH=<dir with jsdom> node ui_check.js <site dir>
const fs = require("fs"), path = require("path"), { JSDOM } = require("jsdom");
const site = process.argv[2]; let failures = 0; const ok = (c, m) => { console.log((c ? "ok   " : "FAIL ") + m); if (!c) failures++; };
const katex = fs.readFileSync(path.join(site, "assets/vendor/katex/katex.min.js"), "utf8"), js = fs.readFileSync(path.join(__dirname, "assets/pa-explore.js"), "utf8");
function open(rel) {
  const html = fs.readFileSync(path.join(site, rel), "utf8").replace(/<script[^>]*src=[^>]*><\/script>/g, "");
  const dom = new JSDOM(html, { runScripts: "outside-only", url: "http://localhost/" + rel }); const w = dom.window; w.eval(katex); w.eval(js); return dom;
}
const ev = (w, el, t) => el.dispatchEvent(new w.Event(t, { bubbles: true }));
(async () => {
  let d = open("library.html"), w = d.window, doc = w.document;
  const cards = [...doc.querySelectorAll(".mcard")]; ok(cards.length === 114, "library lists 114 results");
  const tx = [...doc.querySelectorAll(".tx")], done = tx.filter(e => e.classList.contains("tx-done")).length, fb = tx.filter(e => e.classList.contains("tx-fallback"));
  ok(done + fb.length === tx.length && done >= tx.length * 0.9, "statements typeset by KaTeX: " + done + "/" + tx.length + " (fallback to plain text: " + fb.length + ")");
  fb.slice(0, 12).forEach(e => console.log("     fallback:", e.getAttribute("data-tex").slice(0, 100)));
  const vis = () => cards.filter(c => !c.hidden).length, set = (id, v, t) => { const e = doc.getElementById(id); e.value = v; ev(w, e, t || "change"); };
  set("f-sub", "pd"); ok(vis() === 32, "subject pd -> 32"); set("f-sub", ""); set("f-kind", "nolean"); ok(vis() === 49, "not formalized -> 49"); set("f-kind", "lean"); ok(vis() === 65, "formalized -> 65");
  set("f-kind", "neg"); ok(vis() >= 1, "negative results filter (" + vis() + ")"); set("f-kind", ""); set("f-q", "antipodal", "input"); ok(vis() >= 1 && vis() <= 4, "search antipodal (" + vis() + ")"); set("f-q", "zzzzqq", "input"); ok(vis() === 0, "no-match search shows none");
  ok(!/Users\//.test(doc.documentElement.outerHTML), "no personal path");
  d = open("experiments.html"); w = d.window; doc = w.document;
  const plots = [...doc.querySelectorAll(".plot")]; ok(plots.length === 5 && plots.every(p => p.querySelector("svg path,svg circle,svg line")), "five experiments each draw a plot");
  const out = id => doc.querySelector("#" + id + " .out").textContent;
  ok(/Residual[^\d]*[\d.]+e-1[0-9]/.test(out("e-grid")) || /Residual[^\d]*0/.test(out("e-grid")), "grid residual is rounding-level: " + out("e-grid").match(/Residual[^(]*/)[0].slice(0, 60));
  const k7 = out("e-cond"); const kappa = parseFloat(k7.match(/= ([\d.]+)/)[1]); doc.getElementById("c-n").value = 7; ev(w, doc.getElementById("c-n"), "input"); const k8 = parseFloat(doc.querySelector("#e-cond .out").textContent.match(/= ([\d.]+)/)[1]);
  ok(Math.abs(k8 - 25.274142369) < 1e-6, "condition number at N=7 is 25.274142369 (got " + k8 + ")");
  ok(/[-−]3/.test(out("e-delta")), "delta experiment states rate -3");
  doc.getElementById("l-k").value = 2; ev(w, doc.getElementById("l-k"), "input"); ok(/[-−]2/.test(out("e-lock")), "lock slope tracks the gain");
  ok(/✓/.test(out("e-anti")), "antipodal bound holds at the default point"); let bad = 0;
  for (let a = -3; a <= 3; a += 0.5) for (let b = -3; b <= 3; b += 0.5) { doc.getElementById("a-dx").value = a; doc.getElementById("a-dy").value = b; ev(w, doc.getElementById("a-dx"), "input"); if (!/✓/.test(out("e-anti"))) bad++; }
  ok(bad === 0, "antipodal bound holds over a 13x13 sweep of d");
  for (const p of ["index.html", "formal.html", "phat.html", "s/il.html", "u/b6.pd.delta_rate.html", "evidence.html"]) { const h = fs.readFileSync(path.join(site, p), "utf8"); ok(!/(href|src)="https?:\/\/(?!totogt)/.test(h), "no external resources in " + p); }
  process.exit(failures ? 1 : 0);
})();
