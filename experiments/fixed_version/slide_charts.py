"""Animated, text-free SVG charts for the presentation (labels go on the slide).

    python experiments/slide_charts.py <out_dir>
Reads experiments/results/runs.csv and landscape.csv. Prints label positions.
"""

import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
GRID = "#3A3028"
SER = {"wall_gap_15x15": "#CC8030", "u_trap_20x20": "#22A399", "random_20x20": "#9575DD", "random_30x30": "#DE5B57"}
SEQ = ["#2A231D", "#3E2C1B", "#5C3A18", "#844E17", "#B0661C", "#DB8A2E", "#FFC56B"]


def load(name):
    with open(os.path.join(RES, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mean(xs):
    return float(np.mean(xs)) if xs else float("nan")


def line_chart(xs, series, ymax, W=760, H=380, metric="gap", rows=None, sweep=None, label=""):
    n = len(xs)
    xpos = [W * (i + 0.5) / n for i in range(n)]
    body = []
    for k in range(5):  # gridlines at 0, 25, 50, 75, 100 % of ymax
        y = H - H * k / 4
        body.append(f'<path d="M0 {y:.0f}H{W}" stroke="{GRID}" stroke-width="{3 if k == 0 else 1.5}"/>')
    for s, (name, vals) in enumerate(series.items()):
        pts = [(xpos[i], H - H * min(v, ymax) / ymax) for i, v in enumerate(vals)]
        L = int(sum(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(n - 1))) + 2
        d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        t0 = 0.4 + 0.35 * s
        body.append(f'<path d="{d}" fill="none" stroke="{SER[name]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" '
                    f'stroke-dasharray="{L}" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" dur="{t0 + 1.4:.2f}s" '
                    f'values="{L};{L};0" keyTimes="0;{t0 / (t0 + 1.4):.3f};1"/></path>')
        for x, y in pts:
            body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{SER[name]}" stroke="#1C1814" stroke-width="2">'
                        f'<animate attributeName="opacity" dur="{t0 + 1.6:.2f}s" values="0;0;1" keyTimes="0;{(t0 + 1.2) / (t0 + 1.6):.3f};1"/></circle>')
    return f'<svg aria-label="{label}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>"


def sweep_series(rows, sweep, metric):
    vals = sorted({float(r["value"]) for r in rows if r["sweep"] == sweep})
    out = {}
    for p in SER:
        seq = []
        for v in vals:
            sel = [r for r in rows if r["problem"] == p and r["sweep"] == sweep and float(r["value"]) == v]
            if metric == "gap":
                seq.append(mean([float(r["gap_pct"]) for r in sel if r["found"] == "1"]))
            else:
                seq.append(100 * mean([r["optimal"] == "1" for r in sel]))
        out[p] = seq
    return vals, out


def convergence(rows, W=1100, H=420, ymax=1.6):
    """Best length / optimum over 100 iterations (baseline, 10 seeds)."""
    body = []
    for k in range(4):
        y = H - H * k / 3  # 1.0, 1.2, 1.4, 1.6
        body.append(f'<path d="M0 {y:.0f}H{W}" stroke="{GRID}" stroke-width="{3 if k == 0 else 1.5}"/>')
    for s, p in enumerate(SER):
        sel = [r for r in rows if r["problem"] == p and r["sweep"] == "iterations" and float(r["value"]) == 100]
        curves = np.array([[float(x) / int(r["optimum"]) for x in r["best_curve"].split()] for r in sel])
        m = curves.mean(axis=0)
        pts = [(round(W * i / 99), round(H - H * (min(v, ymax) - 1) / (ymax - 1))) for i, v in enumerate(m)]
        pts = [p for k, p in enumerate(pts) if k in (0, len(pts) - 1) or not (pts[k - 1][1] == p[1] == pts[k + 1][1])]
        d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        L = int(sum(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))) + 2
        t0 = 0.3 + 0.4 * s
        body.append(f'<path d="{d}" fill="none" stroke="{SER[p]}" stroke-width="4" stroke-linejoin="round" '
                    f'stroke-dasharray="{L}" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" dur="{t0 + 2.2:.2f}s" '
                    f'values="{L};{L};0" keyTimes="0;{t0 / (t0 + 2.2):.3f};1"/></path>')
    return f'<svg aria-label="همگرایی چهار مسئله در ۱۰۰ تکرار" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>"


def result_bars(rows, W=760, bh=46, gap=30):
    probs = ["open_10x10", "maze_15x15", "wall_gap_15x15", "random_20x20", "u_trap_20x20", "random_30x30"]
    body, info = [], []
    for i, p in enumerate(probs):
        sel = [r for r in rows if r["problem"] == p and r["sweep"] == "alpha" and float(r["value"]) == 1.0]
        opt = 100 * mean([r["optimal"] == "1" for r in sel])
        gapv = mean([float(r["gap_pct"]) for r in sel])
        y = i * (bh + gap)
        L = W * opt / 100
        body.append(f'<rect x="0" y="{y}" width="{W}" height="{bh}" rx="8" fill="#2A231D"/>')
        t0 = 0.3 + 0.15 * i
        body.append(f'<rect x="{W - L:.0f}" y="{y}" width="{L:.0f}" height="{bh}" rx="8" fill="{"#CC8030" if opt == 100 else "#8A6A4A"}">'
                    f'<animate attributeName="width" dur="{t0 + 1:.2f}s" values="0;0;{L:.0f}" keyTimes="0;{t0 / (t0 + 1):.3f};1"/>'
                    f'<animate attributeName="x" dur="{t0 + 1:.2f}s" values="{W};{W};{W - L:.0f}" keyTimes="0;{t0 / (t0 + 1):.3f};1"/></rect>')
        info.append((p, round(opt), round(gapv, 1), y))
    H = len(probs) * (bh + gap) - gap
    return f'<svg aria-label="درصد اجراهایی که به جواب بهینه رسیدند برای شش مسئله" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>", info


def landscape(rows, problem, cell=78, gapc=6):
    A = [0.0, 0.5, 1.0, 2.0, 3.0]
    B = [0.0, 1.0, 2.0, 3.0, 5.0]
    body, best, vals = [], None, {}
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            sel = [r for r in rows if r["problem"] == problem and float(r["alpha"]) == a and float(r["beta"]) == b]
            g = mean([float(r["gap_pct"]) for r in sel if r["found"] == "1"])
            vals[(i, j)] = g
            if best is None or g < vals[best]:
                best = (i, j)
    for (i, j), g in vals.items():
        lv = 0 if g <= 0.5 else min(len(SEQ) - 1, 1 + int(np.log2(g + 1) * 1.1))
        x, y = j * (cell + gapc), (len(A) - 1 - i) * (cell + gapc)  # alpha grows upwards
        delay = 0.2 + 0.05 * (i + j)
        body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="8" fill="{SEQ[lv]}">'
                    f'<animate attributeName="opacity" dur="{delay + 0.5:.2f}s" values="0;0;1" keyTimes="0;{delay / (delay + 0.5):.3f};1"/></rect>')
    bi, bj = best
    bx, by = bj * (cell + gapc), (len(A) - 1 - bi) * (cell + gapc)
    body.append(f'<rect x="{bx + 3}" y="{by + 3}" width="{cell - 6}" height="{cell - 6}" rx="6" fill="none" stroke="#F4ECE1" stroke-width="4">'
                f'<animate attributeName="opacity" dur="2.2s" values="0;0;1" keyTimes="0;0.7;1"/></rect>')
    S = 5 * cell + 4 * gapc
    return f'<svg aria-label="نقشه‌ی فاصله تا بهینه برای ترکیب‌های آلفا و بتا" width="{S}" height="{S}" viewBox="0 0 {S} {S}">' + "".join(body) + "</svg>", \
        {k: round(v, 1) for k, v in [(f"{A[i]},{B[j]}", g) for (i, j), g in vals.items()]}, (A[bi], B[bj])


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    rows = load("runs.csv")
    land = load("landscape.csv")
    meta = {}

    def save(name, s):
        with open(os.path.join(out, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(s)
        print(f"{name:14s} {len(s.encode()) / 1024:5.1f} KB")

    for sweep, metric, ymax, label in (("evaporation_rate", "gap", 50, "اثر نرخ تبخیر"), ("Q", "gap", 10, "اثر Q"),
                                       ("ants", "opt", 100, "اثر تعداد مورچه‌ها"), ("iterations", "gap", 80, "اثر تعداد تکرار"),
                                       ("alpha", "gap", 50, "اثر آلفا"), ("beta", "gap", 12, "اثر بتا")):
        xs, series = sweep_series(rows, sweep, metric)
        W = 760
        save("chart_" + sweep, line_chart(xs, series, ymax, W=W, label=label))
        meta[sweep] = {"xs": xs, "series": {k: [round(v, 1) for v in s] for k, s in series.items()}}
    save("chart_convergence", convergence(rows))
    s, info = result_bars(rows)
    save("chart_results", s)
    meta["results"] = info
    for p in ("wall_gap_15x15", "u_trap_20x20", "random_20x20"):
        s, vals, best = landscape(land, p)
        save("land_" + p, s)
        meta["land_" + p] = {"best": best, "vals": vals}
    print(json.dumps(meta, ensure_ascii=False))
