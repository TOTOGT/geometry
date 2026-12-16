/* Principia Orthogona verification components (no dependencies).
   Browser-side checks recompute hashes of the evidence files published beside the page.
   They do not run Lean and they do not establish mathematical equivalence. */
(function (root) {
  "use strict";
  var enc = new TextEncoder();
  function hex(buf) { return Array.prototype.map.call(new Uint8Array(buf), function (b) { return ("0" + b.toString(16)).slice(-2); }).join(""); }
  function sha256(data) {
    var subtle = (root.crypto && root.crypto.subtle) || null;
    if (!subtle) return Promise.reject(new Error("WebCrypto unavailable (needs https or localhost)"));
    return subtle.digest("SHA-256", typeof data === "string" ? enc.encode(data) : data).then(hex);
  }
  /* Python json.dumps(obj, sort_keys=True, ...) reproduced exactly for the types the records use. */
  function pyStr(s, ascii) {
    var o = JSON.stringify(s);
    return ascii ? o.replace(/[\u0080-￿]/g, function (c) { return "\\u" + ("0000" + c.charCodeAt(0).toString(16)).slice(-4); }) : o;
  }
  function pyDumps(v, o) {
    o = o || {};
    var isep = o.compact ? "," : ", ", ksep = o.compact ? ":" : ": ", asc = o.ensureAscii !== false;
    (function rec(x) {
      if (typeof x === "number" && !Number.isInteger(x)) throw new Error("non-integer number in record: canonical form not reproducible in JS");
      if (x && typeof x === "object") Object.keys(x).forEach(function (k) { rec(x[k]); });
    })(v);
    function go(x) {
      if (x === null) return "null";
      if (x === true) return "true";
      if (x === false) return "false";
      if (typeof x === "number") return String(x);
      if (typeof x === "string") return pyStr(x, asc);
      if (Array.isArray(x)) return "[" + x.map(go).join(isep) + "]";
      return "{" + Object.keys(x).sort().map(function (k) { return pyStr(k, asc) + ksep + go(x[k]); }).join(isep) + "}";
    }
    return go(v);
  }
  function fetcher(base) {
    return function (url, binary) {
      var u = base ? base(url) : url;
      return fetch(u).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status + " for " + url); return binary ? r.arrayBuffer() : r.text(); });
    };
  }
  function findRecord(doc, loc) {
    var list = doc[loc.list];
    for (var i = 0; i < list.length; i++) if (list[i][loc.key] === loc.value) return list[i];
    throw new Error("record " + loc.value + " not found in " + loc.list);
  }
  var STD = ["propext", "Classical.choice", "Quot.sound"];
  var KINDS = {
    "phat-record": function (c, get) {
      return get(c.url).then(function (t) {
        var r = findRecord(JSON.parse(t), c.locate), body = {}, own = r.sha256;
        Object.keys(r).forEach(function (k) { if (k !== "sha256" || c.mode === "py-default") body[k] = r[k]; });
        var s = c.mode === "py-default" ? pyDumps(body) : pyDumps(body, { compact: true, ensureAscii: false });
        return sha256(s).then(function (h) {
          var ok = h === c.expect && (c.mode === "py-default" || own === h);
          return { ok: ok, detail: "recomputed " + h + (ok ? " = ledger record_sha256" : " but ledger says " + c.expect + (own ? "; record's own sha256 " + own : "")) };
        });
      });
    },
    "file-sha": function (c, get) {
      return get(c.url, true).then(sha256).then(function (h) { return { ok: h === c.expect, detail: h + (h === c.expect ? " = expected" : " but expected " + c.expect) }; });
    },
    "excerpt-sha": function (c, get) {
      return get(c.url).then(function (t) {
        var L = t.split("\n"), parts = [];
        c.lines.forEach(function (n) { if (n > L.length) throw new Error("line " + n + " beyond end of file"); parts.push(L[n - 1]); });
        return sha256(parts.join("\n")).then(function (h) { return { ok: h === c.expect, detail: h + (h === c.expect ? " = ledger excerpt hash" : " but ledger says " + c.expect) }; });
      });
    },
    "receipt": function (c, get) {
      return get(c.url).then(function (t) {
        var r = JSON.parse(t), probs = [];
        if (r.schema !== "lean-receipt/2") probs.push("schema " + r.schema);
        if (r.status !== "OK") probs.push("status " + r.status);
        if (r.exit_status !== 0) probs.push("exit " + r.exit_status);
        if (r.file_sha256 !== c.expect_file_sha) probs.push("receipt source hash differs from the Lean file shown here");
        var ax = r.axioms && r.axioms[c.qualified];
        if (!ax) probs.push("no axiom report for " + c.qualified);
        else ax.forEach(function (a) { if (STD.indexOf(a) < 0) probs.push("non-standard axiom " + a); });
        return { ok: probs.length === 0, detail: probs.length ? probs.join("; ") : c.qualified + " depends on [" + ax.join(", ") + "] per the stored receipt; receipt bound to the Lean file hash above. Stored result, not a live Lean run." };
      });
    }
  };
  function runChecks(checks, get) {
    return checks.reduce(function (p, c) {
      return p.then(function (acc) {
        return KINDS[c.kind](c, get).catch(function (e) { return { ok: null, detail: "could not run: " + e.message }; })
          .then(function (r) { acc.push({ label: c.label, ok: r.ok, detail: r.detail }); return acc; });
      });
    }, Promise.resolve([]));
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function initChecks(doc) {
    var data = doc.getElementById("pa-checks"), btn = doc.getElementById("pa-run"), out = doc.getElementById("pa-results");
    if (!data || !btn) return;
    var checks = JSON.parse(data.textContent);
    btn.addEventListener("click", function () {
      out.innerHTML = "<p class='mono'>running...</p>"; btn.disabled = true;
      runChecks(checks, fetcher()).then(function (rs) {
        var pass = rs.filter(function (r) { return r.ok === true; }).length, fail = rs.filter(function (r) { return r.ok === false; }).length;
        out.innerHTML = "<p class='mono'>" + pass + " passed, " + fail + " failed, " + (rs.length - pass - fail) + " could not run</p><table class='t'><tbody>" + rs.map(function (r) {
          return "<tr><td><span class='chip " + (r.ok === true ? "s-ok'>PASS" : r.ok === false ? "s-fail'>FAIL" : "s-miss'>NOT RUN") + "</span></td><td>" + esc(r.label) + "<div class='mono'>" + esc(r.detail) + "</div></td></tr>";
        }).join("") + "</tbody></table>";
        btn.disabled = false;
      });
    });
  }
  function initFilters(doc) {
    var q = doc.getElementById("f-q"); if (!q) return;
    var sel = {}; ["f-group", "f-role", "f-lean", "f-gate"].forEach(function (id) { sel[id] = doc.getElementById(id); });
    var rows = [].slice.call(doc.querySelectorAll("tr[data-id]")), cnt = doc.getElementById("f-count");
    function apply() {
      var t = q.value.toLowerCase(), n = 0;
      rows.forEach(function (r) {
        var ok = (!t || r.getAttribute("data-hay").indexOf(t) >= 0) &&
          (!sel["f-group"].value || r.getAttribute("data-group") === sel["f-group"].value) &&
          (!sel["f-role"].value || r.getAttribute("data-role") === sel["f-role"].value) &&
          (!sel["f-lean"].value || r.getAttribute("data-lean") === sel["f-lean"].value) &&
          (!sel["f-gate"].value || r.getAttribute("data-gates").indexOf(sel["f-gate"].value) >= 0);
        r.style.display = ok ? "" : "none"; if (ok) n++;
      });
      if (cnt) cnt.textContent = n + " of " + rows.length + " units";
    }
    q.addEventListener("input", apply); Object.keys(sel).forEach(function (k) { sel[k].addEventListener("change", apply); }); apply();
  }
  function initReview(doc) {
    var f = doc.getElementById("rv-form"); if (!f) return;
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var g = function (n) { return f.elements[n].value.trim(); };
      if (!g("reviewer") || !g("evidence")) { doc.getElementById("rv-out").textContent = "reviewer and evidence are required"; return; }
      doc.getElementById("rv-out").textContent = JSON.stringify({ unit: f.getAttribute("data-unit"), gate: g("gate"), reviewer: g("reviewer"), verdict: g("verdict"), evidence: g("evidence"), digest: f.getAttribute("data-digest") }, null, 1);
    });
  }
  function initMisc(doc) {
    var all = doc.getElementById("pa-toggle");
    if (all) all.addEventListener("click", function () {
      var ds = [].slice.call(doc.querySelectorAll("details.blk")), open = ds.some(function (d) { return !d.open; });
      ds.forEach(function (d) { d.open = open; }); all.textContent = open ? "Collapse all" : "Expand all";
    });
    [].slice.call(doc.querySelectorAll("[data-copy]")).forEach(function (b) {
      b.addEventListener("click", function () { var t = doc.getElementById(b.getAttribute("data-copy")).textContent; if (navigator.clipboard) navigator.clipboard.writeText(t); b.textContent = "Copied"; });
    });
    if (location.hash) { var t = doc.getElementById(location.hash.slice(1)); if (t && t.tagName === "DETAILS") t.open = true; }
    var ren = root.renderMathInElement;
    if (ren) [].slice.call(doc.querySelectorAll(".tex")).forEach(function (el) { try { ren(el, { delimiters: [{ left: "$$", right: "$$", display: true }, { left: "$", right: "$", display: false }, { left: "\\[", right: "\\]", display: true }, { left: "\\(", right: "\\)", display: false }], throwOnError: false }); } catch (e) { } });
  }
  var api = { sha256: sha256, pyDumps: pyDumps, runChecks: runChecks, KINDS: KINDS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else if (root.document) {
    root.PAV = api;
    root.document.addEventListener("DOMContentLoaded", function () { var d = root.document; initChecks(d); initFilters(d); initReview(d); initMisc(d); });
  }
})(typeof window !== "undefined" ? window : globalThis);
