// Run every unit page's in-browser checks under node, with fetch mapped to the generated files.
// Usage: node js_check.js <site dir>   (exit 1 if any check fails or cannot run)
const fs = require("fs"), path = require("path");
const PAV = require("./assets/pa-verify.js");
const site = process.argv[2]; let pass = 0, fail = 0, norun = 0, bad = [];
(async () => {
  const dir = path.join(site, "u");
  for (const f of fs.readdirSync(dir).filter(x => x.endsWith(".html")).sort()) {
    const html = fs.readFileSync(path.join(dir, f), "utf8");
    const m = html.match(/<script type="application\/json" id="pa-checks">([\s\S]*?)<\/script>/);
    if (!m) { bad.push(f + ": no checks block"); continue; }
    const checks = JSON.parse(m[1]);
    const get = (url, binary) => { const p = path.join(dir, url); if (!fs.existsSync(p)) return Promise.reject(new Error("HTTP 404 for " + url)); const b = fs.readFileSync(p); return Promise.resolve(binary ? b : b.toString("utf8")); };
    const rs = await PAV.runChecks(checks, get);
    for (const r of rs) { if (r.ok === true) pass++; else if (r.ok === false) { fail++; bad.push(f + ": " + r.label + " :: " + r.detail); } else { norun++; bad.push(f + ": NOT RUN " + r.label + " :: " + r.detail); } }
  }
  console.log(`browser-logic checks: ${pass} passed, ${fail} failed, ${norun} could not run`);
  bad.slice(0, 15).forEach(b => console.log("  " + b));
  process.exit(fail || norun ? 1 : 0);
})();
