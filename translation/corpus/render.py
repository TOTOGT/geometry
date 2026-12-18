"""Static, deterministic renderer.  Two output trees from one corpus: 'public' (public objects only; restricted dependencies are
named only as 'restricted dependency') and 'restricted' (everything, bannered).  Incremental: a page is rewritten only when its
key (own content + direct dependency content + direct dependent ids + template version) changed.  Every tree carries a manifest
of file hashes; verify() recomputes them."""
import html, json, os, shutil, sys
from core import Corpus, GATES, canon, sha

E = html.escape; TEMPLATE = "corpus-render/1"
HERE = os.path.dirname(os.path.abspath(__file__))
def slug(i): return i.replace(":", "/").replace(" ", "_")
def url(i, depth): return "../" * depth + "o/" + slug(i) + ".html"
LAB = {"ok": "ESTABLISHED", "part": "PARTIAL", "miss": "MISSING", "fail": "FAILED"}
TITLE = {"source": "Source", "phat": "PHAT", "slu": "SLU", "lean": "Lean", "review": "Independent review"}

BRAND = None   # optional site config (record_brand, brands, book_label); set by a caller to carry the shared record identity. Off by default.

def _brand_bits(depth):
    if not BRAND: return "", ""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "site")); import present as PR
    top = ""
    if BRAND.get("record_brand"): top = '<div class="record-signature"><span>%s</span>%s</div>' % (E(BRAND.get("book_label", "")), PR.record_brand(BRAND))
    return top, PR.brand_row(BRAND)

def shell(title, body, depth, tree, extra=""):
    r = "../" * depth; btop, brow = _brand_bits(depth); ban = '<div class="note red" style="margin:0"><b>RESTRICTED. Not for publication.</b></div>' if tree == "restricted" else ""
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>%s<link rel="stylesheet" href="%sassets/pa-verify.css"></head><body>'
            '<nav class="pa"><a class="brand" href="%sindex.html">Corpus hub (%s)</a></nav>%s%s<footer class="pa">Generated deterministically by corpus/render.py. Gates are kept separate; a stored receipt is not a live run.%s</footer>%s</body></html>\n') % (
        E(title), '<meta name="robots" content="noindex,nofollow">' if tree == "restricted" else "", r, r, tree, btop + ban, body, brow, extra)

def public_view(C, o, vis, tree):
    """The record as published in this tree.  In the public tree restricted dependency ids are replaced by a count, and the content hash
    is recomputed over the redacted record so that verification still works without revealing anything."""
    if tree == "restricted": return o
    v = {k: x for k, x in o.items() if k != "content_sha256"}; hid = [d for d in o["depends"] if d not in vis]
    v["depends"] = [d for d in o["depends"] if d in vis]
    if hid: v["restricted_dependencies"] = len(hid)
    v["content_sha256"] = sha(canon({k: x for k, x in v.items() if k != "content_sha256"})); return v

def chips(o): return "".join('<span class="chip s-%s" title="%s">%s: %s</span> ' % (o["gates"][g], g, TITLE[g], LAB[o["gates"][g]]) for g in GATES)

def view_ids(C, tree): return sorted(i for i, o in C.objs.items() if tree == "restricted" or o["cls"] == "public")

def page_key(C, i, rev, tree, vis):
    o = C.objs[i]; deps = [(d, C.objs[d]["content_sha256"] if (tree == "restricted" or C.objs[d]["cls"] == "public") else "hidden") for d in o["depends"]]
    return sha(canon([TEMPLATE, tree, o["content_sha256"], deps, [d for d in rev[i] if d in vis]]))

def render_object(C, i, rev, tree, vis, order_ix):
    o = C.objs[i]; depth = 2 + slug(i).count("/") - 0; depth = slug(i).count("/") + 1
    def link(d):
        if d in vis: return '<a href="%s">%s</a>' % (url(d, depth) if False else "../" * (depth - 1) + slug(d) + ".html", E(C.objs[d]["title"]))
        return "<i>restricted dependency (not shown)</i>"
    b = ['<div class="hero"><span class="tag">%s</span><h1>%s</h1><div class="idline">%s</div></div><main id="main">' % (E(o["program"] + (" · SYNTHETIC" if o["synthetic"] else "")), E(o["title"]), E(o["id"]))]
    if o["synthetic"]: b.append('<div class="note red"><b>Synthetic object.</b> Generated for benchmarking. It states no mathematics.</div>')
    if o["negative"]: b.append('<div class="note red">Negative result: this object proves a negation. Kept visible.</div>')
    b.append("<p>%s</p>" % chips(o))
    b.append('<div class="card"><span class="label">Statement</span><pre>%s</pre></div>' % E(o["statement"]))
    if o.get("slu"): b.append('<div class="card"><span class="label">SLU (%s)</span><p>%s</p></div>' % (E(o.get("correspondence", "")), E(o["slu"])))
    if o.get("correspondence") == "candidate": b.append('<div class="note">Correspondence is a candidate, not verified equivalence.</div>')
    deps = [d for d in o["depends"]]; b.append("<h2 class=sec>Depends on (%d)</h2><ul>%s</ul>" % (len(deps), "".join("<li>%s</li>" % link(d) for d in deps) or "<li>none</li>"))
    rd = [d for d in rev[i] if d in vis]; hid = len(rev[i]) - len(rd)
    b.append("<h2 class=sec>Used by (%d%s)</h2><ul>%s</ul>" % (len(rd), (", plus %d restricted not shown" % hid) if hid and tree == "public" else "", "".join("<li>%s</li>" % link(d) for d in rd) or "<li>none</li>"))
    if o["payload_refs"]: b.append("<h2 class=sec>Payloads</h2><p class=mono>%s</p>" % E(", ".join(h[:16] for h in o["payload_refs"])))
    b.append('<p class="mono">content sha256 %s</p></main>' % o["content_sha256"])
    return shell(o["title"], "".join(b), depth, tree)

def hub(C, tree, vis):
    rows = "".join('<tr data-id="%s"><td data-h="Object"><a href="o/%s.html">%s</a></td><td data-h="Programme">%s</td><td data-h="Kind">%s</td><td data-h="Gates">%s</td></tr>' % (E(i), E(slug(i)), E(C.objs[i]["title"]), E(C.objs[i]["program"]), C.objs[i]["kind"], "".join('<i class="%s"></i>' % C.objs[i]["gates"][g] for g in GATES)) for i in vis[:200])
    body = ('<div class="hero"><h1>Corpus hub</h1><p class="sub">%d objects, %d programmes. Search matches id, title, statement.</p></div><main id="main"><div class="filters"><input id="q" type="search" placeholder="search" aria-label="search">'
            '<select id="fp"><option value="">all programmes</option></select><select id="fk"><option value="">all kinds</option></select><select id="fg"><option value="">any gate state</option><option value="lean:ok">Lean ok</option><option value="lean:miss">Lean missing</option><option value="review:miss">review missing</option><option value="any:fail">any failed</option></select><span id="count"></span></div>'
            '<table class="t resp"><thead><tr><th>Object</th><th>Programme</th><th>Kind</th><th>Gates (source, PHAT, SLU, Lean, review)</th></tr></thead><tbody id="rows">%s</tbody></table>'
            '<noscript>Showing the first 200 objects. Enable JavaScript to search all.</noscript></main><script src="hub.js"></script>') % (len(vis), len({C.objs[i]["program"] for i in vis}), rows)
    return shell("Corpus hub", body, 0, tree)

HUB_JS = r"""(function(){var R=document.getElementById('rows'),Q=document.getElementById('q'),P=document.getElementById('fp'),K=document.getElementById('fk'),G=document.getElementById('fg'),N=document.getElementById('count'),X=[];
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function draw(){var q=Q.value.toLowerCase(),g=G.value.split(':'),out=[];for(var i=0;i<X.length&&out.length<300;i++){var x=X[i];if(P.value&&x.p!==P.value)continue;if(K.value&&x.k!==K.value)continue;
if(g[0]==='any'&&g[1]==='fail'&&x.g.indexOf('fail')<0)continue;if(g[0]&&g[0]!=='any'&&x.gs[g[0]]!==g[1])continue;if(q&&x.s.indexOf(q)<0)continue;out.push(x)}
R.innerHTML=out.map(function(x){return '<tr><td><a href="o/'+x.u+'.html">'+esc(x.t)+'</a></td><td>'+esc(x.p)+'</td><td>'+x.k+'</td><td>'+x.g.map(function(s){return '<i class="'+s+'"></i>'}).join('')+'</td></tr>'}).join('');N.textContent=out.length+(out.length>=300?'+':'')+' shown'}
function fill(sel,vals){Object.keys(vals).sort().forEach(function(v){var o=document.createElement('option');o.value=v;o.textContent=v;sel.appendChild(o)})}
fetch('search-index.json').then(function(r){return r.json()}).then(function(j){X=j;var p={},k={};X.forEach(function(x){p[x.p]=1;k[x.k]=1});fill(P,p);fill(K,k);draw();[Q,P,K,G].forEach(function(e){e.addEventListener('input',draw)})})})();
"""

def build(C, out, trees=("public", "restricted"), cache=None):
    """Write the trees under out/<tree>.  Returns stats; 'cache' (dict tree -> {id: key}) enables incremental rewrite."""
    stats = {}; probs = C.problems()
    if probs: raise SystemExit("corpus has problems: %r" % (probs[:3],))
    rev = C.reverse(); order = C.order(); ix = {n: k for k, n in enumerate(order)}
    for tree in trees:
        vis_l = view_ids(C, tree); vis = set(vis_l); root = os.path.join(out, tree); os.makedirs(os.path.join(root, "o"), exist_ok=True)
        old = (cache or {}).get(tree, {}); new = {}; rendered = skipped = 0; files = {}
        for i in vis_l:
            key = page_key(C, i, rev, tree, vis); rel = "o/" + slug(i) + ".html"; p = os.path.join(root, rel); new[i] = key
            if old.get(i) == key and os.path.exists(p): skipped += 1; files[rel] = None; continue
            h = render_object(C, i, rev, tree, vis, ix); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(h); rendered += 1
        for i in set(old) - set(new):
            p = os.path.join(root, "o", slug(i) + ".html")
            if os.path.exists(p): os.remove(p)
        si = [{"u": slug(i), "t": C.objs[i]["title"], "p": C.objs[i]["program"], "k": C.objs[i]["kind"], "g": [C.objs[i]["gates"][g] for g in GATES], "gs": C.objs[i]["gates"],
               "s": (i + " " + C.objs[i]["title"] + " " + C.objs[i]["statement"]).lower()} for i in vis_l]
        data = {"search-index.json": json.dumps(si, separators=(",", ":"), ensure_ascii=False).encode(), "hub.js": HUB_JS.encode(), "index.html": hub(C, tree, vis_l).encode(),
                "objects.json": json.dumps([public_view(C, C.objs[i], vis, tree) for i in vis_l], separators=(",", ":"), ensure_ascii=False).encode(),
                "payloads.json": json.dumps({h: C.blobs[h].decode("utf-8", "replace") for h in sorted({h for i in vis_l for h in C.objs[i]["payload_refs"]})}, separators=(",", ":"), ensure_ascii=False).encode()}
        for rel, b in data.items(): open(os.path.join(root, rel), "wb").write(b)
        a = os.path.join(root, "assets")
        if not os.path.isdir(a): shutil.copytree(os.path.join(os.path.dirname(HERE), "site", "assets"), a)
        man = {}
        for d, _, fs in os.walk(root):
            for f in sorted(fs):
                if f in ("manifest.json", ".cache.json"): continue
                p = os.path.join(d, f); man[os.path.relpath(p, root).replace(os.sep, "/")] = sha(open(p, "rb").read())
        mj = json.dumps({"schema": "corpus-manifest/1", "tree": tree, "objects": len(vis_l), "files": dict(sorted(man.items()))}, sort_keys=True, separators=(",", ":")).encode()
        open(os.path.join(root, "manifest.json"), "wb").write(mj)
        stats[tree] = {"objects": len(vis_l), "rendered": rendered, "skipped": skipped, "root_sha256": sha(mj), "files": len(man) + 1}
        if cache is not None: cache[tree] = new
    return stats

def verify(root, expect_root=None):
    """Recompute every file hash against the manifest; with expect_root also pin the manifest itself.  Returns a list of problems."""
    P = []; mp = os.path.join(root, "manifest.json")
    if not os.path.exists(mp): return ["manifest missing"]
    mb = open(mp, "rb").read()
    if expect_root and sha(mb) != expect_root: P.append("manifest hash differs from the pinned root")
    try: man = json.loads(mb)
    except Exception: return P + ["manifest unreadable"]
    for rel, h in man["files"].items():
        p = os.path.join(root, rel)
        if not os.path.exists(p): P.append("missing " + rel)
        elif sha(open(p, "rb").read()) != h: P.append("hash mismatch " + rel)
    on_disk = set()
    for d, _, fs in os.walk(root):
        for f in fs:
            if f != "manifest.json": on_disk.add(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    P += ["unlisted file " + x for x in sorted(on_disk - set(man["files"]))]
    try:
        for o in json.load(open(os.path.join(root, "objects.json"), encoding="utf-8")):
            if sha(canon({k: v for k, v in o.items() if k != "content_sha256"})) != o["content_sha256"]: P.append("object content hash " + o["id"])
        for h, t in json.load(open(os.path.join(root, "payloads.json"), encoding="utf-8")).items():
            if sha(t.encode()) != h: P.append("payload hash " + h[:12])
    except Exception as e: P.append("data unreadable: %s" % e)
    return P
