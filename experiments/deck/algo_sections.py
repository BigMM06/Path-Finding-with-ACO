# Algorithm slides (4, 6-12). Spliced into build_deck.py by patch_sections.py.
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
add("cycle", f"""{head("الگوریتم", "هر تکرار سه مرحله دارد و بعد دوباره از اول")}
<div class="row" style="gap:18px; align-items:stretch">
{step(2, "۱", "teal", "ساخت مسیر", "هر مورچه از شروع قدم‌به‌قدم جلو می‌رود. به خانه‌ای که دیده برنمی‌گردد و اگر راهی نماند کنار گذاشته می‌شود.")}
{arrow(3)}
{step(4, "۲", "coral", "تبخیر", "همه‌ی فرومون‌ها کمی کم می‌شوند: در ⟨(1 − ρ)⟩ ضرب می‌شوند.")}
{arrow(5)}
{step(6, "۳", "violet", "تقویت", "هر مورچه‌ای که رسیده روی مسیرش ⟨Q / L⟩ فرومون می‌گذارد. ⟨L⟩ طول مسیر اوست، پس مسیر کوتاه‌تر سهم بیشتری می‌گیرد.")}
</div>
<div class="fade" style="--i:8; position:relative; width:1664px; height:150px">{loop_svg}
{lbl(532, 70, 600, "تکرار بعدی · به تعداد ⟨iterations⟩ بار", 30, "var(--glow)")}</div>
<p class="small fade" style="--i:9">کوتاه‌ترین مسیری که در کل اجرا دیده شده جواب نهایی است.</p>""",
    "کل الگوریتم یک چرخه‌ی سه مرحله‌ای است. اول هر مورچه یک مسیر می‌سازد. مورچه حافظه دارد و به خانه‌ای که دیده برنمی‌گردد؛ اگر همه‌ی راه‌هایش بسته باشد از آن تکرار کنار گذاشته می‌شود. دوم، فرومون همه‌جا تبخیر می‌شود، یعنی در یک منهای رو ضرب می‌شود. سوم، هر مورچه‌ای که رسیده Q تقسیم بر طول مسیرش فرومون اضافه می‌کند، پس مسیر کوتاه‌تر سهم بیشتری می‌گیرد. بعد تکرار بعدی شروع می‌شود. در اسلایدهای بعد هر بخش را در کد می‌بینیم.")

# ====================================================================== 6 Problem.py
nb = f"""<svg aria-label="همسایه‌های مجاز یک خانه" width="520" height="470" viewBox="0 0 520 470">
<rect x="20" y="100" width="480" height="360" rx="10" fill="{CELL}"/>
<path d="M140 100V460M260 100V460M380 100V460M20 220H500M20 340H500" stroke="#2F2822" stroke-width="3"/>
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
<p class="small rise" style="--i:4; color:var(--soft)">از خانه‌ی زرد فقط چپ و راست مجاز است: بالا بیرون جدول است و پایین دیوار.</p>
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
<path d="{"".join(f"M{k * c7} 0V{5 * c7}M0 {k * c7}H{5 * c7}" for k in range(1, 5))}" stroke="#2F2822" stroke-width="3"/>
<rect x="0" y="{2 * c7}" width="{c7}" height="{c7}" fill="{WALL}"/><rect x="{2 * c7}" y="0" width="{2 * c7}" height="{c7}" fill="{WALL}"/><rect x="{1 * c7}" y="{4 * c7}" width="{2 * c7}" height="{c7}" fill="{WALL}"/>
{cells7}
<circle cx="{4.5 * c7:.0f}" cy="{4.5 * c7:.0f}" r="24" fill="{CORAL}"/>
<circle cx="{0.5 * c7:.0f}" cy="{0.5 * c7:.0f}" r="22" fill="{GLOW}" stroke="{BG}" stroke-width="4"><animateMotion dur="7s" repeatCount="indefinite" path="{mv7}"/></circle>
</svg>"""
add("ant_py", f"""{head("کد · ⟨Ant.py⟩", "مورچه فقط مسیر خودش را به خاطر دارد")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:20px; width:460px">
{ant_svg}
<p class="small rise" style="--i:4; color:var(--soft)">خانه‌های سبز همان فهرست ⟨visited⟩ است. الگوریتم به این خانه‌ها احتمال صفر می‌دهد، پس مسیر دور خودش نمی‌چرخد.</p>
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
<path d="M{c8} 0V{3 * c8}M{2 * c8} 0V{3 * c8}M0 {c8}H{3 * c8}M0 {2 * c8}H{3 * c8}" stroke="#2F2822" stroke-width="3"/>
<rect x="{2 * c8}" y="{c8}" width="{c8}" height="{c8}" fill="{WALL}"/>
{dir_bars(0, 0)}{dir_bars(0, 1)}{dir_bars(0, 2, zero=(1,))}{dir_bars(1, 0)}{dir_bars(1, 1, zero=(3,))}{dir_bars(2, 0)}{dir_bars(2, 1)}{dir_bars(2, 2, zero=(0,))}
</svg>"""
add("init", f"""{head("کد · ⟨ACO.__init__⟩", "شروع: در هر خانه چهار عدد فرومون")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:16px; width:450px">
{init_svg}
{legend([(GLOW, "مقدار ۱", "line"), (CORAL, "صفر: رو به دیوار", "line")], i=5)}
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
<p class="txt rise" style="--i:4">فرومون به هر <b class="ink">جهت</b> تعلق دارد، نه به خانه: آرایه‌ای به اندازه‌ی ⟨rows × columns × 4⟩. همه از ۱ شروع می‌شوند و جهت‌های رو به دیوار صفر می‌شوند.</p>
</div></div>""",
    "در شروع، الگوریتم یک آرایه‌ی سه‌بعدی می‌سازد: برای هر خانه چهار عدد، یکی برای هر جهت حرکت. همه یک هستند، یعنی در ابتدا هیچ جهتی برتری ندارد. فقط جهت‌هایی که به دیوار می‌خورند صفر می‌شوند. در شکل، دیوار خانه‌ی سمت راست وسط است و سه پیکانی که به آن می‌رسند قرمز و صفرند.")

# ====================================================================== 9 rule
def defs(items, i0):
    return "".join(f'<p class="def rise" style="--i:{i0 + k}"><b>⟨{s}⟩</b>  {t}</p>' for k, (s, t) in enumerate(items))
rbars = f"""<svg aria-label="احتمال سه جهت: پایین ۰٫۴۷، چپ ۰٫۲۶، راست ۰٫۲۶" width="380" height="172" viewBox="0 0 380 172">
<rect x="0" y="0" width="380" height="44" rx="6" fill="{AMBER}"><animate attributeName="width" dur="1.6s" values="0;0;380" keyTimes="0;0.3;1"/></rect>
<rect x="0" y="64" width="210" height="44" rx="6" fill="#8A6A4A"><animate attributeName="width" dur="1.8s" values="0;0;210" keyTimes="0;0.35;1"/></rect>
<rect x="0" y="128" width="210" height="44" rx="6" fill="#8A6A4A"><animate attributeName="width" dur="2s" values="0;0;210" keyTimes="0;0.4;1"/></rect></svg>"""
add("rule", f"""{head("کد · ⟨calculate_probability_numerator⟩", "انتخاب خانه‌ی بعدی: ترکیب فرومون و فاصله")}
<p class="formula pop" style="--i:2">P(j) = τⱼ^α · ηⱼ^β  /  Σₖ ( τₖ^α · ηₖ^β )          ηⱼ = 1 / (manhattan(j) + 1)</p>
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:10px; width:700px">
{defs([("P(j)", "احتمال اینکه مورچه از خانه‌ی فعلی به همسایه‌ی j برود"),
       ("τⱼ", "فرومون جهتی که به j می‌رود؛ تجربه‌ی مورچه‌های قبلی"),
       ("ηⱼ", "نزدیکی j به مقصد؛ هرچه فاصله کمتر، بزرگ‌تر"),
       ("α", "توان فرومون: چقدر به تجربه‌ی کلونی اعتماد کنیم"),
       ("β", "توان فاصله: چقدر حریصانه به سمت مقصد برویم"),
       ("Σₖ", "جمع همین عبارت برای همه‌ی همسایه‌های مجاز k، تا جمع احتمال‌ها ۱ شود"),
       ("0", "احتمال خانه‌ای که مورچه قبلاً دیده است")], 3)}
</div>
<div class="col grow" style="gap:16px">
{code(["def calculate_probability_numerator(self, ant, coordinate, move_index):",
       "    # فرومون جهت حرکت، به توان آلفا",
       "    tau = self.pheromones[ant.position][move_index] ** self.alpha",
       "    # نزدیکی به مقصد، به توان بتا",
       "    eta = (1 / (self.problem.manhattan_distance(coordinate) + 1)) ** self.beta",
       "    return tau * eta          # صورت کسر؛ بعداً بر جمع همه تقسیم می‌شود"], focus=(2, 4), size=21, i=3)}
<p class="small rise" style="--i:6; color:var(--soft)">مثال با ⟨α=1⟩ و ⟨β=2⟩ و فرومون برابر: خانه‌ی پایین فاصله‌ی ۵ تا مقصد دارد و چپ و راست فاصله‌ی ۷.</p>
<div style="position:relative; width:900px; height:180px">
<div style="position:absolute; left:0px; top:0px; width:380px; height:172px">{rbars}</div>
{lbl(395, 4, 180, "پایین · <bdi>0.47</bdi>", 28, "var(--ink)", "right", " strong")}{lbl(395, 68, 180, "چپ · <bdi>0.26</bdi>", 28, "var(--ink)", "right", " strong")}{lbl(395, 132, 180, "راست · <bdi>0.26</bdi>", 28, "var(--ink)", "right", " strong")}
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
<path d="{"".join(f"M{k * c10} 0V{5 * c10}" for k in range(1, 6))}{"".join(f"M0 {k * c10}H{6 * c10}" for k in range(1, 5))}" stroke="#2F2822" stroke-width="3"/>
{w10}
{trace(pocket, CORAL, 6)}{trace(good, TEAL, 6)}
<path d="M{px_ - 22:.0f} {py_ - 22:.0f}L{px_ + 22:.0f} {py_ + 22:.0f}M{px_ + 22:.0f} {py_ - 22:.0f}L{px_ - 22:.0f} {py_ + 22:.0f}" stroke="{CORAL}" stroke-width="10" stroke-linecap="round"><animate attributeName="opacity" dur="6s" values="0;0;1;1;0" keyTimes="0;{walk_frac(pocket)};{walk_frac(pocket) + 0.03:.3f};0.97;1" repeatCount="indefinite"/></path>
<circle cx="{(dest10[1] + 0.5) * c10:.0f}" cy="{(dest10[0] + 0.5) * c10:.0f}" r="26" fill="{CORAL}" stroke="{BG}" stroke-width="3"/>
<circle cx="{0.5 * c10:.0f}" cy="{2.5 * c10:.0f}" r="26" fill="{TEAL}" stroke="{BG}" stroke-width="3"/>
{walker(pocket, CORAL, 6)}{walker(good, GLOW, 6)}
</svg>"""
add("build", f"""{head("کد · ⟨ACO.run⟩", "ساخت مسیر: مورچه‌ای که گیر کند حذف می‌شود")}
<div class="row" style="gap:56px; align-items:flex-start">
<div class="col" style="gap:18px; width:{6 * c10}px">
{build_svg}
{legend([(GLOW, "به مقصد رسید", "dot"), (CORAL, "در بن‌بست ماند و حذف شد", "dot")], i=5)}
<p class="small rise" style="--i:6; color:var(--soft)">مورچه‌ی حذف‌شده هیچ فرومونی نمی‌گذارد. در جدول‌های پر از بن‌بست بیشتر مورچه‌ها همین‌طور هدر می‌روند.</p>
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
    bsvg.append(f'<rect x="0" y="{y}" width="{w_ev:.0f}" height="44" rx="6" fill="#8A6A4A"/>'
                f'<rect x="{w_ev:.0f}" y="{y}" width="{w_add:.0f}" height="44" rx="6" fill="{AMBER}">'
                f'<animate attributeName="width" dur="{2.2 + 0.3 * i}s" values="0;0;{w_add:.0f}" keyTimes="0;{0.45 + 0.05 * i:.2f};1"/></rect>')
upd_svg = (f'<svg aria-label="فرومون اضافه‌شده برای مسیرهای ۲۸، ۴۰ و ۵۶ قدمی" width="300" height="168" viewBox="0 0 300 168">'
           + "".join(bsvg) + "</svg>")
add("update", f"""{head("کد · ⟨update_pheromone⟩", "به‌روزرسانی: تبخیر، بعد همه‌ی مورچه‌های رسیده")}
<p class="formula pop" style="--i:2">τ  ←  (1 − ρ) · τ   +   Σₖ  Q / Lₖ</p>
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:10px; width:640px">
{defs([("τ", "فرومون یک جهت در یک خانه"),
       ("ρ", "نرخ تبخیر، بین ۰ و ۱؛ سهمی از فرومون که هر تکرار از بین می‌رود"),
       ("Q", "مقدار ثابتی که هر مورچه پخش می‌کند"),
       ("Lₖ", "طول مسیر مورچه‌ی k؛ مسیر کوتاه‌تر سهم بیشتری می‌گیرد"),
       ("Σₖ", "جمع روی همه‌ی مورچه‌هایی که رسیده‌اند و از این جهت گذشته‌اند")], 3)}
<p class="small" style="color:var(--muted); margin-top:8px">فرومون یک جهت بعد از یک تکرار، شروع از ۱ ⟨(Q=100، ρ=0.5)⟩</p>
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
<p class="txt rise" style="--i:8">هر مسیری که رسیده تقویت می‌شود، حتی اگر خیلی بلند باشد. جهتی که فقط مسیر ۲۸ قدمی از آن گذشته بعد از یک تکرار ⟨4.07⟩ دارد و جهتی که کسی از آن نرفته ⟨0.5⟩: هشت برابر. برای همین کلونی زود روی اولین مسیر قفل می‌شود.</p>
</div></div>""",
    "در این فرمول، تاو فرومون یک جهت است. اول در یک منهای رو ضرب می‌شود؛ رو نرخ تبخیر است و بین صفر و یک. بعد برای هر مورچه‌ای که رسیده و از این جهت گذشته، Q تقسیم بر طول مسیرش اضافه می‌شود. پس مسیر کوتاه‌تر سهم بیشتری می‌گیرد. دو نکته: مسیر بلند هم تقویت می‌شود، فقط کمی کمتر. و با Q برابر صد و فرومون اولیه‌ی یک، اولین مسیری که پیدا شود بعد از یک تکرار هشت برابر بقیه‌ی جهت‌ها فرومون دارد. این دو باعث می‌شوند کلونی خیلی زود روی اولین مسیر قفل کند. این را در نتایج می‌بینیم.")

# ====================================================================== 12 run
add("run", f"""{head("کد · ⟨ACO.run⟩", "حلقه‌ی اصلی: تکرارها و بهترین مسیر")}
<div class="row" style="gap:48px; align-items:flex-start">
<div class="col" style="gap:22px; width:540px">
<div class="card rise" style="--i:3"><h3>خروجی</h3><p class="d">کوتاه‌ترین مسیری که در کل اجرا دیده شده، حرکت‌ها و طول آن. اگر هیچ مورچه‌ای نرسد ⟨None⟩ برمی‌گردد.</p></div>
<div class="card rise" style="--i:4"><h3>تاریخچه برای نمایش</h3><p class="d">بعد از هر قدم هر مورچه وضعیت و یک کپی از کل فرومون ذخیره می‌شود تا ⟨visualization.py⟩ اجرا را قدم‌به‌قدم نشان دهد.</p></div>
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

