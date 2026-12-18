/* Typesetting, library filters and experiments.  Self-contained; no network.  Experiments illustrate statements; they do not verify them. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function typeset() {
    var n = 0, bad = 0;
    $$(".tx[data-tex]").forEach(function (el) {
      if (!window.katex) return;
      var orig = el.textContent;
      try { window.katex.render(el.getAttribute("data-tex"), el, { throwOnError: true, displayMode: false, strict: "ignore" }); el.classList.add("tx-done"); el.setAttribute("title", orig); n++; }
      catch (e) { el.textContent = orig; el.classList.add("tx-fallback"); bad++; }
    });
    document.documentElement.setAttribute("data-typeset", n + "/" + (n + bad));
  }
  function library() {
    var q = $("#f-q"); if (!q || !$("#f-sub")) return;
    var cards = $$(".mcard"), secs = $$(".subsec"), cnt = $("#f-count");
    function run() {
      var t = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean), s = $("#f-sub").value, k = $("#f-kind").value, shown = 0;
      cards.forEach(function (c) {
        var ok = t.every(function (w) { return c.getAttribute("data-hay").indexOf(w) >= 0; }) && (!s || c.getAttribute("data-subject") === s) &&
          (!k || (k === "lean" && c.getAttribute("data-lean") === "yes") || (k === "nolean" && c.getAttribute("data-lean") === "no") || (k === "key" && c.getAttribute("data-tier") === "0") || (k === "neg" && c.getAttribute("data-neg") === "yes"));
        c.hidden = !ok; if (ok) shown++;
      });
      secs.forEach(function (s2) { s2.hidden = !$$(".mcard:not([hidden])", s2).length; });
      cnt.textContent = shown + " of " + cards.length + " results";
    }
    ["input", "change"].forEach(function (ev) { q.addEventListener(ev, run); $("#f-sub").addEventListener(ev, run); $("#f-kind").addEventListener(ev, run); });
    var m = /[?&]q=([^&]*)/.exec(location.search); if (m) q.value = decodeURIComponent(m[1]); run();
  }
  // ---- plotting helpers (SVG as strings)
  var W = 460, H = 280, P = { l: 44, r: 14, t: 14, b: 34 };
  function scale(a, b, lo, hi, log) { var f = log ? Math.log : function (x) { return x; }; return function (x) { return lo + (f(x) - f(a)) / (f(b) - f(a)) * (hi - lo); }; }
  function frame(xl, yl, xs, ys, xt, yt) {
    var s = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="plot" preserveAspectRatio="xMidYMid meet"><g class="ax">';
    s += '<line x1="' + P.l + '" y1="' + (H - P.b) + '" x2="' + (W - P.r) + '" y2="' + (H - P.b) + '"/><line x1="' + P.l + '" y1="' + P.t + '" x2="' + P.l + '" y2="' + (H - P.b) + '"/>';
    xt.forEach(function (v) { var x = xs(v.v); s += '<line class="g" x1="' + x + '" y1="' + P.t + '" x2="' + x + '" y2="' + (H - P.b) + '"/><text x="' + x + '" y="' + (H - P.b + 14) + '" text-anchor="middle">' + v.t + "</text>"; });
    yt.forEach(function (v) { var y = ys(v.v); s += '<line class="g" x1="' + P.l + '" y1="' + y + '" x2="' + (W - P.r) + '" y2="' + y + '"/><text x="' + (P.l - 5) + '" y="' + (y + 3) + '" text-anchor="end">' + v.t + "</text>"; });
    s += '<text x="' + (W - P.r) + '" y="' + (H - 4) + '" text-anchor="end" class="lab">' + xl + '</text><text x="' + (P.l + 4) + '" y="' + (P.t + 8) + '" class="lab">' + yl + "</text></g>"; return s;
  }
  function path(pts, xs, ys, cls) { return '<path class="' + cls + '" d="' + pts.map(function (p, i) { return (i ? "L" : "M") + xs(p[0]).toFixed(1) + " " + ys(p[1]).toFixed(1); }).join("") + '"/>'; }
  function ticks(a, b, n) { var o = [], i; for (i = 0; i <= n; i++) { var v = a + (b - a) * i / n; o.push({ v: v, t: (Math.abs(v) < 1e-9 ? 0 : +v.toFixed(2)) }); } return o; }
  function setup(id, fn) {
    var sec = $("#" + id); if (!sec) return; var out = $(".out", sec), plot = $(".plot", sec), ins = $$("input", sec);
    function run() { ins.forEach(function (i) { var o = $("output", i.parentNode); if (o) o.textContent = i.value; }); var r = fn(function (k) { return +$("#" + k).value; }, sec); plot.innerHTML = r.svg; out.innerHTML = r.out; }
    ins.forEach(function (i) { i.addEventListener("input", run); }); run(); return run;
  }
  function f(x, d) { return Number(x).toPrecision(d || 6); }
  function gridExp() {
    setup("e-grid", function (v, sec) {
      var N = v("g-n"), kI = $("#g-k"); kI.max = N; if (+kI.value > N) kI.value = N; var k = +kI.value, h = N + 1, vv = [0], j;
      for (j = 1; j <= N; j++) vv.push(Math.sin(j * k * Math.PI / h)); vv.push(0);
      var mu = 4 * h * h * Math.pow(Math.sin(k * Math.PI / (2 * h)), 2), num = 0, den = 0;
      for (j = 1; j <= N; j++) { var Av = h * h * (2 * vv[j] - vv[j - 1] - vv[j + 1]); num = Math.max(num, Math.abs(Av - mu * vv[j])); den = Math.max(den, Math.abs(mu * vv[j])); }
      var xs = scale(0, h, P.l, W - P.r), ys = scale(-1.1, 1.1, H - P.b, P.t), s = frame("grid index j", "v_k(j)", xs, ys, ticks(0, h, 4), ticks(-1, 1, 2)), cur = [];
      for (j = 0; j <= 200; j++) cur.push([h * j / 200, Math.sin(h * j / 200 * k * Math.PI / h)]);
      s += path(cur, xs, ys, "c2"); for (j = 1; j <= N; j++) s += '<line class="stem" x1="' + xs(j) + '" y1="' + ys(0) + '" x2="' + xs(j) + '" y2="' + ys(vv[j]) + '"/><circle class="pt" cx="' + xs(j) + '" cy="' + ys(vv[j]) + '" r="3"/>';
      return { svg: s + "</svg>", out: "<p>Eigenvalue μ<sub>k</sub> = 4(N+1)² sin²(kπ/(2(N+1))) = <b>" + f(mu, 8) + "</b></p><p>Residual max|Av − μv| / max|μv| = <b>" + (den ? (num / den).toExponential(2) : "0") + "</b> (floating-point rounding only)</p>" };
    });
  }
  function condExp() {
    setup("e-cond", function (v) {
      var N = v("c-n"), h = N + 1, mu = function (k) { return 4 * h * h * Math.pow(Math.sin(k * Math.PI / (2 * h)), 2); }, kap = mu(N) / mu(1), cot = Math.pow(1 / Math.tan(Math.PI / (2 * h)), 2), asy = 4 * h * h / (Math.PI * Math.PI);
      var xs = scale(3, 1023, P.l, W - P.r, true), ys = scale(5, 4.3e5, H - P.b, P.t, true), pts = [], pa = [], n;
      for (n = 3; n <= 1023; n = Math.ceil(n * 1.05)) { var hh = n + 1; pts.push([n, Math.pow(1 / Math.tan(Math.PI / (2 * hh)), 2)]); pa.push([n, 4 * hh * hh / (Math.PI * Math.PI)]); }
      var lg = function (a) { return a.map(function (x) { return { v: x, t: String(x) }; }); };
      var s = frame("N (log)", "κ (log)", xs, ys, lg([3, 7, 63, 255, 1023]), lg([10, 100, 1000, 10000, 100000])) + path(pa, xs, ys, "c3") + path(pts, xs, ys, "c1") + '<circle class="pt big" cx="' + xs(N) + '" cy="' + ys(kap) + '" r="5"/></svg>';
      return { svg: s, out: "<p>κ = μ<sub>N</sub>/μ<sub>1</sub> = <b>" + f(kap, 10) + "</b></p><p>cot²(π/(2(N+1))) = <b>" + f(cot, 10) + "</b></p><p>4(N+1)²/π² = " + f(asy, 8) + " &nbsp; ratio κ / asymptotic = <b>" + f(kap / asy, 8) + "</b> → 1</p>" };
    });
  }
  function deltaExp() {
    setup("e-delta", function (v) {
      var d0 = v("d-d0"), T = 3, xs = scale(0, T, P.l, W - P.r), ys = scale(-3 * T + 0, d0 * 1.05, H - P.b, P.t), a = [], b = [], i;
      ys = scale(-(3 * T - d0) - 0.5, d0 * 1.05, H - P.b, P.t);
      for (i = 0; i <= 120; i++) { var t = T * i / 120; a.push([t, d0 - 3 * t]); b.push([t, d0 * Math.exp(-3 * t)]); }
      var s = frame("t", "δ(t)", xs, ys, ticks(0, T, 3), ticks(Math.ceil(-(3 * T - d0)), Math.floor(d0), 4)) + '<line class="zero" x1="' + P.l + '" y1="' + ys(0) + '" x2="' + (W - P.r) + '" y2="' + ys(0) + '"/>' + path(a, xs, ys, "c1") + path(b, xs, ys, "c3") + "</svg>";
      return { svg: s + '<p class="key"><i class="k1"></i>δ₀ − 3t (proved) <i class="k3"></i>δ₀e<sup>−3t</sup> (claimed)</p>', out: "<p>At t = 0.5: proved δ = <b>" + f(d0 - 1.5, 4) + "</b>, claimed δ = <b>" + f(d0 * Math.exp(-1.5), 4) + "</b>.</p><p>Rate of the proved flow: <b>−3</b> for every δ. The claimed law needs −3δ, which depends on δ.</p>" };
    });
  }
  function lockExp() {
    setup("e-lock", function (v) {
      var k = v("l-k"), th0 = v("l-th") * Math.PI / 180, T = Math.min(8, 6 / k), xs = scale(0, T, P.l, W - P.r), ys = scale(0, Math.PI * 1.02, H - P.b, P.t), pts = [], i;
      for (i = 0; i <= 160; i++) { var t = T * i / 160; pts.push([t, 2 * Math.atan(Math.tan(th0 / 2) * Math.exp(-k * t))]); }
      var s = frame("t", "θ(t)", xs, ys, ticks(0, T, 4), [{ v: 0, t: "0" }, { v: Math.PI / 2, t: "π/2" }, { v: Math.PI, t: "π" }]) + path(pts, xs, ys, "c1") + "</svg>";
      return { svg: s, out: "<p>Illustrative model θ̇ = −k sin θ (Lean’s <i>rhsK</i>). Slope at 0: <b>−" + f(k, 3) + "</b>. Slope at π: <b>+" + f(k, 3) + "</b>.</p><p>θ(" + f(T, 3) + ") = <b>" + f(pts[pts.length - 1][1], 5) + "</b> rad; the phase locks at 0 for every starting phase below π.</p>" };
    });
  }
  function antiExp() {
    setup("e-anti", function (v) {
      var x = [1.5, 1], d = [v("a-dx"), v("a-dy")], nx = Math.hypot(x[0], x[1]), d1 = Math.hypot(d[0] - x[0], d[1] - x[1]), d2 = Math.hypot(d[0] + x[0], d[1] + x[1]), m = Math.max(d1, d2), R = 4.2;
      var xs = scale(-R, R, P.l + 40, W - P.r - 40), ys = scale(-R * 0.6, R * 0.6, H - P.b, P.t), pt = function (p, c, l) { return '<circle class="pt ' + c + '" cx="' + xs(p[0]) + '" cy="' + ys(p[1]) + '" r="5"/><text class="lab" x="' + (xs(p[0]) + 8) + '" y="' + (ys(p[1]) - 6) + '">' + l + "</text>"; };
      var s = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="antipodal points"><g class="ax"><line class="g" x1="' + xs(-R) + '" y1="' + ys(0) + '" x2="' + xs(R) + '" y2="' + ys(0) + '"/></g>' +
        '<line class="c3" x1="' + xs(d[0]) + '" y1="' + ys(d[1]) + '" x2="' + xs(x[0]) + '" y2="' + ys(x[1]) + '"/><line class="c1" x1="' + xs(d[0]) + '" y1="' + ys(d[1]) + '" x2="' + xs(-x[0]) + '" y2="' + ys(-x[1]) + '"/>' + pt(x, "a", "x") + pt([-x[0], -x[1]], "a", "−x") + pt(d, "b", "d") + "</svg>";
      return { svg: s, out: "<p>‖x‖ = <b>" + f(nx, 5) + "</b></p><p>‖d − x‖ = " + f(d1, 5) + " &nbsp; ‖d + x‖ = " + f(d2, 5) + "</p><p>max = <b>" + f(m, 5) + "</b> ≥ ‖x‖ " + (m >= nx - 1e-12 ? "✓" : "✗") + "</p>" };
    });
  }
  function init() { typeset(); library(); gridExp(); condExp(); deltaExp(); lockExp(); antiExp(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  window.addEventListener("load", function () { if (!document.documentElement.getAttribute("data-typeset") && window.katex) typeset(); });
})();
