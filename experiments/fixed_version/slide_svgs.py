"""Animated SVG graphics (SMIL) for the presentation, drawn from real runs.

    python experiments/slide_svgs.py <out_dir>

Every graphic is text-free (slides put labels as real text next to it) and its
attributes hold the final frame, so a still/PDF shows the finished picture.
"""

import contextlib
import io
import math
import os
import sys
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
sys.path.insert(0, HERE)
import ACO  # noqa: E402
import Problem  # noqa: E402
from problems import PROBLEMS  # noqa: E402

# palette (validated with the dataviz skill: dark mode, surface #1C1814)
BG = "#1C1814"
CELL = "#241E19"
GRID = "#2F2822"
WALL = "#4B3E33"
AMBER = "#CC8030"
TEAL = "#22A399"
VIOLET = "#9575DD"
CORAL = "#DE5B57"
LIGHT = "#F4ECE1"
GLOW = "#FFC56B"
HEAT = ["#241E19", "#2E231A", "#3C2A19", "#56361A", "#7A4719", "#A8611C", "#DB8A2E", "#FFC56B"]

FIX = dict(iterations=50, ants=10, alpha=1.0, beta=2.0, evaporation_rate=0.1, Q=1.0)


def bfs_path(p):
    prev = {p.start: None}
    q = deque([p.start])
    while q:
        cur = q.popleft()
        if cur == p.dest:
            break
        for n in p.valid_neighbors(cur):
            if n not in prev:
                prev[n] = cur
                q.append(n)
    path, cur = [], p.dest
    while cur is not None:
        path.append(cur)
        cur = prev.get(cur)
    return path[::-1]


def run(problem, seed=0, history=False, **kw):
    params = dict(FIX, **kw)
    np.random.seed(seed)
    aco = ACO.ACO(problem, record_history=history, verbose=False, **params)
    with contextlib.redirect_stdout(io.StringIO()):
        aco.run()
    return aco


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def cells_path(cells, c, ox=0, oy=0, inset=1):
    """Cells as one path; horizontal runs of neighbouring cells merge into one rectangle."""
    rows = {}
    for r, col in sorted(cells):
        rows.setdefault(r, []).append(col)
    out = []
    s = c - 2 * inset
    for r, cols in rows.items():
        start = prev = cols[0]
        for col in cols[1:] + [None]:
            if col is not None and col == prev + 1:
                prev = col
                continue
            w = (prev - start + 1) * c - 2 * inset
            out.append(f"M{n(ox + start * c + inset)} {n(oy + r * c + inset)}h{n(w)}v{n(s)}h-{n(w)}z")
            if col is not None:
                start = prev = col
    return "".join(out)


def staged(attr, start, end, total, t0, t1, repeat=False):
    """Animate attr from start to end between t0 and t1 inside a `total`-second timeline."""
    k0, k1 = round(t0 / total, 3), round(t1 / total, 3)
    rep = ' repeatCount="indefinite"' if repeat else ""
    return (f'<animate attributeName="{attr}" dur="{total}s" values="{start};{start};{end};{end}" '
            f'keyTimes="0;{k0};{k1};1"{rep}/>')


def grid_layer(p, c, ox=0, oy=0, wall_anim=None, lines=True):
    free = [(r, col) for r in range(p.row) for col in range(p.column) if p.grid[r][col] == 0]
    walls = [(r, col) for r in range(p.row) for col in range(p.column) if p.grid[r][col] == 1]
    gl = "".join(f"M{n(ox + k * c)} {n(oy)}v{n(p.row * c)}" for k in range(1, p.column)) + \
        "".join(f"M{n(ox)} {n(oy + k * c)}h{n(p.column * c)}" for k in range(1, p.row))
    out = [f'<rect x="{n(ox)}" y="{n(oy)}" width="{n(p.column * c)}" height="{n(p.row * c)}" rx="6" fill="{CELL}"/>',
           f'<path d="{gl}" stroke="{GRID}" stroke-width="{max(1, round(c / 14))}"/>' if lines else ""]
    if walls:
        anim = staged("opacity", 0, 1, wall_anim[0], wall_anim[1], wall_anim[2]) if wall_anim else ""
        out.append(f'<path d="{cells_path(walls, c, ox, oy, 0)}" fill="{WALL}">{anim}</path>')
    return "".join(out)


def heat_layer(p, pher, c, ox=0, oy=0, t=(2.4, 0.2, 1.6)):
    # strongest direction leaving each cell; brightness on a log scale whose
    # range is at least 100x, so a nearly uniform map stays dark
    total = pher.max(axis=2)
    free = p.grid == 0
    vals = total[free]
    lo, hi = vals.min(), vals.max()
    if hi <= lo:
        return ""
    norm = np.zeros_like(total)
    norm[free] = np.clip(np.log(total[free] / lo) / max(np.log(hi / lo), np.log(100)), 0, 1)
    levels = np.clip((norm * (len(HEAT) - 1)).round().astype(int), 0, len(HEAT) - 1)
    out = []
    T, a, b = t
    for lv in range(1, len(HEAT)):
        cells = [(r, col) for r in range(p.row) for col in range(p.column) if free[r][col] and levels[r][col] == lv]
        if not cells:
            continue
        # brighter levels arrive later: the trail "heats up"
        t0 = a + (b - a) * (lv - 1) / (len(HEAT) - 1)
        out.append(f'<path d="{cells_path(cells, c, ox, oy)}" fill="{HEAT[lv]}">'
                   f'{staged("opacity", 0, 1, T, t0, t0 + 0.5)}</path>')
    return "".join(out)


def centre(cell, c, ox=0, oy=0):
    return ox + cell[1] * c + c / 2, oy + cell[0] * c + c / 2


def corners(pts):
    """Drop points that lie on a straight line between their neighbours."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = out[-1], pts[i], pts[i + 1]
        if (x1 - x0) * (y2 - y1) != (y1 - y0) * (x2 - x1):
            out.append(pts[i])
    out.append(pts[-1])
    return out


def path_line(path, c, ox=0, oy=0, color=LIGHT, width=None, draw=(3.0, 1.0, 2.6), dash=None, opacity=1):
    pts = corners([(round(x), round(y)) for x, y in (centre(p, c, ox, oy) for p in path)])
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    width = width or max(3, c * 0.2)
    d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    T, a, b = draw
    L = math.ceil(length)
    if dash:
        return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" '
                f'stroke-linejoin="round" stroke-dasharray="{dash}" opacity="{opacity}">'
                f'{staged("opacity", 0, opacity, T, a, b)}</path>')
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" '
            f'stroke-linejoin="round" stroke-dasharray="{L}" stroke-dashoffset="0" opacity="{opacity}">'
            f'{staged("stroke-dashoffset", L, 0, T, a, b)}</path>')


def ants(path, c, ox=0, oy=0, n=3, speed=0.09, color=TEAL, r=None):
    pts = [centre(x, c, ox, oy) for x in path]
    x0, y0 = pts[0]
    rel = "M0 0" + "".join(f"L{x - x0:.0f} {y - y0:.0f}" for x, y in pts[1:])
    dur = round(len(pts) * speed, 2)
    r = r or max(3.5, c * 0.2)
    out = []
    for i in range(n):
        out.append(f'<circle cx="{x0:.0f}" cy="{y0:.0f}" r="{r:.1f}" fill="{color}" stroke="{LIGHT}" stroke-width="2">'
                   f'<animateMotion dur="{dur}s" begin="{round(i * dur / n, 2)}s" repeatCount="indefinite" path="{rel}"/></circle>')
    return "".join(out)


def endpoints(p, c, ox=0, oy=0, pulse=True):
    sx, sy = centre(p.start, c, ox, oy)
    dx, dy = centre(p.dest, c, ox, oy)
    r = max(5, c * 0.34)
    anim = (f'<animate attributeName="r" dur="2s" values="{r:.1f};{r * 1.6:.1f};{r:.1f}" repeatCount="indefinite"/>'
            if pulse else "")
    return (f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r:.1f}" fill="{TEAL}" stroke="{BG}" stroke-width="2"/>'
            f'<circle cx="{dx:.0f}" cy="{dy:.0f}" r="{r * 1.6:.1f}" fill="none" stroke="{CORAL}" stroke-width="2" opacity="0.7">{anim}</circle>'
            f'<circle cx="{dx:.0f}" cy="{dy:.0f}" r="{r:.1f}" fill="{CORAL}" stroke="{BG}" stroke-width="2"/>')


def svg(w, h, body, label):
    return f'<svg aria-label="{label}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


# ------------------------------------------------------------------ graphics
def cover():
    p = PROBLEMS["u_trap_20x20"]()
    aco = run(p, seed=0)
    c = 30
    body = grid_layer(p, c) + heat_layer(p, aco.pheromones, c) + path_line(aco.best_path, c) + \
        ants(aco.best_path, c, n=4) + endpoints(p, c)
    return svg(p.column * c, p.row * c, body, "جدول ۲۰ در ۲۰ با تله‌ی U؛ رد فرومون و مورچه‌ها روی کوتاه‌ترین مسیر"), aco.best_cost


def problem_slide():
    p = PROBLEMS["u_trap_20x20"]()
    c = 30
    body = grid_layer(p, c, wall_anim=(1.6, 0.2, 1.2)) + endpoints(p, c) + \
        path_line(bfs_path(p), c, color=TEAL, width=4, draw=(3.4, 1.6, 3.2), dash="2 9")
    return svg(p.column * c, p.row * c, body, "جدول نمونه با دیوار U شکل، خانه‌ی شروع، مقصد و کوتاه‌ترین مسیر")


def evolution():
    p = PROBLEMS["wall_gap_15x15"]()
    aco = run(p, seed=1, history=True)
    snaps = [h for h in aco.history if h["status"] == "Pheromones updated"]
    at = [3, 10, 25, 50]
    c, gap = 24, 56
    size = p.column * c
    body, costs = [], []
    for k, it in enumerate(at):
        s = snaps[it - 1]
        ox = (len(at) - 1 - k) * (size + gap)  # right to left: reading order of the slides
        t0 = 0.3 + k * 1.1
        body.append(grid_layer(p, c, ox))
        body.append(heat_layer(p, s["pheromones"], c, ox, 0, t=(t0 + 2.2, t0, t0 + 0.9)))
        if s["best_path"]:
            body.append(path_line(s["best_path"], c, ox, 0, width=4, draw=(t0 + 2.4, t0 + 0.9, t0 + 1.9)))
        body.append(endpoints(p, c, ox, 0, pulse=False))
        costs.append(len(s["best_path"]) - 1 if s["best_path"] else None)
    w = 4 * size + 3 * gap
    return svg(w, size, "".join(body), "تحول نقشه‌ی فرومون در تکرارهای ۱، ۴، ۱۲ و ۵۰"), costs, (size, gap)


def thumbs():
    names = list(PROBLEMS)
    box, gap = 230, 48
    body = []
    for i, n in enumerate(names):
        p = PROBLEMS[n]()
        c = box / max(p.row, p.column)
        ox, oy = (i % 3) * (box + gap), (i // 3) * (box + gap)
        body.append(grid_layer(p, c, ox, oy, lines=False))
        t0 = 0.4 + i * 0.35
        body.append(path_line(bfs_path(p), c, ox, oy, color=TEAL, width=max(2.5, c * 0.35), draw=(t0 + 1.6, t0, t0 + 1.4)))
        body.append(endpoints(p, c, ox, oy, pulse=False))
    return svg(3 * box + 2 * gap, 2 * box + gap, "".join(body).replace(".0 ", " "), "شش مسئله‌ی محک با کوتاه‌ترین مسیر هر کدام")


def backtrack():
    # 7 x 11 corridor; a dead-end pocket the ant walks into and backs out of.
    rows, cols = 7, 11
    blocks = [(r, c) for r in range(rows) for c in range(cols)]
    open_cells = set()
    for c in range(cols):
        open_cells.add((3, c))  # main corridor
    for r in range(0, 3):
        open_cells.add((r, 4))  # dead-end branch up
    open_cells |= {(0, 5), (0, 6)}  # branch turns right, then stops
    for r in range(4, 7):
        open_cells.add((r, 8))  # exit down to the destination
    blocks = [b for b in blocks if b not in open_cells]
    p = Problem.Problem(rows, cols, (3, 0), (6, 8))
    p.set_blocks(blocks)
    c = 64
    walk = [(3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (2, 4), (1, 4), (0, 4), (0, 5), (0, 6),
            (0, 5), (0, 4), (1, 4), (2, 4), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8), (4, 8), (5, 8), (6, 8)]
    dead = [(0, 6), (0, 5), (0, 4), (1, 4), (2, 4)]
    step, T = 0.38, 0.38 * (len(walk) - 1) + 3.0
    pts = [centre(x, c) for x in walk]
    x0, y0 = pts[0]
    rel = "M0 0" + "".join(f"L{x - x0:.0f} {y - y0:.0f}" for x, y in pts[1:])
    key = ";".join(str(round(min(1, i * step / (T - 3.0)) * (T - 3.0) / T, 3)) for i in range(len(walk)))
    kp = ";".join(str(round(i / (len(walk) - 1), 3)) for i in range(len(walk)))
    body = [grid_layer(p, c)]
    # dead cells turn coral the moment the ant backs out of them
    for cell in dead:
        i = len(walk) - 1 - walk[::-1].index(cell)  # last visit
        t_dead = (i + 1) * step
        k = round(t_dead / T, 3)
        body.append(f'<path d="{cells_path([cell], c, 0, 0, 4)}" fill="{CORAL}" opacity="0.55">'
                    f'<animate attributeName="opacity" dur="{T}s" values="0;0;0.55;0.55;0" keyTimes="0;{k};{min(0.97, k + 0.03)};0.97;1" repeatCount="indefinite"/></path>')
    final = [(3, c2) for c2 in range(0, 9)] + [(4, 8), (5, 8), (6, 8)]
    L = math.ceil(sum(math.dist(centre(final[i], c), centre(final[i + 1], c)) for i in range(len(final) - 1)))
    d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in (centre(f, c) for f in final))
    k_end = round((T - 3.0) / T, 3)
    body.append(f'<path d="{d}" fill="none" stroke="{GLOW}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" '
                f'stroke-dasharray="{L}" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" dur="{T}s" '
                f'values="{L};{L};0;0;{L}" keyTimes="0;{k_end};{min(0.97, k_end + 0.08)};0.97;1" repeatCount="indefinite"/></path>')
    body.append(endpoints(p, c, pulse=False))
    body.append(f'<circle cx="{x0:.0f}" cy="{y0:.0f}" r="13" fill="{LIGHT}" stroke="{BG}" stroke-width="3">'
                f'<animateMotion dur="{T}s" repeatCount="indefinite" path="{rel}" keyPoints="{kp}" keyTimes="{key}" calcMode="linear"/></circle>')
    pos = {"pocket": centre((0, 6), c), "fork": centre((3, 4), c)}
    return svg(cols * c, rows * c, "".join(body), "مورچه وارد بن‌بست می‌شود، خانه‌ها را علامت می‌زند، برمی‌گردد و به مقصد می‌رسد"), pos, c


def mmas_paths():
    rows, cols = 8, 14
    p = Problem.Problem(rows, cols, (4, 0), (4, 13))
    p.set_blocks([(r, 6) for r in range(2, 7)])
    c = 52
    short = [(4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (3, 5), (2, 5), (1, 5), (1, 6), (1, 7), (2, 7), (3, 7), (4, 7)] + \
        [(4, k) for k in range(8, 14)]
    mid = [(4, 0), (3, 0), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1)] + [(7, k) for k in range(2, 13)] + \
        [(6, 12), (5, 12), (4, 12), (4, 13)]
    longp = [(4, 0), (4, 1), (4, 2), (3, 2), (2, 2), (1, 2), (0, 2)] + [(0, k) for k in range(3, 10)] + \
        [(1, 9), (2, 9), (3, 9), (3, 10), (2, 10), (1, 10), (1, 11), (2, 11), (3, 11), (4, 11), (4, 12), (4, 13)]
    T = 6.0
    body = [grid_layer(p, c)]
    for path, col, delay in ((longp, VIOLET, 0.3), (mid, TEAL, 0.6), (short, GLOW, 0.9)):
        pts = [centre(x, c) for x in path]
        L = math.ceil(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)))
        d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        k0, k1 = round(delay / T, 3), round((delay + 1.4) / T, 3)
        if col == GLOW:
            body.append(f'<path d="{d}" fill="none" stroke="{AMBER}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" opacity="0.35">'
                        f'<animate attributeName="opacity" dur="{T}s" values="0;0;0.35;0.35" keyTimes="0;0.45;0.6;1"/>'
                        f'<animate attributeName="stroke-width" dur="2.4s" begin="3.6s" values="22;30;22" repeatCount="indefinite"/></path>')
            op, w = 1, 7
            fade = ""
        else:
            op, w = 0.3, 4
            fade = f'<animate attributeName="opacity" dur="{T}s" values="1;1;1;0.3" keyTimes="0;{k1};0.45;0.6"/>'
        body.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" '
                    f'stroke-dasharray="{L}" stroke-dashoffset="0" opacity="{op}">'
                    f'<animate attributeName="stroke-dashoffset" dur="{T}s" values="{L};{L};0;0" keyTimes="0;{k0};{k1};1"/>{fade}</path>')
    body.append(endpoints(p, c, pulse=False))
    body.append(ants(short, c, n=3, speed=0.16, r=8))
    lengths = (len(longp) - 1, len(mid) - 1, len(short) - 1)
    return svg(cols * c, rows * c, "".join(body), "سه مسیر با طول‌های مختلف؛ فقط کوتاه‌ترین فرومون می‌گیرد"), lengths


def update_bars():
    """Six edges: evaporation, deposit on the best path, clamp to [tau_min, tau_max]."""
    w, h, bw, gap = 880, 460, 96, 52
    base = h - 20
    scale = 340
    start = [0.70, 0.55, 0.95, 0.40, 0.25, 0.08]
    rho = 0.3
    evap = [v * (1 - rho) for v in start]
    best = {1, 2}  # edges on the iteration-best path
    dep = [v + (0.55 if i in best else 0) for i, v in enumerate(evap)]
    tmax, tmin = 0.95, 0.12
    clamp = [min(tmax, max(tmin, v)) for v in dep]
    T = 9.0
    times = "0;0.1;0.25;0.35;0.5;0.62;0.75;0.92;1"
    body = []
    x0 = (w - (6 * bw + 5 * gap)) / 2
    for i in range(6):
        seq = [start[i], start[i], evap[i], evap[i], dep[i], dep[i], clamp[i], clamp[i], start[i]]
        hs = ";".join(f"{v * scale:.0f}" for v in seq)
        ys = ";".join(f"{base - v * scale:.0f}" for v in seq)
        x = x0 + i * (bw + gap)
        col = AMBER if i in best else "#8A6A4A"
        body.append(f'<rect x="{x:.0f}" y="{base - clamp[i] * scale:.0f}" width="{bw}" height="{clamp[i] * scale:.0f}" rx="6" fill="{col}">'
                    f'<animate attributeName="height" dur="{T}s" values="{hs}" keyTimes="{times}" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" dur="{T}s" values="{ys}" keyTimes="{times}" repeatCount="indefinite"/></rect>')
    body.append(f'<rect x="0" y="{base}" width="{w}" height="3" fill="{GRID}"/>')
    for v, col in ((tmax, CORAL), (tmin, TEAL)):
        y = base - v * scale
        body.append(f'<path d="M0 {y:.0f}H{w}" stroke="{col}" stroke-width="3" stroke-dasharray="14 10" opacity="1">'
                    f'<animate attributeName="opacity" dur="{T}s" values="0;0;1;1;0" keyTimes="0;0.6;0.66;0.95;1" repeatCount="indefinite"/></path>')
    return svg(w, h, "".join(body), "میله‌های فرومون شش یال: تبخیر، افزودن روی بهترین مسیر، و محدود شدن بین حداقل و حداکثر"), \
        dict(tmax_y=base - tmax * scale, tmin_y=base - tmin * scale, x0=x0, bw=bw, gap=gap)


def choice():
    # zoomed 3x3 around the ant; came from above; probabilities 0.47 down, 0.26 left/right
    c = 150
    body = [f'<rect x="0" y="0" width="{3 * c}" height="{3 * c}" rx="10" fill="{GRID}"/>']
    for r in range(3):
        for col in range(3):
            fill = CELL
            if (r, col) in ((0, 0), (0, 2), (2, 0), (2, 2)):
                fill = WALL
            body.append(f'<rect x="{col * c + 3}" y="{r * c + 3}" width="{c - 6}" height="{c - 6}" rx="8" fill="{fill}"/>')
    cx = cy = 1.5 * c
    # visited cell above: crossed
    body.append(f'<path d="M{c + 45} 45L{2 * c - 45} {c - 45}M{2 * c - 45} 45L{c + 45} {c - 45}" stroke="{CORAL}" stroke-width="8" stroke-linecap="round" opacity="0.8"/>')
    arrows = [((1.5 * c, 2.5 * c - 30), 0.47), ((30, 1.5 * c), 0.26), ((3 * c - 30, 1.5 * c), 0.26)]
    for (tx, ty), pr in arrows:
        w = 6 + pr * 40
        body.append(f'<path d="M{cx:.0f} {cy:.0f}L{tx:.0f} {ty:.0f}" stroke="{AMBER}" stroke-width="{w:.0f}" stroke-linecap="round" opacity="0.9">'
                    f'<animate attributeName="stroke-width" dur="3s" values="2;{w:.0f};{w:.0f}" keyTimes="0;0.4;1"/></path>')
    body.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="26" fill="{LIGHT}" stroke="{BG}" stroke-width="4"/>')
    # the chosen move: a ghost ant that goes down and comes back
    body.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="14" fill="{GLOW}"><animateMotion dur="3.2s" begin="1.4s" repeatCount="indefinite" path="M0 0L0 {c:.0f}"/>'
                f'<animate attributeName="opacity" dur="3.2s" begin="1.4s" values="1;1;0" keyTimes="0;0.7;1" repeatCount="indefinite"/></circle>')
    return svg(3 * c, 3 * c, "".join(body), "مورچه در خانه‌ی وسط؛ ضخامت هر پیکان احتمال رفتن به آن جهت است")


def prob_bars():
    w, h, bh, gap = 620, 300, 64, 40
    vals = [0.47, 0.26, 0.26]
    body = []
    for i, v in enumerate(vals):
        y = i * (bh + gap)
        L = v * w / 0.5
        body.append(f'<rect x="{w - L:.0f}" y="{y}" width="{L:.0f}" height="{bh}" rx="6" fill="{AMBER if i == 0 else "#8A6A4A"}">'
                    f'<animate attributeName="width" dur="1.4s" values="0;{L:.0f}" keyTimes="0;1"/>'
                    f'<animate attributeName="x" dur="1.4s" values="{w};{w - L:.0f}" keyTimes="0;1"/></rect>')
    return svg(w, 3 * bh + 2 * gap, "".join(body), "احتمال سه جهت: پایین ۰٫۴۷، چپ ۰٫۲۶، راست ۰٫۲۶")


def cycle():
    R, cx, cy = 250, 330, 330
    body = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GRID}" stroke-width="10"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{AMBER}" stroke-width="10" stroke-dasharray="40 1531" stroke-linecap="round" opacity="0.9">'
            f'<animate attributeName="stroke-dashoffset" dur="6s" values="0;-1571" repeatCount="indefinite"/></circle>']
    angles = [-90, 0, 90, 180]
    cols = [TEAL, AMBER, VIOLET, CORAL]
    for k, (a, col) in enumerate(zip(angles, cols)):
        x = cx + R * math.cos(math.radians(a))
        y = cy + R * math.sin(math.radians(a))
        body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="44" fill="{BG}" stroke="{col}" stroke-width="8"/>')
        body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="44" fill="{col}" opacity="0.25">'
                    f'<animate attributeName="opacity" dur="6s" begin="{k * 1.5}s" values="0.15;0.9;0.15;0.15" keyTimes="0;0.08;0.3;1" repeatCount="indefinite"/></circle>')
    return svg(2 * cx, 2 * cy, "".join(body), "چرخه‌ی چهار مرحله‌ای الگوریتم")


def idea():
    w, h = 700, 520
    short = "M110 260 C 250 90, 450 90, 590 260"
    long_ = "M110 260 C 200 520, 500 520, 590 260"
    body = [f'<path d="{long_}" fill="none" stroke="{AMBER}" stroke-width="4" stroke-linecap="round" opacity="0.35">'
            f'<animate attributeName="stroke-width" dur="6s" values="14;4;4" keyTimes="0;0.7;1"/></path>',
            f'<path d="{short}" fill="none" stroke="{AMBER}" stroke-width="22" stroke-linecap="round">'
            f'<animate attributeName="stroke-width" dur="6s" values="14;22;22" keyTimes="0;0.7;1"/></path>']
    for i in range(4):
        body.append(f'<circle cx="110" cy="260" r="9" fill="{LIGHT}" stroke="{BG}" stroke-width="2">'
                    f'<animateMotion dur="2.6s" begin="{i * 0.65}s" repeatCount="indefinite" path="M0 0C140 -170 340 -170 480 0"/></circle>')
    for i in range(2):
        body.append(f'<circle cx="110" cy="260" r="9" fill="{LIGHT}" stroke="{BG}" stroke-width="2" opacity="0.7">'
                    f'<animateMotion dur="5.2s" begin="{i * 2.6}s" repeatCount="indefinite" path="M0 0C90 260 390 260 480 0"/></circle>')
    body.append(f'<circle cx="110" cy="260" r="52" fill="{TEAL}"/><circle cx="590" cy="260" r="52" fill="{CORAL}"/>')
    return svg(w, h, "".join(body), "لانه و غذا با دو مسیر؛ روی مسیر کوتاه‌تر مورچه‌ی بیشتر و فرومون پررنگ‌تر")


def ant_trail_banner():
    """A thin decorative trail used under section titles: dots marching along a line."""
    w = 1664
    body = [f'<path d="M0 10H{w}" stroke="{GRID}" stroke-width="2" stroke-dasharray="2 14" stroke-linecap="round"/>']
    for i in range(5):
        body.append(f'<circle cx="0" cy="10" r="5" fill="{AMBER}"><animateMotion dur="9s" begin="{i * 1.8}s" repeatCount="indefinite" path="M0 0H{w}"/></circle>')
    return svg(w, 20, "".join(body), "")


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    meta = {}
    s, meta["cover_cost"] = cover()
    files = {"cover": s, "problem": problem_slide()}
    s, meta["evolution_costs"], meta["evolution_geom"] = evolution()
    files["evolution"] = s
    files["thumbs"] = thumbs()
    s, meta["backtrack_pos"], meta["backtrack_c"] = backtrack()
    files["backtrack"] = s
    s, meta["mmas_lengths"] = mmas_paths()
    files["mmas"] = s
    s, meta["update_geom"] = update_bars()
    files["update"] = s
    files["choice"] = choice()
    files["prob"] = prob_bars()
    files["cycle"] = cycle()
    files["idea"] = idea()
    files["trail"] = ant_trail_banner()
    for k, v in files.items():
        with open(os.path.join(out, k + ".svg"), "w", encoding="utf-8") as f:
            f.write(v)
        print(f"{k:10s} {len(v.encode()) / 1024:6.1f} KB")
    print(meta)
