#!/usr/bin/env python3
"""Regenerate scale-data.csv, scale-data.json, PHAT-scale-performance.png and .svg.

Reads only the pinned copies in ./source/ (byte-identical to
phat/scale-100m/results/*.json and REPORT.md at commit 9d7ae37 of branch
phat-scale-100m, TOTOGT/geometry PR #14). Nothing is typed in by hand except
the three Lean-side storage figures, which are read from REPORT.md section 5
by a regular expression and checked against it.

Usage:  python3 make_scale_chart.py [--check]
        --check  regenerates the data and fails if the committed CSV differs.
Needs matplotlib for the figure; the data step uses the standard library only.
No interpolation: a value that was not recorded is left empty and marked.
"""
import csv, json, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source")
PINNED = "9d7ae37"
THRESHOLD = 3.0


def J(name):
    with open(os.path.join(SRC, name + ".json")) as f:
        return json.load(f)


def cold_medians(name):
    """Per closure-size bin: median cold ms recomputed from targets, cross-checked with the stored summary."""
    d = J(name)
    out = []
    for b in d["bins"]:
        cold = [t["cold_closure_ms"] for t in b["targets"]]
        sizes = [t["closure_size"] for t in b["targets"]]
        med = statistics.median(cold)
        stored = next(s for s in d["summary"] if s["target_size"] == b["target_size"])
        assert abs(med - stored["cold_ms_median"]) < 1.1e-3, (name, b["target_size"])  # stored value is rounded to 3 decimals
        ok = all(t["set_equals_oracle"] and t["reconstruct_byte_identical"] for t in b["targets"])
        out.append(dict(bin=b["target_size"], n=len(cold), closure=statistics.median(sizes), cold_ms=stored["cold_ms_median"],
                        warm_ms=stored["warm_ms_median"], ok=ok))
    return d, out


def lean_side_from_report():
    txt = open(os.path.join(SRC, "REPORT.md")).read()
    m = re.search(r"Lean-side shards ([\d,]+) bytes plus index ([\d,]+) bytes", txt)
    shards, index = (int(x.replace(",", "")) for x in m.groups())
    p = re.search(r"PHAT store ([\d,]+) bytes", txt)
    return shards, index, int(p.group(1).replace(",", ""))


def build_data():
    rows = []  # long format: section, series, scale_objects, metric, value, unit, status, source, note

    def add(section, series, n, metric, value, unit, status, source, note=""):
        rows.append(dict(section=section, series=series, objects=n, metric=metric,
                         value="" if value is None else value, unit=unit, status=status, source=source, note=note))

    runs = [
        ("new10 S1 1M", "s1-closure-new10", 1_000_000, "measured; single run"),
        ("new10 S2 10M", "s2-closure-new10", 10_000_000, "measured; single run"),
        ("new10 S3 100M run 1 (contended, with Lean-side bench running)", "s3-closure-new10", 100_000_000,
         "measured; contended"),
        ("new10 S3 100M run 2 (clean rerun, PHAT side only)", "s3-closure-new10-clean", 100_000_000,
         "measured; quiet machine, PHAT side only"),
        ("reuse S2 10M", "s2-closure-reuse", 10_000_000, "measured; single run"),
        ("reuse S3 100M", "s3-closure-reuse", 100_000_000, "measured; ran before the reuse verification finished"),
    ]
    med = {}
    for series, f, n, status in runs:
        _, m = cold_medians(f)
        med[series] = m
        for r in m:
            add("cold_closure", series, n, "cold median latency, closure bin %d" % r["bin"], round(r["cold_ms"], 3),
                "ms", status, f + ".json", "median closure size %g objects; %d targets; set equals oracle and byte-identical: %s" % (r["closure"], r["n"], r["ok"]))
            add("cold_closure", series, n, "warm median latency, closure bin %d" % r["bin"], r["warm_ms"], "ms", status, f + ".json")
    base = {r["bin"]: r["cold_ms"] for r in med["new10 S1 1M"]}
    for series in ("new10 S2 10M", "new10 S3 100M run 1 (contended, with Lean-side bench running)",
                   "new10 S3 100M run 2 (clean rerun, PHAT side only)"):
        for r in med[series]:
            ratio = r["cold_ms"] / base[r["bin"]]
            n = 10_000_000 if "S2" in series else 100_000_000
            add("cold_ratio", series, n, "cold latency ratio to the 1M run, closure bin %d" % r["bin"], round(ratio, 2), "x",
                "derived: pass" if ratio <= THRESHOLD else "derived: FAIL (above 3x)", "ratio of two measured medians",
                "preregistered threshold 3x (a criterion, not a measurement)")
    # reuse has no 1M baseline in the series: ratio not computed
    add("cold_ratio", "reuse S2 10M and S3 100M", None, "cold latency ratio to the 1M run", None, "x", "not computed",
        "no 1M reuse closure run exists in the series", "criterion not evaluated for reuse")

    # storage and builds
    shards, index, phat_report = lean_side_from_report()
    for f, wl, n in (("s2-build-new10", "new10", 10_000_000), ("s2-build-reuse", "reuse", 10_000_000),
                     ("s3-build-new10", "new10", 100_000_000), ("s3-build-reuse", "reuse", 100_000_000)):
        b = J(f)[0]
        assert b["status"] == "ok" and b["n"] == n
        add("storage", wl + " PHAT store", n, "disk used", b["disk_used_bytes"], "bytes", "measured", f + ".json",
            "objects, edges and indexes (partition databases)")
        add("storage", wl + " PHAT store", n, "bytes per object", round(b["disk_used_bytes"] / n, 1), "bytes", "derived", f + ".json")
    s3n = J("s3-build-new10")[0]["disk_used_bytes"]
    assert s3n == phat_report
    add("storage", "new10 Lean-side shards", 100_000_000, "disk used", shards, "bytes", "measured (du, recorded in REPORT.md)", "REPORT.md section 5",
        "L variant only; B (optimized) variant not built at 100M")
    add("storage", "new10 Lean-side index", 100_000_000, "disk used", index, "bytes", "measured (du, recorded in REPORT.md)", "REPORT.md section 5")
    add("storage", "new10 Lean-side total", 100_000_000, "disk used", shards + index, "bytes", "derived", "REPORT.md section 5")
    add("storage", "new10 PHAT over Lean-side", 100_000_000, "storage ratio", round(s3n / (shards + index), 3), "x", "derived",
        "REPORT.md section 5", "+%.1f%% for this workload and stage only" % (100 * (s3n / (shards + index) - 1)))
    for n in (1_000_000, 10_000_000):
        add("storage", "new10 Lean-side total", n, "disk used", None, "bytes", "not recorded in the frozen report", "-", "not interpolated")
    add("storage", "new10 and reuse PHAT store", 1_000_000, "disk used", None, "bytes", "not recorded as a series build file", "-", "not interpolated")

    # build throughput
    for f, wl, n, valid, note in (
            ("s2-build-new10", "new10", 10_000_000, True, "single run"),
            ("s2-build-reuse", "reuse", 10_000_000, True, "single run"),
            ("s3-build-new10", "new10", 100_000_000, False,
             "wall_s covers only the resumed run (partitions 10 to 99); whole-build rate not valid"),
            ("s3-build-reuse", "reuse", 100_000_000, True, "single uninterrupted run")):
        b = J(f)[0]
        add("reuse_build", wl, n, "build wall time", b["wall_s"], "s", "measured" if valid else "measured, partial run (not comparable)", f + ".json", note)
        add("reuse_build", wl, n, "build throughput", round(n / b["wall_s"]) if valid else None, "objects/s",
            "derived" if valid else "not valid: not reported", f + ".json", note)

    # correctness
    for f, n in (("s1-verify-new10", 1_000_000), ("s2-verify-new10", 10_000_000), ("s2-verify-reuse", 10_000_000),
                 ("s3-verify-new10", 100_000_000), ("s3-verify-reuse", 100_000_000)):
        v = J(f)
        fid = next(r for r in v["results"] if r["check"] == "fidelity")
        rec = next(r for r in v["results"] if r["check"] == "reconstruction")
        mism = sum(fid["mismatches"].values())
        add("checks", v["wl"], n, "fidelity mismatches", mism, "objects", "measured", f + ".json", "objects checked %d" % fid["objects_checked"])
        add("checks", v["wl"], n, "reconstruction byte-identical", str(rec.get("byte_identical")), "bool", "measured", f + ".json",
            "per partition (digest not comparable with whole-stream digest)" if f == "s3-verify-reuse" else "whole stream")
    return rows, med, (shards, index, s3n)


def write_data(rows):
    cols = ["section", "series", "objects", "metric", "value", "unit", "status", "source", "note"]
    path = os.path.join(HERE, "scale-data.csv")
    new = []
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    return path, buf.getvalue()


def figure(rows, med, lean):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 11,
                         "svg.fonttype": "none"})
    BLUE, ORANGE, GREY, RED, TEAL = "#1f5fa8", "#c4680f", "#6b7280", "#b3261e", "#2f7d6d"
    fig = plt.figure(figsize=(16, 9.0), dpi=200)
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.22], hspace=0.62, wspace=0.30, left=0.06, right=0.975, top=0.78, bottom=0.03)
    fig.text(0.06, 0.955, "PHAT scale series: what was measured, up to 100 million generated objects", fontsize=15, fontweight="bold")
    fig.text(0.06, 0.918, "Synthetic deterministic workloads (new10: N/10 symbols; reuse: 256 symbols), one 2-CPU shared sandbox. Source: frozen report at commit %s (PR #14).\n"
             "Markers and bars are measurements; the dashed line in B is a preregistered criterion, not a measurement." % PINNED,
             fontsize=9.5, color=GREY, va="top", linespacing=1.5)
    fig.text(0.06, 0.865, "Negative results shown: cold retrieval missed the 3x criterion at 100M in both runs; PHAT storage exceeded the Lean-side total (new10, 100M only);\n"
             "the 100M retrieval comparison with Lean is inconclusive.", fontsize=9.5, color=RED, va="top", linespacing=1.5)

    # Panel A: storage
    ax = fig.add_subplot(gs[0, 0])
    def gb(x): return x / 1e9
    d = {(r["series"], r["objects"]): r["value"] for r in rows if r["section"] == "storage" and r["metric"] == "disk used" and r["value"] != ""}
    groups = [("10M", 10_000_000), ("100M", 100_000_000)]
    w = 0.26
    for i, (lab, n) in enumerate(groups):
        ax.bar(i - w, gb(d[("new10 PHAT store", n)]), w, color=BLUE, label="PHAT store, new10" if i == 0 else None)
        ax.bar(i + 0, gb(d[("reuse PHAT store", n)]), w, color=ORANGE, label="PHAT store, reuse" if i == 0 else None)
        ax.text(i - w, gb(d[("new10 PHAT store", n)]) + 0.2, "%.2f" % gb(d[("new10 PHAT store", n)]), ha="center", fontsize=8.5)
        ax.text(i, gb(d[("reuse PHAT store", n)]) + 0.2, "%.2f" % gb(d[("reuse PHAT store", n)]), ha="center", fontsize=8.5)
    shards, index, s3n = lean
    ax.bar(1 + w, gb(shards), w, color=GREY, label="Lean-side shards, new10")
    ax.bar(1 + w, gb(index), w, bottom=gb(shards), color="#b8bdc6", label="Lean-side index, new10")
    ax.text(1 + w, gb(shards + index) + 0.2, "%.2f" % gb(shards + index), ha="center", fontsize=8.5)
    ax.text(1 - w, gb(s3n) + 1.0, "+%.1f%%\nvs Lean-side" % (100 * (s3n / (shards + index) - 1)), ha="center", fontsize=8.5, color=RED)
    ax.text(0.0, 2.2, "Lean-side not\nrecorded at 10M\n(not interpolated)", ha="center", va="bottom", fontsize=7.8, color=GREY)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["10M objects (S2)", "100M objects (S3)"])
    ax.set_ylabel("disk used (GB)"); ax.set_ylim(0, 14)
    ax.set_title("A  Storage", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.text(0, -0.13, "Lean-side figure: L variant, new10 workload, 100M only.\nThe optimized (B) variant was not built at this scale.\nDo not generalize beyond this workload and stage.",
            transform=ax.transAxes, fontsize=7.8, color=GREY, va="top")

    # Panel B: ratio to 1M
    ax = fig.add_subplot(gs[0, 1])
    bins = [10, 100, 1000, 10000]
    sers = [("new10 S2 10M", "10M (S2)", TEAL, "o", "-"),
            ("new10 S3 100M run 1 (contended, with Lean-side bench running)", "100M run 1 (contended)", BLUE, "s", "-"),
            ("new10 S3 100M run 2 (clean rerun, PHAT side only)", "100M run 2 (clean rerun)", RED, "D", "-")]
    base = {r["bin"]: r["cold_ms"] for r in med["new10 S1 1M"]}
    ax.axhspan(THRESHOLD, 30, color=RED, alpha=0.07, lw=0)
    ax.axhline(THRESHOLD, color=RED, ls="--", lw=1.8)
    ax.text(8, THRESHOLD * 1.05, "preregistered criterion: within 3x of the 1M run", color=RED, fontsize=8.5, va="bottom")
    for key, lab, c, mk, ls in sers:
        ys = [r["cold_ms"] / base[r["bin"]] for r in med[key]]
        ax.plot(bins, ys, ls, marker=mk, color=c, label=lab, lw=1.6, ms=6)
        for x, y in zip(bins, ys):
            ax.text(x, y * 1.09, "%.1f" % y, ha="center", fontsize=7.8, color=c)
    ax.axhline(1, color=GREY, lw=0.8)
    ax.text(8, 1.04, "1M run = 1.0", fontsize=8, color=GREY, va="bottom")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.8, 30); ax.set_xlim(7, 14000)
    ax.set_xticks(bins); ax.set_xticklabels(["10", "100", "1,000", "10,000"])
    ax.set_yticks([1, 2, 3, 5, 10, 20]); ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: ("%g" % v) + "x"))
    ax.set_xlabel("closure size bin (objects in the dependency closure)")
    ax.set_ylabel("cold median latency, ratio to 1M")
    ax.set_title("B  Cold retrieval versus corpus size (new10)", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.text(0, -0.13, "All retrieved sets equal the oracle; reconstructions are byte-identical.\nThe clean rerun was slower, so contention does not explain the miss.\nReuse has no 1M baseline: the criterion is not evaluated for it.",
            transform=ax.transAxes, fontsize=7.8, color=GREY, va="top")

    # Panel C: reuse performance
    ax = fig.add_subplot(gs[0, 2])
    for key, lab, c, mk in (("reuse S2 10M", "reuse, 10M (S2)", ORANGE, "o"), ("reuse S3 100M", "reuse, 100M (S3)", "#7a3b00", "s")):
        xs = [r["closure"] for r in med[key]]; ys = [r["cold_ms"] for r in med[key]]
        ax.plot(xs, ys, "-", marker=mk, color=c, label=lab, lw=1.6, ms=6)
        for x, y in zip(xs, ys):
            up = key == "reuse S3 100M"
            ax.text(x, y * (1.14 if up else 0.84), "%.0f" % y if y >= 10 else "%.1f" % y, ha="center", va="bottom" if up else "top", fontsize=7.8, color=c)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.6, 700)
    ax.set_xlabel("median closure size of the bin (objects)"); ax.set_ylabel("cold median latency (ms)")
    ax.set_title("C  Reuse workload: cold retrieval, build", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    bw = {(r["series"], r["objects"]): r for r in rows if r["section"] == "reuse_build" and r["metric"] == "build throughput"}
    t = lambda wl, n: bw[(wl, n)]["value"]
    txt = ("Build throughput (objects/s):\n"
           "  10M  new10 %s, reuse %s (single runs)\n"
           "  100M reuse %s (single uninterrupted run)\n"
           "  100M new10: not reported (recorded time covers the\n"
           "  resumed run only; not comparable)" % (format(t("new10", 10_000_000), ","), format(t("reuse", 10_000_000), ","), format(t("reuse", 100_000_000), ",")))
    ax.text(0.98, 0.04, txt, transform=ax.transAxes, fontsize=7.8, ha="right", va="bottom", color="#222",
            bbox=dict(boxstyle="round,pad=0.4", fc="#f4f5f7", ec="#d0d4da"))
    ax.text(0, -0.13, "The reuse S3 closure run preceded completion of that store's\nverification (which later passed). Fidelity: 0 mismatches and\nbyte-identical reconstruction on every store in scale-data.csv.",
            transform=ax.transAxes, fontsize=7.8, color=GREY, va="top")

    # footer strip
    axf = fig.add_subplot(gs[1, :]); axf.axis("off")
    axf.text(0, 1.0, "Not shown because not measured: Lean-side storage at 1M and 10M; a 1M reuse retrieval run; a 100M retrieval comparison against Lean on a quiet machine;\n"
             "H5 (verified discovery per unit of computation), which is untested. Cold figures differ between the two 100M runs by 1.3 to 2.2x.",
             fontsize=8.8, color=GREY, va="top", linespacing=1.5)
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(HERE, "PHAT-scale-performance." + ext), dpi=200 if ext == "png" else None, facecolor="white")


def main():
    rows, med, lean = build_data()
    path, csv_text = write_data(rows)
    jpath = os.path.join(HERE, "scale-data.json")
    jtext = json.dumps(dict(pinned_commit=PINNED, threshold=THRESHOLD, rows=rows), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        for p, t in ((path, csv_text), (jpath, jtext)):
            if not os.path.exists(p) or open(p).read() != t:
                sys.exit("DATA MISMATCH: " + p)
        print("scale data reproduced exactly")
        return
    open(path, "w").write(csv_text); open(jpath, "w").write(jtext)
    figure(rows, med, lean)
    print("wrote", len(rows), "data rows and the figure")


if __name__ == "__main__":
    main()
