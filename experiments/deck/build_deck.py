"""Write every slide of the presentation (original algorithm) into <out>/project/.

    python experiments/deck/build_deck.py <out_dir>
"""
import json
import re
import os
import sys

from lib import (WIDE, wide_chart, AMBER, BG, CARD, CORAL, GLOW, INK, LINE, MAIN, MUTED, NAMES, PDI, LRI, PROBS, RUNS, SEEDS,
                 SOFT, TEAL, TUNED, VIOLET, WALL, CELL, bfs_path, chart_block, code, embed, fa, fd, grid_svg, head,
                 legend, live_set, mini_chart, multi_line_chart, num)

OUT = sys.argv[1] if len(sys.argv) > 1 else "deck_out"
LAB_URL = "https://claude.ai/artifact/6uhbMin58Hf7YHgUjSkJsz"
SLIDES = []
TOP = 112 + 157 + 36  # y where the body starts under a standard heading


def add(sid, body, notes, cls=""):
    SLIDES.append((sid, body, notes, cls))


def lbl(x, y, w, text, size=26, color="var(--soft)", align="center", extra=""):
    return (f'<p class="lbl{extra}" style="left:{x}px; top:{y}px; width:{w}px; font-size:{size}px; '
            f'color:{color}; text-align:{align}">{text}</p>')


# ====================================================================== 1 cover
cov, cov_h = embed(128, (1080 - (92 + 440 + 86)) // 2, 600, "u_trap_20x20",
                   [live_set("u_trap_20x20", "main", MAIN, "تنظیم <bdi>Main.py</bdi>"),
                    live_set("u_trap_20x20", "tuned", TUNED, "تنظیم پیشنهادی")], cell=22, ms=100, hold=2400)
LOGO = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arak_logo.svg"), encoding="utf-8").read()
TEAM = ["امید نوری", "مهرداد میلادی", "مهدی مرادی‌جوکار", "عرشیا اصفهانی خالقی"]
PROF = "مجید سپهوند"


def logo(size, color="var(--ink)"):
    return (f'<div role="img" aria-label="نشان دانشگاه اراک" style="width:{size}px; height:{size}px; color:{color}; '
            f'flex:none">{LOGO.replace("<svg ", '<svg width="100%" height="100%" ', 1)}</div>')


add("cover", f"""{cov}
<div class="col" style="width:930px; align-self:flex-end; gap:28px; margin-top:84px">
<div class="row rise" style="--i:0; gap:22px; align-items:center; align-self:flex-end">{logo(104)}<div class="col" style="gap:4px"><p class="eyebrow">دانشگاه اراک</p><p class="small">پروژه‌ی پایانی</p></div></div>
<h1 class="rise" style="--i:1; font-family:var(--head); font-weight:400; font-size:104px; line-height:1.15">مسیریابی با<br>کلونی مورچه‌ها</h1>
<p class="lead rise" style="--i:2">پیاده‌سازی الگوریتم ⟨ACO⟩ در پایتون، آزمون روی شش مسئله و بررسی اثر هر پارامتر</p>
<div class="col rise" style="--i:3; gap:8px"><p class="small">ارائه‌دهندگان</p><p class="txt" style="font-size:30px; color:var(--ink)">{" · ".join(TEAM)}</p></div>
<p class="chip teal rise" style="--i:4; align-self:flex-end">استاد: {PROF}</p>
<p class="small fade" style="--i:5">در کادر کنار، الگوریتم پروژه به‌صورت زنده اجرا می‌شود؛ خانه‌های نارنجی میزان فرومون و خط تیره بهترین مسیر یافته‌شده را نشان می‌دهند.</p>
</div>""",
    "سلام. ما امید نوری، مهرداد میلادی، مهدی مرادی‌جوکار و عرشیا اصفهانی خالقی هستیم. موضوع ما پیدا کردن کوتاه‌ترین مسیر در یک جدول با الگوریتم کلونی مورچه‌هاست. چیزی که کنار اسلاید می‌بینید یک تصویر نیست؛ خود الگوریتم پروژه است که همین الان در صفحه اجرا می‌شود. اول با تنظیمات فایل Main.py و بعد با تنظیم بهتری که در آزمایش‌ها پیدا کردیم. خانه‌های نارنجی فرومون است و خط تیره بهترین مسیری که تا آن لحظه پیدا شده.")

# ====================================================================== 2 problem
thumbs = []
for i, p in enumerate(PROBS):
    P = PROBS[p]
    cell = 220 // max(P["rows"], P["cols"])
    thumbs.append(
        f'<div class="col pop" style="--i:{2 + i}; gap:12px; align-items:center; width:240px">'
        f'<div style="width:{cell * P["cols"]}px; height:{cell * P["rows"]}px">{grid_svg(p, cell, bfs_path(p), "مسئله‌ی " + NAMES[p])}</div>'
        f'<p class="txt" style="font-size:26px; text-align:center; color:var(--ink)">{NAMES[p]}</p>'
        f'<p class="small" style="text-align:center">کوتاه‌ترین مسیر: {fd(P["optimum"])} قدم</p></div>')
add("problem", f"""{head("مسئله", "کوتاه‌ترین مسیر در جدولی که دیوار دارد")}
<div class="row" style="gap:48px">
<p class="lead rise grow" style="--i:2">هدف، رسیدن از خانه‌ی <b style="color:var(--teal)">شروع</b> به خانه‌ی <b style="color:var(--coral)">مقصد</b> با کمترین تعداد قدم است. در هر قدم فقط می‌توان به یکی از چهار خانه‌ی مجاور (بالا، پایین، چپ یا راست) رفت، هزینه‌ی هر قدم ۱ است و عبور از خانه‌های دیوار ممکن نیست.</p>
</div>
<div class="row" style="gap:36px; justify-content:space-between; align-items:flex-start">{"".join(thumbs)}</div>
<p class="small fade" style="--i:9">شش مسئله‌ی آزمون. خط نارنجی کوتاه‌ترین مسیر واقعی است که با جست‌وجوی سطح‌اول ⟨(BFS)⟩ به دست آمده و معیار مقایسه‌ی نتایج الگوریتم است.</p>""",
    "مسئله ساده است: یک جدول داریم با چند دیوار، یک خانه‌ی شروع و یک مقصد. فقط به چهار همسایه می‌شود رفت و می‌خواهیم کوتاه‌ترین مسیر را پیدا کنیم. شش مسئله‌ی آزمون ساختیم: جدول خالی، دیواری با یک شکاف در سمت اشتباه، یک تله‌ی U شکل که مورچه‌ها را به داخل خودش می‌کشد، دو جدول با موانع تصادفی و یک هزارتو. برای هر کدام جواب دقیق را با BFS حساب کردیم تا بفهمیم الگوریتم چقدر به جواب درست نزدیک می‌شود.")

# ====================================================================== 3 idea
idea_svg = f"""<svg aria-label="لانه و غذا با دو مسیر؛ مسیر کوتاه به مرور پررنگ‌تر می‌شود" width="760" height="460" viewBox="0 0 760 460">
<path d="M90 230C200 60 560 60 670 230" fill="none" stroke="{AMBER}" stroke-width="30" stroke-linecap="round" opacity="0.85"><animate attributeName="stroke-width" dur="9s" values="4;30;30" keyTimes="0;0.7;1" repeatCount="indefinite"/></path>
<path d="M90 230C130 470 630 470 670 230" fill="none" stroke="{AMBER}" stroke-width="5" stroke-linecap="round" opacity="0.6"><animate attributeName="stroke-width" dur="9s" values="4;9;5" keyTimes="0;0.25;1" repeatCount="indefinite"/></path>
<path d="M90 230C200 60 560 60 670 230" fill="none" stroke="{LINE}" stroke-width="2" stroke-dasharray="3 14"/>
<path d="M90 230C130 470 630 470 670 230" fill="none" stroke="{LINE}" stroke-width="2" stroke-dasharray="3 14"/>
""" + "".join(
    f'<circle cx="90" cy="230" r="9" fill="{INK}"><animateMotion dur="{d}s" begin="{b}s" repeatCount="indefinite" path="{pth}"/></circle>'
    for d, b, pth in [(3, 0, "M0 0C110 -170 470 -170 580 0"), (3, 1, "M0 0C110 -170 470 -170 580 0"), (3, 2, "M0 0C110 -170 470 -170 580 0"),
                      (4.6, 0.5, "M0 0C40 240 540 240 580 0"), (4.6, 2.8, "M0 0C40 240 540 240 580 0")]) + f"""
<circle cx="90" cy="230" r="46" fill="{TEAL}" stroke="{BG}" stroke-width="4"/>
<circle cx="670" cy="230" r="46" fill="{CORAL}" stroke="{BG}" stroke-width="4"/>
</svg>"""
add("idea", f"""{head("ایده", "ارتباط مورچه‌ها از طریق فرومون")}
<div class="row" style="gap:70px; align-items:center">
<div class="col grow" style="gap:22px">
<div class="row slide" style="--i:2; gap:20px; align-items:center"><p class="chip teal">۱</p><p class="txt">هر مورچه در مسیری که طی می‌کند ماده‌ای شیمیایی به نام <b class="ink">فرومون</b> بر جای می‌گذارد.</p></div>
<div class="row slide" style="--i:3; gap:20px; align-items:center"><p class="chip">۲</p><p class="txt">مورچه‌های بعدی مسیری را که فرومون بیشتری دارد با احتمال بیشتری انتخاب می‌کنند.</p></div>
<div class="row slide" style="--i:4; gap:20px; align-items:center"><p class="chip violet">۳</p><p class="txt">مسیر کوتاه‌تر در زمان کمتری پیموده می‌شود؛ در نتیجه فرومون آن سریع‌تر افزایش می‌یابد و مسیرهای طولانی کم‌رنگ باقی می‌مانند.</p></div>
<div class="row slide" style="--i:5; gap:20px; align-items:center"><p class="chip coral">۴</p><p class="txt">فرومون به‌تدریج <b class="ink">تبخیر</b> می‌شود؛ بنابراین مسیری که استفاده نشود به‌مرور فراموش می‌شود.</p></div>
</div>
<div style="position:relative; width:760px; height:460px">{idea_svg}
{lbl(26, 290, 130, "لانه", 28, "var(--ink)", extra=" strong")}{lbl(605, 290, 130, "غذا", 28, "var(--ink)", extra=" strong")}
{lbl(280, 40, 200, "مسیر کوتاه", 26, "var(--glow)")}{lbl(280, 404, 200, "مسیر بلند", 26, "var(--muted)")}
</div></div>""",
    "ایده از رفتار مورچه‌های واقعی آمده. مورچه‌ها روی راهشان فرومون می‌گذارند و مورچه‌های بعدی بوی فرومون را دنبال می‌کنند. اگر دو راه به غذا باشد، مورچه‌هایی که از راه کوتاه می‌روند زودتر برمی‌گردند، پس فرومون آن راه سریع‌تر زیاد می‌شود و مورچه‌های بیشتری آن را انتخاب می‌کنند. تبخیر هم باعث می‌شود راه‌های بی‌استفاده کم‌کم فراموش شوند. در انیمیشن، راه بالا کوتاه‌تر است و به مرور پررنگ‌تر می‌شود.")

# ====================================================================== 4 cycle
def step(i, n, color, title, text):
    return (f'<div class="step pop" style="--i:{i}"><p class="big" style="font-size:84px; color:var(--{color})">{n}</p>'
            f'<h3 style="font-family:var(--head); font-weight:400; font-size:46px; line-height:1.25; color:var(--ink)">{title}</h3>'
            f'<p class="d" style="font-size:28px; line-height:1.55; color:var(--soft)">{text}</p></div>')
def arrow(i):
    return (f'<div class="col fade" style="--i:{i}; justify-content:center; width:70px">'
            f'<x-shape kind="arrow-left" style="width:70px; height:36px; background:var(--amber)"></x-shape></div>')
loop_svg = f"""<svg aria-label="بعد از مرحله‌ی سه، تکرار بعدی از مرحله‌ی یک شروع می‌شود" width="1664" height="150" viewBox="0 0 1664 150">
<path d="M240 10C240 120 300 130 832 130S1424 120 1424 10" fill="none" stroke="{LINE}" stroke-width="6" stroke-dasharray="4 14" stroke-linecap="round"/>
<path d="M1404 30L1424 6L1444 30" fill="none" stroke="{AMBER}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="240" cy="10" r="12" fill="{GLOW}" stroke="{BG}" stroke-width="3"><animateMotion dur="5s" repeatCount="indefinite" path="M0 0C0 110 60 120 592 120S1184 110 1184 0"/></circle>
</svg>"""
add("cycle", f"""{head("الگوریتم", "هر تکرار الگوریتم از سه مرحله تشکیل می‌شود")}
<div class="row" style="gap:18px; align-items:stretch">
{step(2, "۱", "teal", "ساخت مسیر", "هر مورچه از خانه‌ی شروع، گام‌به‌گام مسیری می‌سازد. به خانه‌ای که قبلاً دیده بازنمی‌گردد و اگر راهی برایش باقی نماند، از آن تکرار حذف می‌شود.")}
{arrow(3)}
{step(4, "۲", "coral", "تبخیر", "مقدار همه‌ی فرومون‌ها در ⟨(1 − ρ)⟩ ضرب می‌شود و اندکی کاهش می‌یابد.")}
{arrow(5)}
{step(6, "۳", "violet", "تقویت", "هر مورچه‌ای که به مقصد رسیده، به اندازه‌ی ⟨Q / L⟩ روی مسیر خود فرومون اضافه می‌کند. ⟨L⟩ طول مسیر است؛ پس مسیر کوتاه‌تر سهم بیشتری دریافت می‌کند.")}
</div>
<div class="fade" style="--i:8; position:relative; width:1664px; height:150px">{loop_svg}
{lbl(532, 70, 600, "تکرار بعدی، به تعداد ⟨iterations⟩", 30, "var(--glow)")}</div>""",
    "کل الگوریتم یک چرخه‌ی سه مرحله‌ای است. اول هر مورچه یک مسیر می‌سازد. مورچه حافظه دارد و به خانه‌ای که دیده برنمی‌گردد؛ اگر همه‌ی راه‌هایش بسته باشد از آن تکرار کنار گذاشته می‌شود. دوم، فرومون همه‌جا تبخیر می‌شود، یعنی در یک منهای رو ضرب می‌شود. سوم، هر مورچه‌ای که رسیده Q تقسیم بر طول مسیرش فرومون اضافه می‌کند، پس مسیر کوتاه‌تر سهم بیشتری می‌گیرد. بعد تکرار بعدی شروع می‌شود. در اسلایدهای بعد هر بخش را در کد می‌بینیم.")

# ====================================================================== 5-7 history, live double bridge, flowchart
from extra_slides import history, ants_live, flowchart  # noqa: E402
for _make in (history, ants_live, flowchart):
    add(*_make())

# ====================================================================== 5 files
def fcard(i, icon, color, name, desc):
    return (f'<div class="card pop" style="--i:{i}; flex:1"><x-icon name="{icon}" style="width:56px; height:56px; color:var(--{color})"></x-icon>'
            f'<p class="mono" style="font-family:var(--mono); font-size:30px; font-weight:600; color:var(--ink); direction:ltr; text-align:right">{name}</p>'
            f'<p class="d">{desc}</p></div>')
add("code", f"""{head("پیاده‌سازی", "ساختار کد: پنج فایل پایتون با وظایف مجزا")}
<div class="row" style="gap:24px; align-items:stretch">
{fcard(2, "Database", "teal", "Problem.py", "تعریف جدول، دیوارها، همسایه‌های مجاز و فاصله‌ی منهتن تا مقصد")}
{fcard(3, "Activity", "glow", "Ant.py", "تعریف مورچه: موقعیت فعلی، خانه‌های پیموده‌شده و طول مسیر")}
{fcard(4, "Settings", "amber", "ACO.py", "هسته‌ی الگوریتم: محاسبه‌ی احتمال، ساخت مسیر، تبخیر و تقویت فرومون")}
{fcard(5, "Play", "violet", "visualization.py", "نمایش گام‌به‌گام حرکت مورچه‌ها و فرومون، پرش به لحظه‌ی یافتن بهترین مسیر و گزارش آن")}
{fcard(6, "Code", "coral", "Main.py", "دریافت مشخصات جدول از کاربر، اجرای الگوریتم با ⟨α=1، β=2، ρ=0.5، Q=100⟩ و نمایش نتیجه")}
</div>
<div class="row" style="gap:24px">
<div class="card rise grow" style="--i:7"><p class="d"><b class="ink">⟨tests/⟩</b> · ۴۳ آزمون خودکار با ⟨pytest⟩</p></div>
<div class="card rise grow" style="--i:8"><p class="d"><b class="ink">⟨experiments/⟩</b> · مسئله‌های آزمون، اسکریپت‌های آزمایش و همه‌ی نمودارهای این ارائه</p></div>
<div class="card rise grow" style="--i:9"><p class="d"><b class="ink">آزمایشگاه زنده</b> · اجرای همین الگوریتم در مرورگر با امکان تغییر پارامترها</p></div>
</div>""",
    "کد در پنج فایل است. Problem محیط را تعریف می‌کند، Ant یک مورچه را، و ACO خود الگوریتم را. visualization اجرا را قدم‌به‌قدم نشان می‌دهد و Main ورودی را می‌گیرد و همه را اجرا می‌کند. کنار این‌ها آزمون‌های خودکار و پوشه‌ی آزمایش‌ها را داریم. در چهار اسلاید بعد کد هر بخش را می‌بینیم.")

# ====================================================================== 6 Problem.py
nb = f"""<svg aria-label="همسایه‌های مجاز یک خانه" width="520" height="470" viewBox="0 0 520 470">
<rect x="20" y="100" width="480" height="360" rx="10" fill="{CELL}"/>
<path d="M140 100V460M260 100V460M380 100V460M20 220H500M20 340H500" stroke="#DCCFBD" stroke-width="3"/>
<rect x="140" y="220" width="120" height="120" fill="{WALL}"/>
<path d="M200 160H105M200 160H295" stroke="{TEAL}" stroke-width="12" stroke-linecap="round"><animate attributeName="opacity" dur="4s" values="0;0;1;1" keyTimes="0;0.25;0.4;1" repeatCount="indefinite"/></path>
<path d="M88 160l26-16v32zM312 160l-26-16v32z" fill="{TEAL}"><animate attributeName="opacity" dur="4s" values="0;0;1;1" keyTimes="0;0.25;0.4;1" repeatCount="indefinite"/></path>
<path d="M180 30L220 70M220 30L180 70" stroke="{CORAL}" stroke-width="10" stroke-linecap="round"><animate attributeName="opacity" dur="4s" values="0;0;1;1" keyTimes="0;0.5;0.6;1" repeatCount="indefinite"/></path>
<path d="M180 260L220 300M220 260L180 300" stroke="{CORAL}" stroke-width="10" stroke-linecap="round"><animate attributeName="opacity" dur="4s" values="0;0;1;1" keyTimes="0;0.6;0.7;1" repeatCount="indefinite"/></path>
<circle cx="200" cy="160" r="30" fill="{GLOW}" stroke="{BG}" stroke-width="4"/>
<circle cx="440" cy="400" r="26" fill="{CORAL}" stroke="{BG}" stroke-width="4"/>
</svg>"""
add("problem_py", f"""{head("کد · ⟨Problem.py⟩", "جدول، دیوارها و همسایه‌های مجاز")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:18px; width:520px">
<div style="position:relative; width:520px; height:470px">{nb}
{lbl(240, 26, 190, "بیرون جدول", 24, "var(--soft)", "right")}{lbl(150, 345, 110, "دیوار", 24, "var(--ink)")}
{lbl(330, 466, 160, "مقصد", 24, "var(--soft)")}</div>
<p class="small rise" style="--i:4; color:var(--soft)">از خانه‌ی نارنجی فقط حرکت به چپ و راست مجاز است؛ خانه‌ی بالا خارج از جدول و خانه‌ی پایین دیوار است.</p>
</div>
<div class="col grow" style="gap:18px">
{code(["VALID_MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]",
       "# چهار حرکت مجاز: بالا، پایین، چپ، راست", "",
       "class Problem:",
       "    def __init__(self, row, column, start, dest):",
       "        # جدول صفر و یک: صفر خانه‌ی آزاد، یک دیوار",
       "        self.grid = np.zeros((row, column), int)", "",
       "    def valid_neighbors(self, pose):",
       "        for move in VALID_MOVES:",
       "            coordinate = (pose[0] + move[0], pose[1] + move[1])",
       "            # داخل جدول باشد و دیوار نباشد",
       "            if self.is_inside(coordinate) and self.grid[coordinate] == 0:",
       "                neighborsList.append(coordinate)", "",
       "    def manhattan_distance(self, coordinate):",
       "        # فاصله تا مقصد = اختلاف سطر + اختلاف ستون",
       "        return abs(dest[0] - coordinate[0]) + abs(dest[1] - coordinate[1])"], focus=(8, 12, 17), size=22)}
</div></div>""",
    "کلاس Problem جدول را با یک آرایه‌ی صفر و یک نگه می‌دارد: صفر خانه‌ی آزاد و یک دیوار. چهار حرکت مجاز در VALID_MOVES تعریف شده: بالا، پایین، چپ و راست. تابع valid_neighbors همسایه‌هایی را برمی‌گرداند که داخل جدول باشند و دیوار نباشند. در شکل، خانه‌ی زرد کنار لبه‌ی بالای جدول است و زیرش دیوار است، پس فقط چپ و راست مجازند. manhattan_distance فاصله‌ی منهتن تا مقصد را می‌دهد، یعنی اختلاف سطر به‌علاوه‌ی اختلاف ستون، که در قاعده‌ی انتخاب استفاده می‌شود. در کد اصلی grid[coordinate] به شکل grid[coordinate[0]][coordinate[1]] نوشته شده؛ برای جا شدن کوتاهش کرده‌ایم.")

# ====================================================================== 7 Ant.py
path7 = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (2, 3), (3, 3), (4, 3), (4, 4)]
c7 = 92
cells7 = "".join(
    f'<rect x="{c * c7 + 4}" y="{r * c7 + 4}" width="{c7 - 8}" height="{c7 - 8}" rx="8" fill="{TEAL}" opacity="0.35">'
    f'<animate attributeName="opacity" dur="7s" values="0;0;0.35;0.35;0" keyTimes="0;{round(min(0.9, i / 8 * 0.9), 3)};{round(min(0.92, i / 8 * 0.9 + 0.02), 3)};0.97;1" repeatCount="indefinite"/></rect>'
    for i, (r, c) in enumerate(path7))
mv7 = "M0 0" + "".join(f"L{c * c7} {r * c7}" for r, c in path7[1:]) + "".join(f"l{d} 0" for d in (10, -10) * 2)
ant_svg = f"""<svg aria-label="مورچه خانه‌به‌خانه جلو می‌رود و هر خانه به فهرست دیده‌شده‌ها اضافه می‌شود" width="{5 * c7}" height="{5 * c7}" viewBox="0 0 {5 * c7} {5 * c7}">
<rect x="0" y="0" width="{5 * c7}" height="{5 * c7}" rx="10" fill="{CELL}"/>
<path d="{"".join(f"M{k * c7} 0V{5 * c7}M0 {k * c7}H{5 * c7}" for k in range(1, 5))}" stroke="#DCCFBD" stroke-width="3"/>
<rect x="0" y="{2 * c7}" width="{c7}" height="{c7}" fill="{WALL}"/><rect x="{2 * c7}" y="0" width="{2 * c7}" height="{c7}" fill="{WALL}"/><rect x="{1 * c7}" y="{4 * c7}" width="{2 * c7}" height="{c7}" fill="{WALL}"/>
{cells7}
<circle cx="{4.5 * c7:.0f}" cy="{4.5 * c7:.0f}" r="24" fill="{CORAL}"/>
<circle cx="{0.5 * c7:.0f}" cy="{0.5 * c7:.0f}" r="22" fill="{GLOW}" stroke="{BG}" stroke-width="4"><animateMotion dur="7s" repeatCount="indefinite" path="{mv7}"/></circle>
</svg>"""
add("ant_py", f"""{head("کد · ⟨Ant.py⟩", "هر مورچه فقط مسیر پیموده‌شده‌ی خود را به خاطر می‌سپارد")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:20px; width:460px">
{ant_svg}
<p class="small rise" style="--i:4; color:var(--soft)">خانه‌های سبز، فهرست ⟨visited⟩ را نشان می‌دهند. الگوریتم به این خانه‌ها احتمال صفر می‌دهد تا مسیر دچار حلقه نشود.</p>
</div>
<div class="col grow" style="gap:20px">
{code(["class Ant:",
       "    def __init__(self, problem):",
       "        self.position = problem.start      # خانه‌ی فعلی",
       "        self.visited = [problem.start]     # خانه‌هایی که رفته، به ترتیب",
       "        self.path = []                     # حرکت‌های انجام‌شده",
       "        self.move_cost = 0                 # طول مسیر تا اینجا", "",
       "    def move(self, move):",
       "        coordinate = (self.position[0] + move[0], self.position[1] + move[1])",
       "        # فقط حرکت به همسایه‌ی مجاز قبول می‌شود",
       "        if coordinate in self.problem.valid_neighbors(self.position):",
       "            self.position = coordinate",
       "            self.path.append(move)",
       "            self.move_cost += 1",
       "            self.visited.append(self.position)   # خانه‌ی تازه به حافظه",
       "            return True",
       "        return False                       # حرکت غیرمجاز رد شد"], focus=(3, 14), size=22)}
</div></div>""",
    "کلاس Ant یک مورچه است. جای فعلی، فهرست خانه‌هایی که رفته، حرکت‌ها و طول مسیر را نگه می‌دارد. متد move فقط حرکت به همسایه‌ی مجاز را قبول می‌کند و خانه‌ی جدید را به visited اضافه می‌کند. این فهرست مهم است: الگوریتم به خانه‌های دیده‌شده احتمال صفر می‌دهد تا مسیر حلقه نزند. همین قاعده بعداً دلیل حذف شدن بعضی مورچه‌هاست.")

# ====================================================================== 8 init
c8 = 150
def dir_bars(r, c, zero=()):
    cx, cy = c * c8 + c8 / 2, r * c8 + c8 / 2
    out = []
    for k, (dx, dy) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
        z = k in zero
        col = CORAL if z else GLOW
        L = 8 if z else 46
        x2, y2 = cx + dx * (18 + L), cy + dy * (18 + L)
        out.append(f'<path d="M{cx + dx * 18:.0f} {cy + dy * 18:.0f}L{x2:.0f} {y2:.0f}" stroke="{col}" stroke-width="12" stroke-linecap="round">'
                   f'<animate attributeName="opacity" dur="2s" values="0;0;1" keyTimes="0;{0.3 + 0.1 * k};1"/></path>')
    return "".join(out)
init_svg = f"""<svg aria-label="هر خانه چهار مقدار فرومون دارد؛ جهت‌های رو به دیوار صفرند" width="{3 * c8}" height="{3 * c8}" viewBox="0 0 {3 * c8} {3 * c8}">
<rect x="0" y="0" width="{3 * c8}" height="{3 * c8}" rx="10" fill="{CELL}"/>
<path d="M{c8} 0V{3 * c8}M{2 * c8} 0V{3 * c8}M0 {c8}H{3 * c8}M0 {2 * c8}H{3 * c8}" stroke="#DCCFBD" stroke-width="3"/>
<rect x="{2 * c8}" y="{c8}" width="{c8}" height="{c8}" fill="{WALL}"/>
{dir_bars(0, 0)}{dir_bars(0, 1)}{dir_bars(0, 2, zero=(1,))}{dir_bars(1, 0)}{dir_bars(1, 1, zero=(3,))}{dir_bars(2, 0)}{dir_bars(2, 1)}{dir_bars(2, 2, zero=(0,))}
</svg>"""
add("init", f"""{head("کد · ⟨ACO.__init__⟩", "مقداردهی اولیه: چهار مقدار فرومون برای هر خانه")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:16px; width:450px">
{init_svg}
{legend([(GLOW, "مقدار اولیه‌ی ۱", "line"), (CORAL, "صفر: جهت رو به دیوار", "line")], i=5)}
</div>
<div class="col grow" style="gap:20px">
{code(["# آرایه‌ی سه‌بعدی: برای هر خانه چهار عدد، یکی برای هر جهت",
       "self.pheromones = np.ones((self.problem.row, self.problem.column, 4), float)", "",
       "for row in range(self.problem.row):",
       "    for column in range(self.problem.column):",
       "        if self.problem.grid[row][column] == 0:      # فقط خانه‌های آزاد",
       "            for move in Problem.VALID_MOVES:",
       "                coordinate = (row + move[0], column + move[1])",
       "                # اگر همسایه دیوار است، فرومون آن جهت صفر می‌شود",
       "                if self.problem.is_inside(coordinate) and grid[coordinate] == 1:",
       "                    index = Problem.VALID_MOVES.index(move)",
       "                    self.pheromones[row][column][index] = 0"], focus=(1, 11), size=22)}
<p class="txt rise" style="--i:4">فرومون به هر <b class="ink">جهت حرکت</b> نسبت داده می‌شود، نه به خود خانه؛ بنابراین آرایه‌ای به ابعاد ⟨rows × columns × 4⟩ داریم. مقدار اولیه‌ی همه ۱ است و جهت‌های رو به دیوار صفر می‌شوند.</p>
</div></div>""",
    "در شروع، الگوریتم یک آرایه‌ی سه‌بعدی می‌سازد: برای هر خانه چهار عدد، یکی برای هر جهت حرکت. همه یک هستند، یعنی در ابتدا هیچ جهتی برتری ندارد. فقط جهت‌هایی که به دیوار می‌خورند صفر می‌شوند. در شکل، دیوار خانه‌ی سمت راست وسط است و سه پیکانی که به آن می‌رسند قرمز و صفرند.")

# ====================================================================== 9 rule
def defs(items, i0):
    return "".join(f'<p class="def rise" style="--i:{i0 + k}"><b>⟨{s}⟩</b>  {t}</p>' for k, (s, t) in enumerate(items))
rbars = f"""<svg aria-label="احتمال سه جهت: پایین ۰٫۴۷، چپ ۰٫۲۶، راست ۰٫۲۶" width="380" height="130" viewBox="0 0 380 130">
<rect x="0" y="0" width="380" height="34" rx="6" fill="{AMBER}"><animate attributeName="width" dur="1.6s" values="0;0;380" keyTimes="0;0.3;1"/></rect>
<rect x="0" y="48" width="210" height="34" rx="6" fill="#CDB494"><animate attributeName="width" dur="1.8s" values="0;0;210" keyTimes="0;0.35;1"/></rect>
<rect x="0" y="96" width="210" height="34" rx="6" fill="#CDB494"><animate attributeName="width" dur="2s" values="0;0;210" keyTimes="0;0.4;1"/></rect></svg>"""
add("rule", f"""{head("کد · ⟨calculate_probability_numerator⟩", "انتخاب خانه‌ی بعدی: ترکیب فرومون و فاصله")}
<p class="formula pop" style="--i:2">P(j) = τⱼ^α · ηⱼ^β  /  Σₖ ( τₖ^α · ηₖ^β )          ηⱼ = 1 / (manhattan(j) + 1)</p>
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:8px; width:600px">
{defs([("P(j)", "احتمال رفتن مورچه از خانه‌ی فعلی به همسایه‌ی j"),
       ("τⱼ", "فرومون جهت حرکت به سوی j؛ تجربه‌ی مورچه‌های قبلی"),
       ("ηⱼ", "نزدیکی j به مقصد؛ با کاهش فاصله بزرگ‌تر می‌شود"),
       ("α", "توان فرومون؛ میزان اتکا به تجربه‌ی کلونی"),
       ("β", "توان فاصله؛ میزان تمایل به حرکت مستقیم به سوی مقصد"),
       ("Σₖ", "مجموع روی همسایه‌های مجاز k، تا مجموع احتمال‌ها ۱ شود"),
       ("0", "احتمال خانه‌ای که مورچه قبلاً از آن گذشته است")], 3)}
</div>
<div class="col grow" style="gap:16px">
{code(["def calculate_probability_numerator(self, ant, coordinate, move_index):",
       "    # فرومون جهت حرکت، به توان آلفا",
       "    tau = self.pheromones[ant.position][move_index] ** self.alpha",
       "    # نزدیکی به مقصد، به توان بتا",
       "    eta = (1 / (self.problem.manhattan_distance(coordinate) + 1)) ** self.beta",
       "    return tau * eta          # صورت کسر؛ بعداً بر جمع همه تقسیم می‌شود"], focus=(2, 4), size=20, i=3)}
<p class="small rise" style="--i:6; color:var(--soft)">مثال با ⟨α=1⟩ و ⟨β=2⟩: فاصله‌ی خانه‌ی پایین تا مقصد ۵ و فاصله‌ی خانه‌های چپ و راست ۷ است.</p>
<div style="position:relative; width:900px; height:134px">
<div style="position:absolute; left:0px; top:0px; width:380px; height:130px">{rbars}</div>
{lbl(395, -2, 180, "پایین · <bdi>0.47</bdi>", 26, "var(--ink)", "right", " strong")}{lbl(395, 46, 180, "چپ · <bdi>0.26</bdi>", 26, "var(--ink)", "right", " strong")}{lbl(395, 94, 180, "راست · <bdi>0.26</bdi>", 26, "var(--ink)", "right", " strong")}
</div>
</div></div>""",
    "این فرمول قاعده‌ی انتخاب است. پی جی احتمال رفتن به همسایه‌ی j است. صورت کسر دو بخش دارد: تاو، فرومون جهتی که به j می‌رود، به توان آلفا؛ و اتا، یعنی یک تقسیم بر فاصله‌ی منهتن به‌علاوه‌ی یک، به توان بتا. مخرج همین عبارت را برای همه‌ی همسایه‌های مجاز جمع می‌زند تا مجموع احتمال‌ها یک شود. آلفای بزرگ یعنی دنبال کردن تجربه‌ی کلونی، بتای بزرگ یعنی حریصانه رفتن به سمت مقصد. خانه‌ی دیده‌شده احتمال صفر می‌گیرد. در مثال، خانه‌ی پایین دو قدم به مقصد نزدیک‌تر است: یک ششم به توان دو در برابر یک هشتم به توان دو، که بعد از نرمال کردن ۰٫۴۷ در برابر ۰٫۲۶ می‌شود.")

# ====================================================================== 10 build path
c10 = 84
walls10 = [(0, 3), (1, 1), (1, 3), (2, 1), (3, 1), (3, 2), (3, 3), (3, 4), (0, 4), (1, 5)]
pocket = [(2, 0), (1, 0), (0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 3), (2, 4), (1, 4)]
good = [(2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5)]
dest10 = (4, 5)
def rel(p):
    return "M0 0" + "".join(f"L{(c - p[0][1]) * c10} {(r - p[0][0]) * c10}" for r, c in p[1:])
w10 = "".join(f'<rect x="{c * c10}" y="{r * c10}" width="{c10}" height="{c10}" fill="{WALL}"/>' for r, c in walls10)
JIT = 12
def jitter_len(p):
    walk = (len(p) - 1) * c10
    return walk, max(1, round(walk * 0.45 / (4 * JIT)))
def walker(p, color, dur):
    x0, y0 = (p[0][1] + 0.5) * c10, (p[0][0] + 0.5) * c10
    walk, reps = jitter_len(p)
    return (f'<circle cx="{x0:.0f}" cy="{y0:.0f}" r="18" fill="{color}" stroke="{BG}" stroke-width="3">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{rel(p)}{f"l{JIT} 0l-{JIT} 0" * (2 * reps)}"/></circle>')
def walk_frac(p):
    walk, reps = jitter_len(p)
    return round(walk / (walk + 4 * JIT * reps), 3)
def trace(p, color, dur):
    pts = " ".join(f"{(c + 0.5) * c10:.0f},{(r + 0.5) * c10:.0f}" for r, c in p)
    L = (len(p) - 1) * c10
    return (f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round" opacity="0.55" stroke-dasharray="{L}" stroke-dashoffset="0">'
            f'<animate attributeName="stroke-dashoffset" dur="{dur}s" values="{L};0;0" keyTimes="0;{walk_frac(p)};1" repeatCount="indefinite"/></polyline>')
px_, py_ = (pocket[-1][1] + 0.5) * c10, (pocket[-1][0] + 0.5) * c10
build_svg = f"""<svg aria-label="یک مورچه در بن‌بست گیر می‌کند و حذف می‌شود، مورچه‌ی دیگر می‌رسد" width="{6 * c10}" height="{5 * c10}" viewBox="0 0 {6 * c10} {5 * c10}">
<rect x="0" y="0" width="{6 * c10}" height="{5 * c10}" rx="10" fill="{CELL}"/>
<path d="{"".join(f"M{k * c10} 0V{5 * c10}" for k in range(1, 6))}{"".join(f"M0 {k * c10}H{6 * c10}" for k in range(1, 5))}" stroke="#DCCFBD" stroke-width="3"/>
{w10}
{trace(pocket, CORAL, 6)}{trace(good, TEAL, 6)}
<path d="M{px_ - 22:.0f} {py_ - 22:.0f}L{px_ + 22:.0f} {py_ + 22:.0f}M{px_ + 22:.0f} {py_ - 22:.0f}L{px_ - 22:.0f} {py_ + 22:.0f}" stroke="{CORAL}" stroke-width="10" stroke-linecap="round"><animate attributeName="opacity" dur="6s" values="0;0;1;1;0" keyTimes="0;{walk_frac(pocket)};{walk_frac(pocket) + 0.03:.3f};0.97;1" repeatCount="indefinite"/></path>
<circle cx="{(dest10[1] + 0.5) * c10:.0f}" cy="{(dest10[0] + 0.5) * c10:.0f}" r="26" fill="{CORAL}" stroke="{BG}" stroke-width="3"/>
<circle cx="{0.5 * c10:.0f}" cy="{2.5 * c10:.0f}" r="26" fill="{TEAL}" stroke="{BG}" stroke-width="3"/>
{walker(pocket, CORAL, 6)}{walker(good, GLOW, 6)}
</svg>"""
add("build", f"""{head("کد · ⟨ACO.run⟩", "ساخت مسیر: مورچه‌ی گرفتار در بن‌بست حذف می‌شود")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:18px; width:{6 * c10}px">
{build_svg}
{legend([(GLOW, "به مقصد رسید", "dot"), (CORAL, "در بن‌بست ماند و حذف شد", "dot")], i=5)}
<p class="small rise" style="--i:6; color:var(--soft)">مورچه‌ی حذف‌شده هیچ فرومونی بر جای نمی‌گذارد؛ از این رو در جدول‌هایی با بن‌بست‌های فراوان، بخش بزرگی از مورچه‌ها بی‌اثر می‌مانند.</p>
</div>
<div class="col grow" style="gap:18px">
{code(["while not ant.reached_dest():",
       "    valid_neighbors = self.problem.valid_neighbors(ant.position)",
       "    for coordinate in valid_neighbors:",
       "        if coordinate not in ant.visited:",
       "            # امتیاز همسایه با فرمول احتمال",
       "            probabilities.append(self.calculate_probability_numerator(...))",
       "        else:",
       "            probabilities.append(0)        # خانه‌ی دیده‌شده: احتمال صفر",
       "    if probabilities.sum() == 0:",
       "        # همه‌ی همسایه‌ها دیده شده‌اند: بن‌بست",
       "        print(f\"Ant {ant_number} looped!\")",
       "        break                              # مورچه کنار گذاشته می‌شود",
       "    probabilities /= prob_sum              # امتیاز به احتمال",
       "    next = np.random.choice(len(valid_neighbors), p=probabilities)",
       "    ant.move(...)                          # انتخاب تصادفی و حرکت"],
      focus=(7, 8, 11), size=22)}
</div></div>""",
    "این حلقه دل الگوریتم است. تا وقتی مورچه به مقصد نرسیده، همسایه‌های مجاز را می‌گیرد. به خانه‌های دیده‌شده احتمال صفر می‌دهد و بقیه را با فرمولی که دیدیم امتیاز می‌دهد. اگر جمع امتیازها صفر شود، یعنی همه‌ی همسایه‌ها دیده شده‌اند و مورچه در بن‌بست گیر کرده. کد پیام looped چاپ می‌کند و مورچه را کنار می‌گذارد. در غیر این صورت امتیازها نرمال می‌شوند و مورچه تصادفی با همین احتمال‌ها یکی را انتخاب می‌کند. در انیمیشن، مورچه‌ی قرمز وارد بن‌بست می‌شود و حذف می‌شود و مورچه‌ی زرد می‌رسد.")

# ====================================================================== 11 update
bars = [(28, 100 / 28), (40, 100 / 40), (56, 100 / 56)]
bsvg = []
for i, (L, add_) in enumerate(bars):
    y = i * 62
    w_ev, w_add = 0.5 * 60, add_ * 60
    bsvg.append(f'<rect x="0" y="{y}" width="{w_ev:.0f}" height="44" rx="6" fill="#CDB494"/>'
                f'<rect x="{w_ev:.0f}" y="{y}" width="{w_add:.0f}" height="44" rx="6" fill="{AMBER}">'
                f'<animate attributeName="width" dur="{2.2 + 0.3 * i}s" values="0;0;{w_add:.0f}" keyTimes="0;{0.45 + 0.05 * i:.2f};1"/></rect>')
upd_svg = (f'<svg aria-label="فرومون اضافه‌شده برای مسیرهای ۲۸، ۴۰ و ۵۶ قدمی" width="300" height="168" viewBox="0 0 300 168">'
           + "".join(bsvg) + "</svg>")
add("update", f"""{head("کد · ⟨update_pheromone⟩", "به‌روزرسانی فرومون: ابتدا تبخیر، سپس تقویت")}
<p class="formula pop" style="--i:2">τ  ←  (1 − ρ) · τ   +   Σₖ  Q / Lₖ</p>
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:10px; width:640px">
{defs([("τ", "مقدار فرومون یک جهت در یک خانه"),
       ("ρ", "نرخ تبخیر بین ۰ و ۱؛ سهم فرومونی که هر تکرار از بین می‌رود"),
       ("Q", "مقدار ثابت فرومون هر مورچه"),
       ("Lₖ", "طول مسیر مورچه‌ی k؛ مسیر کوتاه‌تر سهم بیشتری دریافت می‌کند"),
       ("Σₖ", "مجموع روی مورچه‌های موفقی که از این جهت عبور کرده‌اند")], 3)}
<p class="small" style="color:var(--muted)">فرومون یک جهت پس از یک تکرار، با مقدار اولیه‌ی ۱ ⟨(Q=100، ρ=0.5)⟩</p>
<div style="position:relative; width:640px; height:170px">
<div style="position:absolute; left:0px; top:0px; width:300px; height:168px">{upd_svg}</div>
{lbl(320, 4, 310, "مسیر ۲۸ قدمی: <bdi>4.07</bdi>", 26, "var(--ink)", "right")}
{lbl(320, 66, 310, "مسیر ۴۰ قدمی: <bdi>3.0</bdi>", 26, "var(--ink)", "right")}
{lbl(320, 128, 310, "مسیر ۵۶ قدمی: <bdi>2.29</bdi>", 26, "var(--ink)", "right")}
</div>
</div>
<div class="col grow" style="gap:18px">
{code(["def update_pheromone(self, paths, moves, distances):",
       "    # تبخیر: همه‌ی مقادیر کمی کم می‌شوند",
       "    self.pheromones *= 1 - self.evaporation",
       "    # هر مورچه‌ی رسیده روی همه‌ی قدم‌هایش فرومون می‌گذارد",
       "    for path, move, distance in zip(paths, moves, distances):",
       "        for i in range(len(path) - 1):",
       "            index = Problem.VALID_MOVES.index(move[i])   # جهت این قدم",
       "            self.pheromones[path[i]][index] += self.Q / distance"], focus=(2, 7), size=22, i=3)}
<p class="txt rise" style="--i:8">هر مسیر موفق، حتی مسیرهای طولانی، تقویت می‌شود. پس از یک تکرار، فرومون جهت مسیر ۲۸ قدمی به ⟨4.07⟩ و جهت‌های استفاده‌نشده به ⟨0.5⟩ می‌رسد؛ یعنی هشت برابر. از این رو کلونی زود روی نخستین مسیر متمرکز می‌شود.</p>
</div></div>""",
    "در این فرمول، تاو فرومون یک جهت است. اول در یک منهای رو ضرب می‌شود؛ رو نرخ تبخیر است و بین صفر و یک. بعد برای هر مورچه‌ای که رسیده و از این جهت گذشته، Q تقسیم بر طول مسیرش اضافه می‌شود. پس مسیر کوتاه‌تر سهم بیشتری می‌گیرد. دو نکته: مسیر بلند هم تقویت می‌شود، فقط کمی کمتر. و با Q برابر صد و فرومون اولیه‌ی یک، اولین مسیری که پیدا شود بعد از یک تکرار هشت برابر بقیه‌ی جهت‌ها فرومون دارد. این دو باعث می‌شوند کلونی خیلی زود روی اولین مسیر قفل کند. این را در نتایج می‌بینیم.")

# ====================================================================== 12 run
add("run", f"""{head("کد · ⟨ACO.run⟩", "حلقه‌ی اصلی: تکرارها و بهترین مسیر")}
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:22px; width:540px">
<div class="card rise" style="--i:3"><h3>خروجی</h3><p class="d">کوتاه‌ترین مسیر یافته‌شده در کل اجرا، همراه با حرکت‌ها و طول آن. اگر هیچ مورچه‌ای به مقصد نرسد، مقدار ⟨None⟩ برگردانده می‌شود.</p></div>
<div class="card rise" style="--i:4"><h3>تاریخچه برای نمایش</h3><p class="d">پس از هر گام هر مورچه، وضعیت او و یک نسخه از کل آرایه‌ی فرومون ذخیره می‌شود تا ⟨visualization.py⟩ اجرا را گام‌به‌گام نمایش دهد.</p></div>
</div>
<div class="col grow" style="gap:18px">
{code(["def run(self):",
       "    for iteration in range(self.iterations):           # حلقه‌ی تکرارها",
       "        all_paths, all_moves, all_distances = [], [], []",
       "        for ant_number in range(self.ants):             # هر مورچه یک مسیر",
       "            ant = Ant.Ant(self.problem)",
       "            ...                                         # ساخت مسیر",
       "            if ant.reached_dest():",
       "                all_paths.append(ant.visited)           # برای تقویت",
       "                if ant.move_cost < self.best_cost:      # کوتاه‌تر از قبلی؟",
       "                    self.best_cost = ant.move_cost",
       "                    self.best_path = ant.visited.copy()",
       "        # بعد از همه‌ی مورچه‌ها: تبخیر و تقویت",
       "        self.update_pheromone(all_paths, all_moves, all_distances)",
       "    return self.best_path, self.best_moveset, self.best_cost"], focus=(8, 12), size=22)}
</div></div>""",
    "حلقه‌ی بیرونی به تعداد تکرارها و حلقه‌ی درونی به تعداد مورچه‌ها اجرا می‌شود. هر مورچه‌ای که برسد مسیرش برای به‌روزرسانی فرومون جمع می‌شود و اگر از بهترین مسیر قبلی کوتاه‌تر باشد جای آن را می‌گیرد. بعد از اینکه همه‌ی مورچه‌های یک تکرار حرکت کردند، فرومون به‌روز می‌شود. در پایان بهترین مسیر کل اجرا برمی‌گردد. برای نمایش هم بعد از هر قدم هر مورچه یک رکورد ذخیره می‌شود که شامل یک کپی کامل از فرومون است.")

# ====================================================================== 13 params
rows13 = [("α", "وزن فرومون", "1", "0 – 10"), ("β", "وزن فاصله تا مقصد", "2", "0 – 15"),
          ("ρ", "نرخ تبخیر", "0.5", "0.01 – 0.99"), ("Q", "مقدار فرومونی که هر مورچه می‌گذارد", "100", "0.01 – 10000"),
          ("ants", "تعداد مورچه در هر تکرار", "10", "5 – 1000"), ("iterations", "تعداد تکرار", "50", "10 – 500")]
tr = "".join(f'<tr><td style="font-family:var(--mono)">{LRI}{d}{PDI}</td><td style="font-family:var(--mono)">{LRI}{c}{PDI}</td><td>{b}</td><td style="font-family:var(--mono)">{LRI}{a}{PDI}</td></tr>' for a, b, c, d in rows13)
add("params", f"""{head("پارامترها", "شش پارامتر تعیین‌کننده‌ی رفتار کلونی")}
<table class="tbl rise" style="--i:2; font-size:30px">
<tr><th style="width:22%">بازه‌ی آزمایش‌شده</th><th style="width:18%">مقدار در ⟨Main.py⟩</th><th style="width:44%">نقش</th><th style="width:16%">پارامتر</th></tr>
{tr}
</table>
<p class="txt fade" style="--i:4">در هر آزمایش فقط یک پارامتر تغییر کرد و سایر پارامترها روی مقدار ⟨Main.py⟩ ثابت ماندند. بازه‌های گسترده فقط روی دو مسئله‌ی سخت آزمایش شد.</p>""",
    "این شش پارامتر را بررسی کردیم. آلفا و بتا وزن فرومون و فاصله در قاعده‌ی انتخاب‌اند. رو سرعت فراموش شدن فرومون است. Q مقدار فرومونی است که هر مورچه می‌گذارد. تعداد مورچه و تعداد تکرار هم هزینه‌ی محاسبه را تعیین می‌کنند. ستون سوم مقدارهایی است که در Main.py نوشته شده و نقطه‌ی شروع آزمایش‌ها بود.")

# ====================================================================== 14 method
def stat(i, big, txt, color="glow"):
    return (f'<div class="card pop" style="--i:{i}; flex:1; align-items:flex-start"><p class="big n" style="font-size:96px; color:var(--{color})">{big}</p>'
            f'<p class="d">{txt}</p></div>')
add("method", f"""{head("روش آزمایش", "۱۶۸۰ اجرا، هر کدام با جواب دقیق مقایسه شد")}
<div class="row" style="gap:24px; align-items:stretch">
{stat(2, "۶", "مسئله‌ی آزمون با اندازه و سختی متفاوت")}
{stat(3, "۲۸", "مقدار پارامتر روی شش مسئله، به‌علاوه‌ی ۴۶ مقدار در بازه‌ی گسترده روی دو مسئله‌ی سخت", "teal")}
{stat(4, "۱۰", "اجرا با ⟨seed⟩ متفاوت برای هر حالت", "violet")}
{stat(5, "۱۶۸۰", "اجرای کامل الگوریتم؛ ۱۶۸۰ اجرا روی شش مسئله و ۹۲۰ اجرا در بازه‌ی گسترده", "coral")}
</div>
<div class="row" style="gap:24px">
<div class="card rise grow" style="--i:6"><h3>فاصله تا بهینه</h3><p class="d">درصد افزایش طول مسیر یافته‌شده نسبت به کوتاه‌ترین مسیر واقعی ⟨(BFS)⟩؛ مقدار صفر یعنی جواب بهینه.</p></div>
<div class="card rise grow" style="--i:7"><h3>یافتن مسیر</h3><p class="d">درصد اجراهایی که در آن‌ها دست‌کم یک مورچه به مقصد رسید.</p></div>
<div class="card rise grow" style="--i:8"><h3>نرخ رسیدن مورچه‌ها</h3><p class="d">درصد مورچه‌هایی که به مقصد رسیدند؛ بقیه در بن‌بست حذف شده‌اند.</p></div>
</div>""",
    "روش کار: شش مسئله، و برای هر پارامتر چند مقدار. در هر آزمایش فقط یک پارامتر را عوض کردیم و بقیه را روی مقدار Main.py نگه داشتیم. هر حالت را ده بار با seed متفاوت اجرا کردیم چون الگوریتم تصادفی است. سه معیار داریم: فاصله تا جواب بهینه، درصد اجراهایی که اصلاً مسیری پیدا کردند، و درصد مورچه‌هایی که به مقصد رسیدند.")

# ====================================================================== 15 baseline
order = ["open_10x10", "maze_15x15", "u_trap_20x20", "wall_gap_15x15", "random_20x20", "random_30x30"]
base = {p: RUNS[(p, "alpha", 1.0)] for p in order}
bw, rowh = 560, 92
bl = []
labels = []
for i, p in enumerate(order):
    s = base[p]
    y = i * rowh
    g = s["gap"]
    if g is not None:
        w = bw * min(g, 100) / 100
        bl.append(f'<rect x="0" y="{y}" width="{w:.0f}" height="36" rx="5" fill="{AMBER}"><animate attributeName="width" dur="{1.6 + 0.1 * i:.1f}s" values="0;0;{w:.0f}" keyTimes="0;{0.3 + 0.04 * i:.2f};1"/></rect>')
    w2 = bw * s["succ"] / 100
    bl.append(f'<rect x="0" y="{y + 42}" width="{w2:.0f}" height="20" rx="5" fill="{TEAL}"><animate attributeName="width" dur="{1.9 + 0.1 * i:.1f}s" values="0;0;{w2:.0f}" keyTimes="0;{0.4 + 0.04 * i:.2f};1"/></rect>')
    gtxt = f"{fd(round(g, 1))}٪" if g is not None else "مسیری یافت نشد"
    labels.append(lbl(bw + 20, y - 2, 310, f"{gtxt} · نرخ رسیدن {fd(round(s['succ']))}٪", 26, "var(--ink)", "left"))
    labels.append(lbl(bw + 330, y - 2, 310, NAMES[p], 26, "var(--soft)", "right"))
add("baseline", f"""{head("نتیجه با تنظیمات ⟨Main.py⟩", "مسائل ساده به‌درستی حل می‌شوند، اما مسائل دشوار نه")}
<div class="row" style="gap:40px; align-items:flex-start">
<div class="col" style="gap:18px; width:1200px">
{legend([(AMBER, "فاصله تا بهینه (٪)", "band"), (TEAL, "نرخ رسیدن مورچه‌ها (٪)", "band")], i=2)}
<div style="position:relative; width:1200px; height:{6 * rowh}px; direction:ltr">
<div style="position:absolute; left:0px; top:6px; width:{bw}px; height:{6 * rowh}px"><svg aria-label="فاصله تا بهینه و مورچه‌های رسیده برای هر مسئله" width="{bw}" height="{6 * rowh}" viewBox="0 0 {bw} {6 * rowh}">{"".join(bl)}</svg></div>
{"".join(labels)}
</div></div>
<div class="col grow" style="gap:26px; padding-top:70px">
<div class="row slide" style="--i:4; gap:18px; align-items:flex-start"><div style="width:18px; height:18px; border-radius:50%; background:var(--teal); margin-top:16px"></div><p class="txt">در جدول خالی و هزارتو تقریباً همیشه جواب بهینه به دست می‌آید.</p></div>
<div class="row slide" style="--i:5; gap:18px; align-items:flex-start"><div style="width:18px; height:18px; border-radius:50%; background:var(--amber); margin-top:16px"></div><p class="txt">در سه مسئله‌ی دارای مانع، مسیر یافته‌شده ۴۲ تا ۶۲ درصد طولانی‌تر از مسیر بهینه است.</p></div>
<div class="row slide" style="--i:6; gap:18px; align-items:flex-start"><div style="width:18px; height:18px; border-radius:50%; background:var(--coral); margin-top:16px"></div><p class="txt">در جدول ۳۰×۳۰ هیچ مورچه‌ای به مقصد نرسید.</p></div>
</div></div>""",
    "اول نتیجه با همان تنظیمات Main.py، میانگین ده اجرا. جدول خالی و هزارتو خوب حل می‌شوند. البته هزارتوی کامل فقط یک مسیر دارد، پس هر مورچه‌ای که برسد جواب درست را پیدا کرده. در سه مسئله‌ی مانع‌دار مسیر پیدا می‌شود ولی بین ۴۲ تا ۶۲ درصد بلندتر از بهینه است. و در جدول ۳۰ در ۳۰ هیچ مورچه‌ای به مقصد نرسید، چون همه در بن‌بست‌ها حذف شدند. در اسلایدهای بعد هر مسئله را جدا و با همه‌ی پارامترها می‌بینیم.")

# ====================================================================== 16-21 one slide per test problem
SWEEP_TITLES = [("alpha", "⟨α⟩ · وزن فرومون"), ("beta", "⟨β⟩ · وزن فاصله"), ("evaporation_rate", "⟨ρ⟩ · نرخ تبخیر"),
                ("Q", "⟨Q⟩ · مقدار فرومون"), ("ants", "تعداد مورچه"), ("iterations", "تعداد تکرار")]
TESTS = [
    ("t_open", "open_10x10", "جدول خالی: تقریباً همیشه کوتاه‌ترین مسیر",
     "در نبود مانع، فاصله تا مقصد به‌تنهایی مسیر درست را نشان می‌دهد. تنها حذف فاصله ⟨(β=0)⟩ با ۱۳٪ و ⟨α⟩ بزرگ ⟨(α=5)⟩ با ۹٪ افزایش طول، اثر منفی دارند.",
     "ساده‌ترین مسئله. چون مانعی نیست، هیوریستیک فاصله تقریباً همیشه درست است و ۹۰ درصد اجراها جواب دقیق دارند. وقتی بتا صفر است مورچه‌ها کور حرکت می‌کنند و مسیر ۱۳ درصد بلندتر می‌شود. آلفای بزرگ هم باعث می‌شود کلونی زود روی یک مسیر نه‌چندان خوب قفل شود. در انیمیشن سه تنظیم پشت سر هم اجرا می‌شوند و هر سه به ۱۸ می‌رسند."),
    ("t_wall", "wall_gap_15x15", "دیوار با شکاف: مسیر یافته‌شده ۶۲٪ طولانی‌تر از بهینه",
     "فاصله‌ی منهتن مورچه‌ها را به سمت نادرست دیوار هدایت می‌کند و کلونی روی نخستین مسیر طولانی متمرکز می‌شود. با ⟨ρ=0.1⟩ این فاصله به ۱۴٪ و با ۴۰ مورچه به ۱۸٪ کاهش می‌یابد.",
     "در این مسئله شکاف دیوار در سمت دور است و هیوریستیک مورچه‌ها را به سمت اشتباه می‌برد. با تنظیم Main.py مسیر ۶۲ درصد بلندتر از بهینه است. تبخیر کمتر بیشترین اثر را دارد: با رو برابر ۰٫۱ فاصله به ۱۳٫۵ درصد می‌رسد، چون مسیرهای دیگر زود فراموش نمی‌شوند. ۴۰ مورچه هم آن را به ۱۷٫۵ درصد می‌رساند. در انیمیشن تفاوت سه تنظیم را می‌بینید."),
    ("t_utrap", "u_trap_20x20", "تله‌ی ⟨U⟩: همگرایی زودهنگام به نخستین مسیر",
     "با تنظیم ⟨Main.py⟩ مسیر ۴۲٪ طولانی‌تر از بهینه است. با ⟨ρ=0.1⟩ این مقدار به ۱۱٪ کاهش و با ⟨α=5⟩ به ۱۳۷٪ افزایش می‌یابد؛ حذف فاصله ⟨(β=0)⟩ نیز آن را به ۱۲۲٪ می‌رساند.",
     "تله‌ی U رو به شروع باز است، پس هیوریستیک مورچه‌ها را مستقیم به داخل تله می‌کشد. بیشتر مورچه‌ها می‌رسند، ۹۳ درصد، ولی کلونی روی اولین مسیر دور قفل می‌کند و ۴۲ درصد بلندتر از بهینه می‌ماند. اینجا اثر پارامترها خیلی بزرگ است: آلفای ۵ فاصله را به ۱۳۷ درصد می‌برد و رو برابر ۰٫۱ آن را به ۱۱ درصد پایین می‌آورد. انیمیشن همین را زنده نشان می‌دهد."),
    ("t_rand20", "random_20x20", "موانع تصادفی ۲۰×۲۰: بیشتر مورچه‌ها در بن‌بست گرفتار می‌شوند",
     "تنها ۴۱٪ مورچه‌ها به مقصد می‌رسند و در ۲۰٪ اجراها هیچ مسیری یافت نمی‌شود. افزایش ⟨β⟩ و تعداد مورچه‌ها مؤثر است؛ با ۴۰ مورچه، نرخ رسیدن به ۷۵٪ می‌رسد.",
     "با ۲۵ درصد مانع، جدول پر از بن‌بست است. چون مورچه‌ها برنمی‌گردند، بیش از نیمی از آن‌ها حذف می‌شوند و در دو اجرا از ده اجرا هیچ مسیری پیدا نشد. مسیرهایی هم که پیدا می‌شوند حدود ۶۲ درصد بلندترند. بتای بزرگ‌تر مورچه‌ها را مستقیم‌تر به مقصد می‌برد و احتمال گیر کردن را کم می‌کند. مورچه‌ی بیشتر هم شانس پیدا شدن مسیر را بالا می‌برد."),
    ("t_maze", "maze_15x15", "هزارتو: جواب همواره بهینه است، زیرا تنها یک مسیر وجود دارد",
     "در هزارتوی کامل تنها یک مسیر ساده وجود دارد و هر مورچه‌ای که به مقصد برسد جواب بهینه را یافته است؛ بنابراین این مسئله فقط توانایی مورچه‌ها در عبور از بن‌بست‌ها را می‌سنجد.",
     "در هزارتوی کامل بین هر دو خانه دقیقاً یک مسیر ساده وجود دارد. پس صد درصد جواب دقیق اینجا نشانه‌ی خوب بودن الگوریتم نیست. نکته‌ی جالب این است که ۹۸ درصد مورچه‌ها می‌رسند، چون راهروها باریک‌اند و هیوریستیک کمتر گمراه می‌کند. فقط با آلفای صفر این عدد به ۳۶ درصد می‌افتد."),
    ("t_rand30", "random_30x30", "موانع تصادفی ۳۰×۳۰: با تنظیم پیش‌فرض هیچ مسیری یافت نشد",
     "با تنظیم پیش‌فرض هیچ مورچه‌ای از بن‌بست‌ها عبور نمی‌کند. در بازه‌ی گسترده، ⟨β⟩ بزرگ ⟨(β ≥ 10)⟩ یا تعداد زیاد مورچه (۵۰۰ تا ۱۰۰۰) این مسئله را در همه‌ی اجراها حل می‌کند.",
     "بزرگ‌ترین مسئله. با تنظیم Main.py هیچ مورچه‌ای در هیچ اجرایی به مقصد نرسید. حلقه‌های قرمز در نمودارها یعنی در آن حالت هیچ مسیری پیدا نشد. فقط وقتی بتا بزرگ است، یعنی مورچه‌ها خیلی حریصانه به سمت مقصد می‌روند، یا مورچه‌ها زیادند، گاهی مسیری پیدا می‌شود. این مسئله بیشترین ضعف نسخه‌ی فعلی را نشان می‌دهد: مورچه‌ای که گیر کند برنمی‌گردد."),
]
CELLPX = {"open_10x10": 42, "wall_gap_15x15": 28, "u_trap_20x20": 21, "random_20x20": 21, "maze_15x15": 28, "random_30x30": 14}
for n_, (sid, prob, title, finding, notes) in enumerate(TESTS, 1):
    sets = [live_set(prob, "main", MAIN, "تنظیم <bdi>Main.py</bdi>"),
            live_set(prob, "rho01", dict(MAIN, rho=0.1), "تبخیر کمتر <bdi>(ρ=0.1)</bdi>"),
            live_set(prob, "tuned", TUNED, "تنظیم پیشنهادی")]
    em, eh = embed(1920 - 128 - 560, TOP, 560, prob, sets, CELLPX[prob], ms=90, hold=2200)
    charts = []
    for k, (sw, ttl) in enumerate(SWEEP_TITLES):
        svg, ymax, xs, xpos = mini_chart(prob, sw, W=236, H=118, delay=0.15 * k, label=f"اثر {ttl} روی {NAMES[prob]}")
        charts.append(f'<div class="col fade" style="--i:{2 + k}; gap:2px; width:320px"><p class="txt" style="font-size:24px; line-height:1.4; color:var(--ink)">{ttl}</p>'
                      f'{chart_block(svg, 236, 118, xs, xpos, ymax, steps=2)}</div>')
    add(sid, f"""{head(f"آزمون {fd(n_)} از ۶ · {NAMES[prob]}", title)}
{em}
<div class="row" style="gap:64px; align-items:flex-start">
<div style="width:560px; height:{eh}px"></div>
<div class="col grow" style="gap:16px">
{legend([(AMBER, "فاصله تا بهینه", "line"), (TEAL, "نرخ رسیدن مورچه‌ها", "line"), (VIOLET, "یافتن مسیر", "bar"), (CORAL, "مسیری یافت نشد", "ring"), ("#E3D9CA", "مقدار ⟨Main.py⟩", "band")], i=1)}
<div style="display:grid; grid-template-columns:320px 320px 320px; gap:14px 30px">{"".join(charts[2::-1] + charts[:2:-1])}</div>
<p class="small rise" style="--i:9; color:var(--soft)">{finding}</p>
</div></div>""", notes + " همه‌ی نقطه‌های نمودار میانگین ده اجراست.", cls="alt" if n_ % 2 == 0 else "")

# ====================================================================== 22-25 one slide per parameter: three live colonies + wide-range charts on two hard problems
HARD = ["u_trap_20x20", "random_30x30"]
SWEEP_KEY = {"alpha": "alpha", "beta": "beta", "evaporation_rate": "rho", "ants": "ants"}
SWEEP_SYM = {"alpha": "α", "beta": "β", "evaporation_rate": "ρ", "Q": "Q", "ants": "ants", "iterations": "iterations"}
WIDE_LEGEND = [(AMBER, "فاصله تا بهینه", "line"), (TEAL, "نرخ رسیدن مورچه‌ها", "line"),
               (VIOLET, "یافتن مسیر", "bar"), (CORAL, "مسیری یافت نشد", "ring")]


def wstat(prob, sweep, v):
    return WIDE[(prob, sweep, float(v))]


def gap_txt(s):
    return f"{fd(round(s['gap']))}٪" if s["gap"] is not None else "—"


def wide_block(prob, sweep, W, H, delay, i):
    svg, ymax, xs, xpos = wide_chart(prob, sweep, W=W, H=H, delay=delay, label=f"اثر {SWEEP_SYM[sweep]} روی {NAMES[prob]}")
    return (f'<div class="col fade" style="--i:{i}; gap:2px"><p class="txt" style="font-size:24px; line-height:1.4; color:var(--ink)">{NAMES[prob]}</p>'
            f'{chart_block(svg, W, H, xs, xpos, ymax, steps=2)}</div>')


PARAMS = [
    ("p_alpha", "alpha", "u_trap_20x20", [0, 1, 5], ["بدون فرومون", "<bdi>Main.py</bdi>", "فرومون غالب"],
     "⟨α⟩: مقدار کم یعنی سرگردانی، مقدار زیاد یعنی همگرایی زودهنگام", "در تله‌ی ⟨U⟩ بهترین مقدار ⟨α=0.5⟩ است (۱۸٪)؛ با ⟨α=0⟩ تنها ۴٪ مورچه‌ها می‌رسند و از ⟨α=2⟩ به بعد فاصله از ۹۰٪ فراتر می‌رود. در ۳۰×۳۰ هیچ مقداری از ⟨α⟩ به یافتن مسیر نمی‌انجامد.", "آلفا وزن فرومون است. سه کلونی روی تله‌ی U با سه مقدار آلفا کنار هم اجرا می‌شوند. با آلفای صفر فرومون نقشی ندارد و مورچه‌ها فقط با فاصله حرکت می‌کنند؛ تقریباً همه در تله گیر می‌کنند و تنها چهار درصد به مقصد می‌رسند. با آلفای پنج، اختلاف کوچک فرومون به اختلاف بزرگ احتمال تبدیل می‌شود و همه به دنبال نخستین مسیر یافته‌شده می‌روند. نمودارهای سمت چپ آلفا را از صفر تا ده روی دو مسئله‌ی سخت نشان می‌دهند: در تله‌ی U بهترین مقدار ۰٫۵ است و در جدول ۳۰ در ۳۰ هیچ مقداری از آلفا کمک نمی‌کند، چون مشکل آنجا حذف مورچه‌ها در بن‌بست است."),
    ("p_beta", "beta", "u_trap_20x20", [0, 2, 5], ["بدون فاصله", "<bdi>Main.py</bdi>", "حرکت حریصانه"],
     "⟨β⟩: فاصله راهنمای خوبی است، مگر در حضور تله", "در ۳۰×۳۰ فقط ⟨β⟩ بزرگ مسیر می‌یابد: با ⟨β=10⟩ در همه‌ی اجراها و با ⟨β=15⟩ تنها ۸٪ طولانی‌تر از بهینه. در تله‌ی ⟨U⟩ بهترین مقدار ⟨β=2⟩ است و مقادیر بزرگ‌تر مورچه‌ها را به داخل تله می‌کشند.", "بتا وزن فاصله تا مقصد است. با بتای صفر مورچه‌ها تقریباً بدون جهت حرکت می‌کنند و مسیرها بسیار طولانی می‌شوند. در بازه‌ی گسترده دو رفتار متفاوت می‌بینیم: در جدول ۳۰ در ۳۰، بتای بزرگ مورچه‌ها را مستقیم به سمت مقصد می‌برد و احتمال گیر افتادن در بن‌بست را کم می‌کند؛ با بتای ده در همه‌ی اجراها مسیر پیدا شد و با بتای پانزده فاصله به هشت درصد رسید. اما در تله‌ی U، که فاصله گمراه‌کننده است، بهترین مقدار همان دو است و مقادیر بزرگ‌تر مورچه‌ها را بیشتر به داخل تله می‌کشند."),
    ("p_rho", "evaporation_rate", "u_trap_20x20", [0.1, 0.5, 0.9], ["تبخیر کم", "<bdi>Main.py</bdi>", "تبخیر زیاد"],
     "⟨ρ⟩: تبخیر زیاد یعنی فراموشی سریع مسیرهای جایگزین", "در تله‌ی ⟨U⟩ تبخیر کم ⟨(0.01 تا 0.1)⟩ فاصله را به ۱۱ تا ۱۴٪ می‌رساند و ⟨ρ=0.99⟩ آن را به ۱۳۵٪. در ۳۰×۳۰ تبخیر اثری ندارد، زیرا هیچ مورچه‌ای به مقصد نمی‌رسد که فرومونی بر جای بگذارد.", "رو نرخ تبخیر است. با روی بزرگ تقریباً همه‌ی فرومون قبلی در هر تکرار پاک می‌شود و فقط مسیرهای همان تکرار اهمیت دارند؛ پس کلونی زود روی یک مسیر متمرکز می‌شود. با روی کوچک مسیرهای قبلی دیرتر فراموش می‌شوند و کلونی فرصت بیشتری برای یافتن مسیر کوتاه‌تر دارد. در تله‌ی U، با رو بین ۰٫۰۱ تا ۰٫۱ فاصله به یازده تا چهارده درصد می‌رسد و با ۰٫۹۹ به ۱۳۵ درصد. در جدول ۳۰ در ۳۰ تبخیر هیچ اثری ندارد، چون اصلاً فرومونی اضافه نمی‌شود."),
    ("p_ants", "ants", "random_30x30", [10, 100, 1000], ["<bdi>Main.py</bdi>", "ده برابر", "صد برابر"],
     "تعداد مورچه: با ۱۰۰۰ مورچه، سخت‌ترین مسئله هم حل می‌شود", "در ۳۰×۳۰ نخستین مسیر با ۲۰ مورچه پیدا می‌شود، با ۵۰۰ مورچه همه‌ی اجراها موفق‌اند و با ۱۰۰۰ مورچه ۸۰٪ اجراها بهینه‌اند. در تله‌ی ⟨U⟩ از ۵۰۰ مورچه به بعد همه‌ی اجراها بهینه‌اند.", "اینجا سه کلونی روی سخت‌ترین مسئله، یعنی موانع تصادفی ۳۰ در ۳۰، کنار هم اجرا می‌شوند: با ده، صد و هزار مورچه. با ده مورچه، تنظیم Main.py، هیچ مورچه‌ای به مقصد نمی‌رسد. با صد مورچه در بیشتر اجراها مسیری پیدا می‌شود. با هزار مورچه تقریباً همیشه کوتاه‌ترین مسیر پیدا می‌شود: در آزمایش پایتون، ده اجرا از ده اجرا مسیر یافتند، هشت اجرا جواب بهینه دادند و میانگین فاصله پنج درصد بود. دلیلش این است که با مورچه‌های بیشتر، احتمال اینکه دست‌کم چند مورچه از بن‌بست‌ها عبور کنند و فرومون بگذارند بسیار بالا می‌رود. هزینه‌اش زمان است: یک اجرای هزار مورچه‌ای چند صد برابر کندتر از ده مورچه است."),
]
for sid, sw, prob, vals, names, title, finding, notes in PARAMS:
    sym, key = SWEEP_SYM[sw], SWEEP_KEY[sw]
    P = PROBS[prob]
    cell = 300 // max(P["rows"], P["cols"])
    ems, cards = [], []
    for j, (v, nm) in enumerate(zip(vals, names)):
        o = dict(MAIN, **{key: v})
        skey = f"{key}{num(float(v)) if key == 'rho' else v}"
        st = live_set(prob, skey, o, (f'<bdi dir="ltr">{sym} = {num(v)}</bdi>' if key != "ants" else f"{fd(v)} مورچه"), nm)
        e, eh = embed(1920 - 128 - 340 - j * 362, TOP, 340, prob, [st], cell, ms=100, hold=2600, title_px=30)
        ems.append(e)
        s_ = wstat(prob, sw, v)
        cards.append(f'<div class="card rise" style="--i:{3 + j}; width:340px; padding:16px 20px; gap:2px">'
                     f'<p class="txt" style="font-size:27px; color:var(--ink)">فاصله تا بهینه: <b class="amber">{gap_txt(s_)}</b></p>'
                     f'<p class="txt" style="font-size:27px; color:var(--ink)">نرخ رسیدن: <b style="color:var(--teal)">{fd(round(s_["succ"]))}٪</b></p></div>')
    charts = "".join(wide_block(p, sw, 440, 112, 0.2 * k, 5 + k) for k, p in enumerate(HARD))
    add(sid, f"""{head(f"اثر پارامتر · {NAMES[prob]}", title)}
{"".join(ems)}
<div class="row" style="gap:40px; align-items:flex-start">
<div class="col" style="width:1066px; gap:14px">
<div style="height:{eh}px"></div>
<div class="row" style="gap:22px">{"".join(cards)}</div>
</div>
<div class="col grow" style="gap:8px">
<p class="small" style="color:var(--muted)">کارت‌ها: میانگین ده اجرای کد پایتون · نمودارها: بازه‌ی گسترده روی دو مسئله‌ی سخت</p>
{charts}
<p class="small rise" style="--i:8; color:var(--soft)">{finding}</p>
</div></div>""", notes)

# ====================================================================== 26 Q and iterations, wide range
blocks = []
for k, (sw, ttl) in enumerate([("Q", "⟨Q⟩ · مقدار فرومون"), ("iterations", "تعداد تکرار")]):
    for m, p in enumerate(HARD):
        svg, ymax, xs, xpos = wide_chart(p, sw, W=640, H=120, delay=0.2 * (2 * k + m), label=f"اثر {ttl} روی {NAMES[p]}")
        blocks.append(f'<div class="col fade" style="--i:{2 + 2 * k + m}; gap:2px"><p class="txt" style="font-size:26px; line-height:1.4; color:var(--ink)">{ttl} · {NAMES[p]}</p>'
                      f'{chart_block(svg, 640, 120, xs, xpos, ymax, steps=2)}</div>')
add("p_q_iters", f"""{head("اثر پارامتر · بازه‌ی گسترده روی دو مسئله‌ی سخت", "⟨Q⟩ متوسط بهتر است؛ افزایش تکرار به‌تنهایی کافی نیست")}
<div style="display:grid; grid-template-columns:740px 740px; gap:14px 64px">{blocks[1]}{blocks[0]}{blocks[3]}{blocks[2]}</div>
{legend(WIDE_LEGEND + [("#E3D9CA", "مقدار ⟨Main.py⟩", "band")], i=6)}
<p class="small rise" style="--i:7; color:var(--soft)">در تله‌ی ⟨U⟩ بهترین مقدار ⟨Q=1⟩ است (۳۱٪) و ⟨Q=10000⟩ فاصله را به ۱۱۸٪ می‌رساند. افزایش تکرار تا ۵۰۰ فاصله‌ی تله‌ی ⟨U⟩ را تغییر نمی‌دهد (۴۲٪)، اما در ۳۰×۳۰ احتمال یافتن مسیر را به ۷۰٪ می‌رساند، زیرا مورچه‌ها فرصت بیشتری برای عبور از بن‌بست‌ها دارند.</p>""", "دو پارامتر دیگر در بازه‌ی گسترده. Q مقدار فرومونی است که هر مورچه اضافه می‌کند. Q خیلی بزرگ باعث می‌شود نخستین مسیر بلافاصله غالب شود و Q خیلی کوچک باعث می‌شود فرومون اثری نداشته باشد؛ در تله‌ی U بهترین مقدار یک بود. تعداد تکرار جالب است: در تله‌ی U از ده تا پانصد تکرار فاصله در ۴۲ درصد ثابت می‌ماند، چون کلونی در همان تکرارهای اول روی یک مسیر متمرکز می‌شود. اما در جدول ۳۰ در ۳۰ تکرار بیشتر یعنی تعداد بیشتری مورچه در کل، و با پانصد تکرار در هفت اجرا از ده اجرا مسیری پیدا شد.")

# ====================================================================== 27 tuned
import csv as _csv
tvb = list(_csv.DictReader(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "tuned_vs_baseline.csv"), encoding="utf-8")))
def tstat(cfg, p):
    rs = [r for r in tvb if r["config"] == cfg and r["problem"] == p]
    f = [r for r in rs if r["found"] == "1"]
    return (sum(float(r["gap_pct"]) for r in f) / len(f) if f else None), 100 * len(f) / len(rs)
tb = []
tl = []
order27 = ["wall_gap_15x15", "u_trap_20x20", "random_20x20", "random_30x30"]
bw27, rh27 = 520, 120
for i, p in enumerate(order27):
    y = i * rh27
    for j, (cfg, color) in enumerate((("baseline", "#CDB494"), ("tuned", TEAL))):
        g, f = tstat(cfg, p)
        yy = y + j * 44
        if g is not None:
            w = bw27 * min(g, 70) / 70
            tb.append(f'<rect x="0" y="{yy}" width="{w:.0f}" height="36" rx="5" fill="{color}"><animate attributeName="width" dur="{1.6 + 0.3 * j:.1f}s" values="0;0;{w:.0f}" keyTimes="0;{0.3 + 0.1 * i:.2f};1"/></rect>')
            txt = f"{fd(round(g, 1))}٪" + ("" if f == 100 else f" · موفق در {fd(round(f))}٪ اجراها")
        else:
            txt = "مسیری یافت نشد"
        tl.append(lbl(bw27 + 16, yy - 2, 300, txt, 26, "var(--ink)", "left"))
    tl.append(lbl(bw27 + 330, y + 18, 330, NAMES[p], 26, "var(--soft)", "right"))
add("tuned", f"""{head("بهترین ترکیب پیدا شده", "تنظیم مناسب پارامترها: کاهش فاصله تا بهینه از ۶۲٪ به ۳ تا ۱۰٪")}
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:16px; width:1180px">
{legend([("#CDB494", "تنظیم ⟨Main.py⟩: ⟨α=1، β=2، ρ=0.5، Q=100⟩، ۱۰ مورچه", "band"), (TEAL, "تنظیم پیشنهادی: ⟨α=0.5، β=3، ρ=0.1، Q=10⟩، ۴۰ مورچه", "band")], i=2)}
<div style="position:relative; width:1180px; height:{4 * rh27}px; direction:ltr">
<div style="position:absolute; left:0px; top:6px; width:{bw27}px; height:{4 * rh27}px"><svg aria-label="فاصله تا بهینه با دو تنظیم" width="{bw27}" height="{4 * rh27}" viewBox="0 0 {bw27} {4 * rh27}">{"".join(tb)}</svg></div>
{"".join(tl)}
</div></div>
<div class="col grow" style="gap:20px">
<div class="card rise" style="--i:4"><h3>هزینه‌ی محاسباتی</h3><p class="d">با چهار برابر شدن تعداد مورچه‌ها، زمان هر اجرا نیز چند برابر می‌شود.</p></div>
<div class="card rise" style="--i:5"><h3>محدودیت باقی‌مانده</h3><p class="d">در جدول ۳۰×۳۰ تنها در ۸ اجرا از ۱۰ اجرا مسیری یافت شد و طول آن به‌طور میانگین ۳۳٪ بیشتر از بهینه بود.</p></div>
</div></div>""",
    "اگر بهترین مقدار هر پارامتر را با هم بگذاریم، یعنی آلفای ۰٫۵، بتای ۳، روی ۰٫۱، Q ده و ۴۰ مورچه، نتیجه خیلی بهتر می‌شود. در دیوار با شکاف از ۶۲ درصد به ۳٫۵ درصد، در تله‌ی U از ۴۲ به ۱۰ و در موانع تصادفی ۲۰ در ۲۰ از ۶۲ به ۴٫۷ درصد. جدول ۳۰ در ۳۰ هم در هشت اجرا از ده اجرا حل شد. هزینه‌اش این است که هر اجرا حدود سه و نیم برابر طول می‌کشد.")

# ====================================================================== 28 limits
def lim(i, color, title, txt, nb):
    return (f'<div class="card rise" style="--i:{i}; flex:1"><p class="big" style="font-size:80px; color:var(--{color})">{nb}</p>'
            f'<h3>{title}</h3><p class="d">{txt}</p></div>')
add("limits", f"""{head("آنچه در آزمایش‌ها دیدیم", "چهار ضعف که با تنظیم پارامترها به‌طور کامل برطرف نمی‌شوند")}
<div class="row" style="gap:24px; align-items:stretch">
{lim(2, "coral", "حذف مورچه در بن‌بست", "مورچه به خانه‌ی قبلی بازنمی‌گردد؛ در جدول ۳۰×۳۰ با تنظیم ⟨Main.py⟩ هیچ مورچه‌ای به مقصد نرسید.", "۰٪")}
{lim(3, "glow", "همگرایی زودهنگام", "همه‌ی مورچه‌های موفق فرومون اضافه می‌کنند و نخستین مسیر یافته‌شده زود غالب می‌شود؛ افزایش تکرار تأثیر چندانی ندارد.", "۴۲٪")}
{lim(4, "violet", "کف فرومون ناقص", "کد جدید فرومون صفر را به ⟨0.01⟩ برمی‌گرداند، اما همسایه را با مختصات نادرست بررسی می‌کند و پس از هر گام کل جدول را پیمایش می‌کند؛ در جدول یک‌سطری نیز خطا می‌دهد.", "×۸۷")}
{lim(5, "teal", "حافظه‌ی تاریخچه", "پس از هر گام یک نسخه‌ی کامل از فرومون ذخیره می‌شود؛ در تله‌ی ⟨U⟩ با ۵۰ تکرار حدود ۴۲۸ مگابایت.", "۴۲۸")}
</div>
<p class="txt fade" style="--i:7">اعداد بالای کارت‌ها: نرخ رسیدن مورچه‌ها در ۳۰×۳۰ · فاصله تا بهینه در تله‌ی ⟨U⟩ · کندشدن اجرا · مصرف حافظه بر حسب مگابایت</p>""",
    "این‌ها ضعف‌هایی است که در آزمایش‌ها دیدیم و با تنظیم پارامترها به‌طور کامل برطرف نمی‌شوند. اول، مورچه‌ای که در بن‌بست گیر کند حذف می‌شود و در جدول‌های بزرگ تقریباً همه‌ی مورچه‌ها از دست می‌روند. دوم، همگرایی زودهنگام، چون همه‌ی مسیرهای موفق تقویت می‌شوند و نخستین مسیر خیلی زود غالب می‌شود. سوم، کف فرومون که در نسخه‌ی جدید کد دوباره اضافه شده: هدفش درست است، یعنی فرومون صفر نشود، ولی خانه‌ی همسایه را از روی مقدار خانه می‌سازد نه از روی سطر و ستون، پس خانه‌های اشتباهی را بررسی می‌کند. علاوه بر این بعد از هر گام هر مورچه کل جدول را پیمایش می‌کند و اجرا را تا ۸۷ برابر کند کرده، و در جدولی که فقط یک سطر یا یک ستون دارد خطای IndexError می‌دهد. چهارم، ثبت تاریخچه برای نمایش حافظه‌ی زیادی مصرف می‌کند. برای هر کدام آزمون خودکار نوشته‌ایم.")

# ====================================================================== 29 pros, cons, complexity
def pc(color, items, i0):
    return "".join(f'<div class="row slide" style="--i:{i0 + k}; gap:14px; align-items:baseline"><p class="d" style="font-size:25px; line-height:1.4; color:var(--{color}); font-weight:600; flex:none">{"+" if color == "teal" else "−"}</p><p class="d" style="font-size:25px; line-height:1.4">{t}</p></div>'
                   for k, t in enumerate(items))
PROS = ["قاعده‌های ساده و محلی؛ پیاده‌سازی و توضیح آن آسان است.",
        "مورچه‌ها مستقل‌اند و می‌توان آن‌ها را به‌صورت موازی اجرا کرد.",
        "با تغییر نقشه، فرومون به‌تدریج مسیر جدیدی را تقویت می‌کند.",
        "برای مسائل دشوارتر مانند فروشنده‌ی دوره‌گرد نیز به کار می‌رود."]
CONS = ["یافتن کوتاه‌ترین مسیر تضمین نمی‌شود و نتیجه‌ی هر اجرا متفاوت است.",
        "شش پارامتر شامل ⟨α⟩، ⟨β⟩، ⟨ρ⟩، ⟨Q⟩، تعداد مورچه و تعداد تکرار باید تنظیم شوند.",
        "در جدول بدون وزن، ⟨BFS⟩ سریع‌تر است و همیشه جواب بهینه می‌دهد.",
        "در این پیاده‌سازی، مورچه‌ی گرفتار در بن‌بست حذف می‌شود."]
CX = [("حرکت مورچه‌ها در یک تکرار", "O(m·L²)", "O(m·L)"),
      ("تبخیر و افزودن فرومون", "O(n + m·L)", "O(n)"),
      ("کف فرومون و ثبت تاریخچه (کد فعلی)", "O(m·L·n)", "O(I·m·L·n)"),
      ("کل اجرا", "O(I·m·L·n)", "O(I·m·L·n)"),
      ("⟨BFS⟩ برای مقایسه", "O(n)", "O(n)")]
rows = "".join(f'<tr{" style=\"font-weight:600\"" if k == 3 else ""}><td>{a}</td><td>⟨{b}⟩</td><td>⟨{c}⟩</td></tr>' for k, (a, b, c) in enumerate(CX))
add("pros_cons", f"""{head("مزایا، معایب و پیچیدگی", "ارزیابی کلی الگوریتم و هزینه‌ی اجرای کد پروژه")}
<div class="row" style="gap:28px; align-items:stretch">
<div class="card rise" style="--i:2; flex:1; gap:8px; padding:24px 30px"><h3 style="color:var(--teal); font-size:36px">مزایا</h3>{pc("teal", PROS, 3)}
<h3 style="color:var(--coral); font-size:36px; margin-top:8px">معایب</h3>{pc("coral", CONS, 7)}</div>
<div class="card rise" style="--i:3; flex:1.1; gap:14px; padding:24px 30px"><h3 style="font-size:36px">پیچیدگی زمانی و فضایی</h3>
<table class="tbl" style="font-size:25px"><tr><th>بخش</th><th>زمان</th><th>حافظه</th></tr>{rows}</table>
<p class="d" style="font-size:23px">⟨n⟩ تعداد خانه‌ها، ⟨m⟩ تعداد مورچه‌ها، ⟨I⟩ تعداد تکرارها و ⟨L⟩ طول مسیر یک مورچه (حداکثر ⟨n⟩) است. بررسی خانه‌های دیده‌شده در یک فهرست انجام می‌شود و هر گام ⟨O(L)⟩ زمان می‌برد.</p></div>
</div>""",
    "این اسلاید ارزیابی کلی الگوریتم است. مزایا: قاعده‌ها ساده و محلی‌اند، مورچه‌ها مستقل‌اند و می‌شود موازی اجرایشان کرد، اگر نقشه عوض شود فرومون کم‌کم مسیر جدید را تقویت می‌کند، و همین ایده برای مسائل سخت‌تری مثل فروشنده‌ی دوره‌گرد هم استفاده می‌شود. معایب: تضمینی برای کوتاه‌ترین مسیر نیست و هر اجرا نتیجه‌ی متفاوتی می‌دهد، پارامترهای زیادی باید تنظیم شوند، و برای جدول بدون وزن جست‌وجوی سطح‌اول یا BFS در زمان O(n) همیشه جواب بهینه را می‌دهد. پیچیدگی: n تعداد خانه‌ها، m تعداد مورچه‌ها، I تعداد تکرارها و L طول مسیر یک مورچه است. هر گام مورچه به خاطر جست‌وجو در فهرست خانه‌های دیده‌شده O(L) زمان می‌برد، پس حرکت مورچه‌ها در هر تکرار O(m ضرب در L به توان دو) است. در کد فعلی، کف فرومون بعد از هر گام کل جدول را می‌گردد و تاریخچه بعد از هر گام یک نسخه‌ی کامل فرومون ذخیره می‌کند؛ برای همین کل اجرا از مرتبه‌ی I ضرب در m ضرب در L ضرب در n می‌شود، هم در زمان و هم در حافظه.")

# ====================================================================== 29 tests
add("tests", f"""{head("آزمون‌ها", "۴۳ آزمون خودکار: ۳۲ موفق، ۱۱ شکست مورد انتظار")}
<div class="row" style="gap:72px; align-items:center">
<div class="col" style="width:440px; gap:6px; align-items:flex-end">
<p class="big" style="font-size:200px; line-height:1; color:var(--teal)">۳۲</p>
<p class="lead">آزمون موفق از ۴۳ آزمون</p>
<p class="code rise" style="--i:6; font-size:24px; padding:14px 22px">python -m pytest -q</p>
</div>
<div class="col grow" style="gap:18px">
<div class="row slide" style="--i:2; gap:22px; align-items:center"><p class="chip teal" style="width:72px; text-align:center">۱۲</p><p class="txt"><b class="ink">⟨Problem⟩:</b> ابعاد نامعتبر، محدوده‌ی شروع و مقصد، دیوارها، همسایه‌ها و فاصله‌ی منهتن</p></div>
<div class="row slide" style="--i:3; gap:22px; align-items:center"><p class="chip" style="width:72px; text-align:center">۴</p><p class="txt"><b class="ink">⟨Ant⟩:</b> حالت اولیه، حرکت مجاز و رد حرکت به دیوار یا بیرون جدول</p></div>
<div class="row slide" style="--i:4; gap:22px; align-items:center"><p class="chip violet" style="width:72px; text-align:center">۲۱</p><p class="txt"><b class="ink">⟨ACO⟩:</b> فرمول تبخیر و تقویت، کف فرومون، اعتبار مسیر، مقصد غیرقابل‌دسترس و تکرارپذیری با ⟨seed⟩</p></div>
<div class="row slide" style="--i:5; gap:22px; align-items:center"><p class="chip coral" style="width:72px; text-align:center">۶</p><p class="txt"><b class="ink">تاریخچه و نمایش:</b> ثبت هر تکرار و اجرای بدون خطای ⟨visualization.py⟩</p></div>
<p class="small fade" style="--i:7">۱۱ آزمون عمداً به‌عنوان شکست مورد انتظار ⟨(xfail)⟩ علامت خورده‌اند و ضعف‌های شناخته‌شده را ثبت می‌کنند: شرط محدوده‌ی شروع و مقصد (۵)، صفر شدن فرومون (۲)، کف فرومون (۲)، حذف مورچه در بن‌بست (۱) و حافظه‌ی تاریخچه (۱).</p>
</div></div>""",
    "برای همه‌ی بخش‌های کد آزمون خودکار نوشتیم: ۴۳ آزمون که با یک دستور pytest اجرا می‌شوند. ۳۲ آزمون موفق‌اند. ۱۱ آزمون عمداً به‌عنوان شکست مورد انتظار علامت خورده‌اند و ضعف‌های شناخته‌شده را ثبت می‌کنند؛ مثلاً اینکه شرط محدوده‌ی شروع با and نوشته شده و شروعی مثل پنجاه و صفر در جدول ده در ده پذیرفته می‌شود، یا اینکه کف فرومون در جدول یک‌سطری خطا می‌دهد. اگر این ضعف‌ها برطرف شوند، همین آزمون‌ها خودشان موفق می‌شوند.")

# ====================================================================== 30 live lab
lab_em, lab_h = embed(128, TOP + 10, 520, "random_20x20",
                      [live_set("random_20x20", "main", MAIN, "تنظیم <bdi>Main.py</bdi>"),
                       live_set("random_20x20", "tuned", TUNED, "تنظیم پیشنهادی")], cell=21, ms=90, hold=2200)
add("lab", f"""{head("آزمایشگاه زنده", "اجرای زنده با پارامترهای دلخواه")}
{lab_em}
<div class="col" style="width:1080px; gap:22px; align-self:flex-end">
<p class="lead rise" style="--i:2">همین الگوریتم در یک صفحه‌ی وب اجرا می‌شود؛ می‌توان پارامترها را حین اجرا تغییر داد، دیوار اضافه کرد و اثر را بلافاصله در نمودارها دید.</p>
<p class="rise" style="--i:3; font-size:30px"><a href="{LAB_URL}" style="color:var(--glow)">باز کردن آزمایشگاه زنده</a></p>
<div class="row slide" style="--i:4; gap:20px; align-items:center"><p class="chip teal">۱</p><p class="txt">در تله‌ی ⟨U⟩، مقدار ⟨ρ⟩ را از ⟨0.5⟩ به ⟨0.1⟩ کاهش دهید؛ مسیر کوتاه‌تر می‌شود.</p></div>
<div class="row slide" style="--i:5; gap:20px; align-items:center"><p class="chip">۲</p><p class="txt">با صفر کردن ⟨α⟩، گرفتار شدن مورچه‌ها در تله را مشاهده کنید.</p></div>
<div class="row slide" style="--i:6; gap:20px; align-items:center"><p class="chip violet">۳</p><p class="txt">در بخش «آزمون یک پارامتر»، تعداد مورچه‌ها را روی موانع ۳۰×۳۰ تا ۱۰۰۰ افزایش دهید.</p></div>
<div class="row slide" style="--i:7; gap:20px; align-items:center"><p class="chip coral">۴</p><p class="txt">با کلیک روی جدول دیوار جدیدی بسازید و یافتن مسیر جایگزین را مشاهده کنید.</p></div>
</div>""",
    "برای اینکه اثر پارامترها را زنده ببینیم، همین الگوریتم را با همان قاعده‌ها در یک صفحه‌ی وب هم ساختیم و میانگین نتیجه‌هایش به نسخه‌ی پایتون نزدیک است. در ارائه لینک را باز می‌کنیم و چند آزمایش را جلوی شما انجام می‌دهیم: کم کردن تبخیر در تله‌ی U، صفر کردن آلفا، و افزایش تعداد مورچه‌ها روی جدول ۳۰ در ۳۰. پیشنهاد شما هم برای امتحان کردن پارامتر دیگر استقبال می‌شود.")

# ====================================================================== 31 conclusion
add("conclusion", f"""{head("جمع‌بندی", "سه نتیجه‌ی اصلی پروژه")}
<div class="row" style="gap:28px; align-items:stretch">
<div class="card rise" style="--i:2; flex:1"><p class="big" style="font-size:72px">۱</p><h3>تعادل اکتشاف و بهره‌برداری</h3><p class="d">مقادیر کم ⟨α⟩ و ⟨ρ⟩ قدرت اکتشاف کلونی را حفظ می‌کنند؛ در این پیاده‌سازی ⟨α=0.5⟩ و ⟨ρ=0.1⟩ بهترین نتیجه را دادند.</p></div>
<div class="card rise" style="--i:3; flex:1"><p class="big" style="font-size:72px">۲</p><h3>هیوریستیک فاصله، کمک است نه راه‌حل</h3><p class="d">⟨β⟩ بزرگ در جدول‌های تصادفی مفید است، اما در تله‌ی ⟨U⟩ مورچه‌ها را گمراه می‌کند.</p></div>
<div class="card rise" style="--i:4; flex:1"><p class="big" style="font-size:72px">۳</p><h3>تنظیم پارامترها جای اصلاح الگوریتم را نمی‌گیرد</h3><p class="d">جدول ۳۰×۳۰ فقط با ⟨β⟩ بسیار بزرگ یا صدها مورچه حل می‌شود؛ ریشه‌ی مشکل حذف مورچه‌ها در بن‌بست است و این راه‌حل هزینه‌ی محاسباتی را بسیار بالا می‌برد.</p></div>
</div>
<p class="pop" style="--i:6; font-family:var(--head); font-size:80px; line-height:1.2; color:var(--glow); align-self:center">پرسش و پاسخ</p>""",
    "سه نکته‌ی اصلی: اول، پارامترها تعادل بین امتحان کردن راه‌های تازه و دنبال کردن راه‌های قبلی را تعیین می‌کنند و در این کد آلفای ۰٫۵ و روی ۰٫۱ بهترین بودند. دوم، هیوریستیک فاصله کمک بزرگی است ولی جایی که گمراه‌کننده باشد، مثل تله، ضرر هم می‌زند. سوم، تنظیم پارامتر جای اصلاح الگوریتم را نمی‌گیرد؛ جدول ۳۰ در ۳۰ فقط با بتای بسیار بزرگ یا صدها مورچه حل می‌شود، چون مورچه‌ها در بن‌بست‌ها حذف می‌شوند. ممنون از توجهتان؛ آماده‌ی سؤال هستیم.")


# ====================================================================== 33 sources
REFS = [
    ('S. Goss, S. Aron, J.-L. Deneubourg, J. M. Pasteels, "Self-organized shortcuts in the Argentine ant",', "Naturwissenschaften, 76:579–581, 1989."),
    ('M. Dorigo, V. Maniezzo, A. Colorni, "Ant System: Optimization by a colony of cooperating agents",', "IEEE Trans. Systems, Man, and Cybernetics – Part B, 26(1):29–41, 1996."),
    ('M. Dorigo, L. M. Gambardella, "Ant Colony System: A cooperative learning approach to the traveling salesman problem",', "IEEE Trans. Evolutionary Computation, 1(1):53–66, 1997."),
    ('T. Stützle, H. H. Hoos, "MAX–MIN Ant System",', "Future Generation Computer Systems, 16(8):889–914, 2000."),
    ("M. Dorigo, T. Stützle, Ant Colony Optimization,", "MIT Press, 2004."),
    ('M. Dorigo, "Ant colony optimization",', "Scholarpedia, 2(3):1461, 2007."),
    ('"Introduction to Ant Colony Optimization",', "GeeksforGeeks (geeksforgeeks.org)."),
    ("Project code: Path-Finding-with-ACO,", "github.com/BigMM06/Path-Finding-with-ACO"),
]
refs = "".join(
    f'<div class="row slide" style="--i:{2 + k}; flex-direction:row; gap:20px; align-items:baseline; direction:ltr">'
    f'<p class="d" style="flex:none; width:36px; text-align:left; color:var(--amber); font-weight:600">{k + 1}.</p>'
    f'<p class="d" style="text-align:left; font-size:25px; line-height:1.45">{a} <i style="color:var(--muted)">{b}</i></p></div>'
    for k, (a, b) in enumerate(REFS))
add("sources", f"""{head("منابع", "مقاله‌ها و کتاب‌هایی که الگوریتم و فرمول‌ها بر پایه‌ی آن‌هاست")}
<div class="card rise" style="--i:1; gap:14px; padding:28px 40px">{refs}</div>""",
    "منابع اصلی ما این‌هاست: مقاله‌ی گاس و همکاران درباره‌ی میان‌بُر زدن مورچه‌های آرژانتینی که ایده‌ی اولیه از آن آمده، مقاله‌ی سیستم مورچه‌ی دوریگو که الگوریتم پروژه‌ی ما همان است، دو نسخه‌ی بهبودیافته یعنی سیستم کلونی مورچه و سیستم مورچه‌ی بیشینه-کمینه، کتاب دوریگو و اشتوتسله، و مقاله‌ی GeeksforGeeks که فرمول‌ها و مقادیر پارامترهای پروژه با آن یکسان است. کد پروژه هم در گیت‌هاب است.")

# ====================================================================== 32 thanks
cards = "".join(f'<div class="card pop" style="--i:{4 + i}; flex:1; align-items:center; text-align:center"><p class="txt" style="font-size:32px; color:var(--ink); text-align:center">{n}</p></div>'
                for i, n in enumerate(TEAM))
add("thanks", f"""<div class="col" style="flex:1; align-items:center; justify-content:center; gap:34px">
<div class="rise" style="--i:0">{logo(210)}</div>
<p class="eyebrow rise" style="--i:1">دانشگاه اراک</p>
<h1 class="rise" style="--i:2; font-family:var(--head); font-weight:400; font-size:110px; line-height:1.15; color:var(--glow)">سپاس از توجه شما</h1>
<p class="lead rise" style="--i:3">مسیریابی با کلونی مورچه‌ها</p>
<div class="row" style="gap:24px; width:1500px; align-items:stretch">{cards}</div>
<p class="chip teal pop" style="--i:8">استاد: {PROF}</p>
</div>""",
    "از استاد گرامی، مجید سپهوند، و از همه‌ی شما برای توجهتان سپاسگزاریم.")


# ====================================================================== write
RLI_, PDI_ = "\u2067", "\u2069"
PERSIAN = re.compile("[\u0600-\u06FF]")
BLOCK = re.compile(r"<(p|h1|h2|h3|td|th|aside)\b([^>]*)>(.*?)</\1>", re.S)


def rtl_blocks(html_):
    """Slides lays text out left-to-right, so each Persian block is wrapped in a
    right-to-left isolate: words, numbers and Latin names then keep their order."""
    def fix(m):
        tag, attrs, inner = m.groups()
        if 'class="code' in attrs or not PERSIAN.search(inner):
            return m.group(0)
        return f"<{tag}{attrs}>{RLI_}{inner}{PDI_}</{tag}>"
    # live embeds hold their own page and script: leave them untouched
    parts = re.split(r"(<x-embed\b.*?</x-embed>)", html_, flags=re.S)
    return "".join(p if p.startswith("<x-embed") else BLOCK.sub(fix, p) for p in parts)


def main():
    sd = os.path.join(OUT, "project", "slides")
    os.makedirs(sd, exist_ok=True)
    ids = []
    for n_, (sid, body, notes, cls) in enumerate(SLIDES, 1):
        ids.append(sid)
        c = f' class="{cls}"' if cls else ""
        htmls = f'<section id="{sid}"{c}>\n{body}\n<p class="pg">{n_} / {len(SLIDES)}</p>\n<aside>{notes}</aside>\n</section>\n'
        htmls = rtl_blocks(fa(htmls))
        open(os.path.join(sd, sid + ".html"), "w", encoding="utf-8").write(htmls)
    json.dump(ids, open(os.path.join(OUT, "order.json"), "w"))
    print(len(ids), "slides:", " ".join(ids))


main()
