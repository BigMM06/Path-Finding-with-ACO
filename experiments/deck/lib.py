"""Building blocks for the slide deck: text helpers, live colony embeds, SVG charts.

Text rules
  * Latin runs inside Persian text are written as ⟨...⟩ and become a Unicode
    left-to-right isolate (U+2066 ... U+2069), so "α = 0.5" or "Main.py" never
    reorders the Persian sentence around it. Slides keep these characters
    (inline `direction` styles would be dropped).
  * Counts in Persian prose use Persian digits (fd()); parameter values and code
    stay Latin inside an isolate.
"""
import csv
import html
import json
import math
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)

BG, BG2, CARD, LINE = "#F7F2EA", "#EFE8DD", "#FFFCF7", "#DDD1C0"
INK, SOFT, MUTED = "#2A2018", "#4F4335", "#7A6B5A"
AMBER, GLOW, TEAL, VIOLET, CORAL = "#B0611B", "#A3520E", "#00897D", "#6E4FC0", "#BF3B37"
CELL, WALL, GRIDC = "#EFE6D8", "#7D6A55", "#DCCFBD"

PROBS = json.load(open(os.path.join(EXP, "results", "snapshots", "problems.json")))
SEEDS = json.load(open(os.path.join(HERE, "seeds.json")))
NAMES = {
    "open_10x10": "جدول خالی ۱۰×۱۰",
    "wall_gap_15x15": "دیوار با یک شکاف ۱۵×۱۵",
    "u_trap_20x20": "تله‌ی ⟨U⟩ شکل ۲۰×۲۰",
    "random_20x20": "موانع تصادفی ۲۰×۲۰",
    "maze_15x15": "هزارتوی ۱۵×۱۵",
    "random_30x30": "موانع تصادفی ۳۰×۳۰",
}
MAIN = dict(alpha=1, beta=2, rho=0.5, Q=100, ants=10, iters=50)
TUNED = dict(alpha=0.5, beta=3, rho=0.1, Q=10, ants=40, iters=50)

LRI, PDI = "⁦", "⁩"
FA_DIGITS = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def fa(s):
    return re.sub(r"⟨(.*?)⟩", lambda m: LRI + m.group(1) + PDI, s)


def fd(x):
    """Number in Persian digits (for Persian prose)."""
    if isinstance(x, float):
        x = f"{x:.1f}".rstrip("0").rstrip(".")
    return str(x).translate(FA_DIGITS)


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


# ------------------------------------------------------------------ page parts
def trail():
    dots = "".join(
        f'<circle cx="1664" cy="10" r="5" fill="{AMBER}"><animateMotion dur="10s"'
        f'{f" begin={chr(34)}{b}s{chr(34)}" if b else ""} repeatCount="indefinite" path="M0 0H-1664"/></circle>'
        for b in (0, 3.3, 6.6))
    return (f'<svg class="trail" width="1664" height="20" viewBox="0 0 1664 20"><path d="M0 10H1664" stroke="{LINE}" '
            f'stroke-width="2" stroke-dasharray="2 14" stroke-linecap="round"/>{dots}</svg>')


def head(eyebrow, title):
    return (f'<div class="head">\n<p class="eyebrow rise" style="--i:0">{eyebrow}</p>\n'
            f'<h2 class="title rise" style="--i:1">{title}</h2>\n{trail()}\n</div>')


def code(lines, focus=(), size=26, cls="rise", i=2, extra=""):
    """A code block: one <p>, lines joined with <br>, indentation as no-break spaces.
    Lines whose index is in `focus` are highlighted."""
    out = []
    for k, ln in enumerate(lines):
        stripped = ln.lstrip(" ")
        ind = "&#160;" * (len(ln) - len(stripped))
        t = html.escape(stripped, quote=False)
        # "#" + ‎ keeps the comment sign on the left of a Persian comment
        if "#" in t and not t.startswith("#"):
            a, b = t.split("#", 1)
            t = f'{a}<span style="color:{MUTED}">#‎{b}</span>'
        elif t.startswith("#"):
            t = f'<span style="color:{MUTED}">#‎{t[1:]}</span>'
        if k in focus:
            t = f'<span style="color:{GLOW}">{t}</span>'
        out.append(ind + t)
    return (f'<p class="code {cls}" style="--i:{i}; font-size:{size}px;{extra}">' + "<br>".join(out) + "</p>")


def legend(items, i=0):
    """items: list of (color, text, kind) kind in line|dot|bar|ring|band"""
    parts = []
    for color, text, kind in items:
        if kind == "line":
            sw = f'<div style="width:34px; height:6px; border-radius:3px; background:{color}"></div>'
        elif kind == "bar":
            sw = f'<div style="width:22px; height:22px; border-radius:4px; background:{color}; opacity:.55"></div>'
        elif kind == "ring":
            sw = f'<div style="width:16px; height:16px; border-radius:50%; border:4px solid {color}"></div>'
        elif kind == "band":
            sw = f'<div style="width:22px; height:30px; border-radius:4px; background:{color}"></div>'
        else:
            sw = f'<div style="width:20px; height:20px; border-radius:50%; background:{color}"></div>'
        parts.append(f'<div class="row" style="gap:12px; align-items:center">{sw}<p class="small" style="color:var(--soft)">{text}</p></div>')
    return f'<div class="row fade" style="--i:{i}; gap:34px; flex-wrap:wrap; align-items:center">' + "".join(parts) + "</div>"


# ------------------------------------------------------------------ live colony embed
def _core_min():
    src = open(os.path.join(EXP, "lab", "aco_core.js"), encoding="utf-8").read()
    src = re.sub(r"^\s*//.*$", "", src, flags=re.M)
    src = re.sub(r"if \(typeof module.*$", "", src, flags=re.M)
    src = "\n".join(l.strip() for l in src.splitlines() if l.strip())
    return src


CORE = _core_min()

EMBED_JS = r"""
var D=__DATA__;var FA="۰۱۲۳۴۵۶۷۸۹";function fa(s){return String(s).replace(/\d/g,function(d){return FA[d];});}
var P={rows:D.R,cols:D.C,start:D.s,dest:D.d,walls:[]};
for(var i=0;i<D.R*D.C;i++){if((parseInt(D.w[i>>2],16)>>(3-(i&3)))&1)P.walls.push([(i/D.C)|0,i%D.C]);}
var pb=acoProblem(P),opt=acoBfs(pb),S=D.sets,k=0,col,cur;
var cv=document.getElementById("c"),g=cv.getContext("2d"),h=document.getElementById("h"),f=document.getElementById("f");
var cs=D.cs,W=cs*D.C,H=cs*D.R;cv.width=W*2;cv.height=H*2;cv.style.width=W+"px";cv.style.height=H+"px";g.scale(2,2);
function px(q){return [(q%D.C+0.5)*cs,(((q/D.C)|0)+0.5)*cs];}
function line(p,c,w,a){if(!p||p.length<2)return;g.globalAlpha=a;g.strokeStyle=c;g.lineWidth=w;g.lineJoin="round";g.lineCap="round";g.beginPath();for(var j=0;j<p.length;j++){var x=px(p[j]);j?g.lineTo(x[0],x[1]):g.moveTo(x[0],x[1]);}g.stroke();g.globalAlpha=1;}
function draw(){g.fillStyle="#EFE6D8";g.fillRect(0,0,W,H);var ph=col.cellPher(),lo=1e300,hi=0;
for(var i=0;i<ph.length;i++){if(pb.g[i])continue;var v=ph[i];if(v>0&&v<lo)lo=v;if(v>hi)hi=v;}
var sp=Math.max(Math.log(hi/lo),Math.log(100));
for(var i=0;i<ph.length;i++){var x=(i%D.C)*cs,y=((i/D.C)|0)*cs;if(pb.g[i]){g.fillStyle="#7D6A55";g.fillRect(x,y,cs,cs);continue;}
var t=(hi>lo&&ph[i]>0)?Math.max(0,Math.min(1,Math.log(ph[i]/lo)/sp)):0;if(t>0.02){g.globalAlpha=Math.pow(t,1.6)*0.95;g.fillStyle="#E8862A";g.fillRect(x+0.5,y+0.5,cs-1,cs-1);g.globalAlpha=1;}}
g.strokeStyle="#DCCFBD";g.lineWidth=1;g.beginPath();for(var a=1;a<D.C;a++){g.moveTo(a*cs,0);g.lineTo(a*cs,H);}for(var b=1;b<D.R;b++){g.moveTo(0,b*cs);g.lineTo(W,b*cs);}g.stroke();
for(var j=0;j<Math.min(10,col.paths.length);j++)line(col.paths[j].path,"#6E4FC0",Math.max(1.5,cs*0.12),0.6);
line(col.best,"#2A2018",Math.max(2.5,cs*0.26),0.95);
g.strokeStyle="#BF3B37";g.lineWidth=Math.max(2,cs*0.13);for(var j=0;j<Math.min(30,col.fails.length);j++){var x=px(col.fails[j]),r=cs*0.3;g.beginPath();g.moveTo(x[0]-r,x[1]-r);g.lineTo(x[0]+r,x[1]+r);g.moveTo(x[0]+r,x[1]-r);g.lineTo(x[0]-r,x[1]+r);g.stroke();}
[[pb.s,"#00897D"],[pb.d,"#BF3B37"]].forEach(function(e){var x=px(e[0]);g.fillStyle=e[1];g.beginPath();g.arc(x[0],x[1],Math.max(5,cs*0.38),0,7);g.fill();g.strokeStyle="#F7F2EA";g.lineWidth=2;g.stroke();});
var best=col.bestLen<1e9?fa(col.bestLen):"—";var ok=col.it?fa(col.paths.length):"—";
f.innerHTML='<div>بهترین طول: <b>'+best+'</b> · بهینه: <b>'+fa(opt)+'</b></div><div class="s">تکرار '+fa(col.it)+' · موفق: <b>'+ok+'</b> از '+fa(cur.o.ants)+'</div>';}
function next(){cur=S[k%S.length];k++;col=new Colony(pb,cur.o,cur.seed);h.innerHTML=cur.h;draw();setTimeout(tick,600);}
function tick(){col.iterate();draw();if(col.it<cur.o.iters)setTimeout(tick,D.ms);else setTimeout(next,D.hold);}
next();
"""


def _bitmap(P):
    R, C = P["rows"], P["cols"]
    bits = [0] * (R * C)
    for r, c in P["walls"]:
        bits[r * C + c] = 1
    bits += [0] * (-len(bits) % 4)
    return "".join("%x" % (bits[i] * 8 + bits[i + 1] * 4 + bits[i + 2] * 2 + bits[i + 3]) for i in range(0, len(bits), 4))


def param_line(o, keys=("alpha", "beta", "rho", "Q", "ants")):
    sym = {"alpha": "α", "beta": "β", "rho": "ρ", "Q": "Q", "ants": "ants"}
    parts = []
    for k in keys:
        if k == "ants":
            continue
        parts.append(f"{sym[k]}={num(o[k])}")
    return " · ".join(parts)


def live_set(prob, key, o, title, sub=None):
    seed = SEEDS[f"{prob}|{key}"]["seed"]
    sub = sub if sub is not None else f'<bdi dir="ltr">{param_line(o)}</bdi> · {fd(o["ants"])} مورچه'
    return {"o": {k: o[k] for k in ("alpha", "beta", "rho", "Q", "ants", "iters")}, "seed": seed,
            "h": f'<div class="t">{title}</div><div class="s">{sub}</div>'}


def embed(left, top, width, prob, sets, cell, ms=110, hold=2600, title_px=30):
    P = PROBS[prob]
    data = {"R": P["rows"], "C": P["cols"], "s": P["start"], "d": P["dest"], "w": _bitmap(P), "cs": cell,
            "ms": ms, "hold": hold, "sets": sets}
    canvas = cell * max(P["rows"], P["cols"])
    height = 92 + canvas + 86
    css = ("*{margin:0;box-sizing:border-box}html,body{background:#F7F2EA;color:#2A2018;overflow:hidden;"
           "font-family:Tahoma,'Segoe UI',Arial,sans-serif}body{display:flex;flex-direction:column;align-items:center;gap:8px;direction:rtl}"
           f"#h{{height:84px;text-align:center}}#h .t{{font-size:{title_px}px;font-weight:bold;line-height:1.35}}"
           "#h .s,#f .s{font-size:24px;color:#4F4335;line-height:1.4}"
           "#f{font-size:24px;text-align:center;line-height:1.45}#f b{color:#A3520E}canvas{border-radius:8px;display:block}")
    js = CORE + "\n" + EMBED_JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    body = (f'<style>{css}</style><div id="h"></div><canvas id="c"></canvas><div id="f"></div><script>{js}</script>')
    assert "</script" not in js
    size = len(body.encode())
    assert size < 16000, f"embed too big: {size}"
    return (f'<x-embed style="position:absolute; left:{left}px; top:{top}px; width:{width}px; height:{height}px">'
            f'{body}</x-embed>'), height


# ------------------------------------------------------------------ data
def load_runs():
    rows = list(csv.DictReader(open(os.path.join(EXP, "results", "runs.csv"), encoding="utf-8")))
    agg = defaultdict(list)
    for r in rows:
        agg[(r["problem"], r["sweep"], float(r["value"]))].append(r)
    out = {}
    for k, v in agg.items():
        f = [x for x in v if x["found"] == "1"]
        out[k] = {
            "gap": sum(float(x["gap_pct"]) for x in f) / len(f) if f else None,
            "found": 100 * len(f) / len(v),
            "succ": sum(float(x["ant_success_pct"]) for x in v) / len(v),
            "opt": 100 * sum(x["optimal"] == "1" for x in v) / len(v),
        }
    return out


RUNS = load_runs()
SWEEP_VALUES = {
    "alpha": [0.0, 0.5, 1.0, 2.0, 3.0, 5.0], "beta": [0.0, 1.0, 2.0, 3.0, 5.0],
    "evaporation_rate": [0.1, 0.3, 0.5, 0.7, 0.9], "Q": [1.0, 10.0, 100.0, 1000.0],
    "ants": [5.0, 10.0, 20.0, 40.0], "iterations": [10.0, 25.0, 50.0, 100.0],
}
DEFAULTS = {"alpha": 1.0, "beta": 2.0, "evaporation_rate": 0.5, "Q": 100.0, "ants": 10.0, "iterations": 50.0}


def xlabel(v):
    return str(int(v)) if float(v).is_integer() else num(float(v))


# ------------------------------------------------------------------ charts
def _draw_on(d, color, width, L, t0, t1, total):
    k0, k1 = round(t0 / total, 3), round(t1 / total, 3)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" '
            f'stroke-dasharray="{L}" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" dur="{total}s" '
            f'values="{L};{L};0;0" keyTimes="0;{k0};{k1};1"/></path>')


def _fade(t0, total):
    k = round(t0 / total, 3)
    return f'<animate attributeName="opacity" dur="{total}s" values="0;0;1;1" keyTimes="0;{k};{min(0.999, k + 0.08)};1"/>'


def mini_chart(prob, sweep, W=300, H=170, delay=0.0, ymax=None, label=""):
    """gap % (amber line), ants reached % (teal line), runs that found a path % (violet bars).
    Returns (svg, ymax, xs, xpos)."""
    xs = SWEEP_VALUES[sweep]
    st = [RUNS[(prob, sweep, v)] for v in xs]
    gaps = [s["gap"] for s in st]
    if ymax is None:
        top = max([g for g in gaps if g is not None] + [100])
        ymax = 100 if top <= 100 else 50 * math.ceil(top / 50)
    n = len(xs)
    xpos = [W * (i + 0.5) / n for i in range(n)]
    Y = lambda v: H - H * min(v, ymax) / ymax
    T = 3.2 + delay
    body = []
    di = xs.index(DEFAULTS[sweep])
    body.append(f'<rect x="{xpos[di] - W / n / 2 + 4:.0f}" y="0" width="{W / n - 8:.0f}" height="{H}" rx="6" fill="#2A2018" opacity="0.07"/>')
    for k in range(3):
        y = H - H * k / 2
        body.append(f'<path d="M0 {y:.0f}H{W}" stroke="{LINE}" stroke-width="{3 if k == 0 else 1.5}"/>')
    bw = min(34, W / n * 0.42)
    for i, s in enumerate(st):
        hgt = H * s["found"] / ymax
        body.append(f'<rect x="{xpos[i] - bw / 2:.0f}" y="{H - hgt:.0f}" width="{bw:.0f}" height="{hgt:.0f}" rx="4" fill="{VIOLET}" opacity="0.3">'
                    f'{_fade(delay + 0.2 + 0.08 * i, T)}</rect>')
    for color, vals, t0 in ((TEAL, [s["succ"] for s in st], 0.6), (AMBER, gaps, 1.0)):
        pts = [(xpos[i], Y(v)) for i, v in enumerate(vals) if v is not None]
        if len(pts) >= 2:
            L = int(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))) + 2
            d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
            body.append(_draw_on(d, color, 4, L, delay + t0, delay + t0 + 1.3, T))
        for x, y in pts:
            body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6.5" fill="{color}" stroke="{BG}" stroke-width="2">{_fade(delay + t0 + 1.1, T)}</circle>')
    for i, g in enumerate(gaps):
        if g is None:
            body.append(f'<circle cx="{xpos[i]:.0f}" cy="10" r="7" fill="none" stroke="{CORAL}" stroke-width="3.5">{_fade(delay + 2.0, T)}</circle>')
    svg = f'<svg aria-label="{label}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>"
    return svg, ymax, xs, xpos


def multi_line_chart(sweep, problems, colors, W=620, H=330, ymax=None, label="", delay=0.0):
    xs = SWEEP_VALUES[sweep]
    n = len(xs)
    xpos = [W * (i + 0.5) / n for i in range(n)]
    series = {p: [RUNS[(p, sweep, v)]["gap"] for v in xs] for p in problems}
    if ymax is None:
        top = max([g for s in series.values() for g in s if g is not None] + [100])
        ymax = 50 * math.ceil(top / 50)
    Y = lambda v: H - H * min(v, ymax) / ymax
    T = 3.6 + delay
    di = xs.index(DEFAULTS[sweep])
    body = [f'<rect x="{xpos[di] - W / n / 2 + 4:.0f}" y="0" width="{W / n - 8:.0f}" height="{H}" rx="6" fill="#2A2018" opacity="0.07"/>']
    steps = int(ymax // 50)
    for k in range(steps + 1):
        y = H - H * k / steps
        body.append(f'<path d="M0 {y:.0f}H{W}" stroke="{LINE}" stroke-width="{3 if k == 0 else 1.5}"/>')
    for s, p in enumerate(problems):
        pts = [(xpos[i], Y(v)) for i, v in enumerate(series[p]) if v is not None]
        t0 = delay + 0.4 + 0.3 * s
        if len(pts) >= 2:
            L = int(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))) + 2
            body.append(_draw_on("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts), colors[s], 4.5, L, t0, t0 + 1.4, T))
        for x, y in pts:
            body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{colors[s]}" stroke="{BG}" stroke-width="2">{_fade(t0 + 1.2, T)}</circle>')
    svg = f'<svg aria-label="{label}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>"
    return svg, ymax, xs, xpos, steps


def chart_block(svg, W, H, xs, xpos, ymax, steps=2, xtitle="", pad_left=84):
    """Host div with the svg and Latin axis labels (pinned <p>s)."""
    labels = []
    for x, v in zip(xpos, xs):
        labels.append(f'<p class="lbl" style="left:{pad_left + x - 50:.0f}px; top:{H + 8}px; width:100px; font-size:24px; color:var(--ink)">{xlabel(v)}</p>')
    for k in range(steps + 1):
        val = int(ymax * k / steps)
        labels.append(f'<p class="lbl" style="left:0px; top:{H - H * k / steps - 16:.0f}px; width:{pad_left - 8}px; text-align:right; font-size:24px">{LRI}{val}%{PDI}</p>')
    inner = (f'<div style="position:relative; width:{W + pad_left}px; height:{H + 44}px; direction:ltr">'
             f'<div style="position:absolute; left:{pad_left}px; top:0px; width:{W}px; height:{H}px">{svg}</div>'
             + "".join(labels) + "</div>")
    return inner


def grid_svg(prob, cell, path=None, label="", anim=True):
    P = PROBS[prob]
    R, C = P["rows"], P["cols"]
    W, H = C * cell, R * cell
    walls = P["walls"]
    rows = defaultdict(list)
    for r, c in walls:
        rows[r].append(c)
    d = []
    for r, cs in rows.items():
        cs.sort()
        s = p = cs[0]
        for c in cs[1:] + [None]:
            if c is not None and c == p + 1:
                p = c
                continue
            d.append(f"M{s * cell} {r * cell}h{(p - s + 1) * cell}v{cell}h-{(p - s + 1) * cell}z")
            if c is not None:
                s = p = c
    body = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="6" fill="{CELL}"/>']
    if d:
        body.append(f'<path d="{"".join(d)}" fill="{WALL}"/>')
    if path:
        pts = [((c + 0.5) * cell, (r + 0.5) * cell) for r, c in path]
        keep = [pts[0]]
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = keep[-1], pts[i], pts[i + 1]
            if (x1 - x0) * (y2 - y1) != (y1 - y0) * (x2 - x1):
                keep.append(pts[i])
        keep.append(pts[-1])
        L = int(sum(math.dist(keep[i], keep[i + 1]) for i in range(len(keep) - 1))) + 2
        dd = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in keep)
        if anim:
            body.append(_draw_on(dd, GLOW, max(3, cell * 0.28), L, 0.6, 2.2, 3.0))
        else:
            body.append(f'<path d="{dd}" fill="none" stroke="{GLOW}" stroke-width="{max(3, cell * 0.28):.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    for (r, c), col in ((P["start"], TEAL), (P["dest"], CORAL)):
        body.append(f'<circle cx="{(c + 0.5) * cell:.0f}" cy="{(r + 0.5) * cell:.0f}" r="{max(5, cell * 0.42):.0f}" fill="{col}" stroke="{BG}" stroke-width="2"/>')
    return f'<svg aria-label="{label}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>"


def bfs_path(prob):
    P = PROBS[prob]
    R, C = P["rows"], P["cols"]
    wall = {tuple(w) for w in P["walls"]}
    s, d = tuple(P["start"]), tuple(P["dest"])
    prev = {s: None}
    q = [s]
    for cur in q:
        if cur == d:
            break
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx = (cur[0] + dr, cur[1] + dc)
            if 0 <= nx[0] < R and 0 <= nx[1] < C and nx not in wall and nx not in prev:
                prev[nx] = cur
                q.append(nx)
    path, cur = [], d
    while cur is not None:
        path.append(cur)
        cur = prev.get(cur)
    return path[::-1]


# ------------------------------------------------------------------ wide-range study (two hard problems)
def load_wide():
    path = os.path.join(EXP, "results", "wide.csv")
    if not os.path.exists(path):
        return {}, {}
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    agg, vals = defaultdict(list), defaultdict(set)
    for r in rows:
        agg[(r["problem"], r["sweep"], float(r["value"]))].append(r)
        vals[r["sweep"]].add(float(r["value"]))
    out = {}
    for k, v in agg.items():
        f = [x for x in v if x["found"] == "1"]
        out[k] = {"gap": sum(float(x["gap_pct"]) for x in f) / len(f) if f else None,
                  "found": 100 * len(f) / len(v),
                  "succ": sum(float(x["ant_success_pct"]) for x in v) / len(v),
                  "opt": 100 * sum(x["optimal"] == "1" for x in v) / len(v),
                  "sec": sorted(float(x["seconds"]) for x in v)[len(v) // 2]}
    return out, {k: sorted(s) for k, s in vals.items()}


WIDE, WIDE_VALUES = load_wide()


def wide_chart(prob, sweep, W=460, H=130, delay=0.0, label=""):
    """Same encoding as mini_chart, for the wide-range study."""
    xs = WIDE_VALUES[sweep]
    st = [WIDE[(prob, sweep, v)] for v in xs]
    gaps = [s["gap"] for s in st]
    top = max([g for g in gaps if g is not None] + [100])
    ymax = 100 if top <= 100 else 50 * math.ceil(top / 50)
    n = len(xs)
    xpos = [W * (i + 0.5) / n for i in range(n)]
    Y = lambda v: H - H * min(v, ymax) / ymax
    T = 3.2 + delay
    di = xs.index(DEFAULTS[sweep])
    body = [f'<rect x="{xpos[di] - W / n / 2 + 3:.0f}" y="0" width="{W / n - 6:.0f}" height="{H}" rx="6" fill="{INK}" opacity="0.07"/>']
    for k in range(3):
        y = H - H * k / 2
        body.append(f'<path d="M0 {y:.0f}H{W}" stroke="{LINE}" stroke-width="{3 if k == 0 else 1.5}"/>')
    bw = min(30, W / n * 0.42)
    for i, s in enumerate(st):
        hgt = H * s["found"] / ymax
        body.append(f'<rect x="{xpos[i] - bw / 2:.0f}" y="{H - hgt:.0f}" width="{bw:.0f}" height="{hgt:.0f}" rx="4" fill="{VIOLET}" opacity="0.3">'
                    f'{_fade(delay + 0.2 + 0.06 * i, T)}</rect>')
    for color, vals, t0 in ((TEAL, [s["succ"] for s in st], 0.6), (AMBER, gaps, 1.0)):
        pts = [(xpos[i], Y(v)) for i, v in enumerate(vals) if v is not None]
        if len(pts) >= 2:
            L = int(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))) + 2
            body.append(_draw_on("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts), color, 4, L, delay + t0, delay + t0 + 1.3, T))
        for x, y in pts:
            body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{color}" stroke="{BG}" stroke-width="2">{_fade(delay + t0 + 1.1, T)}</circle>')
    for i, g in enumerate(gaps):
        if g is None:
            body.append(f'<circle cx="{xpos[i]:.0f}" cy="10" r="7" fill="none" stroke="{CORAL}" stroke-width="3.5">{_fade(delay + 2.0, T)}</circle>')
    svg = f'<svg aria-label="{label}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(body) + "</svg>"
    return svg, ymax, xs, xpos
