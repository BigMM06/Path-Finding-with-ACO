"""Slides added after "cycle": history of ACO, a live double-bridge colony, and the algorithm flowchart."""
from lib import head

# ---------------------------------------------------------------- history
EVENTS = [
    ("۱۹۸۹", "teal", "آزمایش پل دوتایی",
     "گاس، دنوبورگ و همکاران نشان دادند مورچه‌های آرژانتینی بدون نقشه و فقط با فرومون، شاخه‌ی کوتاه‌تر پل را برمی‌گزینند."),
    ("۱۹۹۱", "amber", "نخستین الگوریتم",
     "مارکو دوریگو، ویتوریو مانیتسو و آلبرتو کولورنی در پلی‌تکنیک میلان این رفتار را به روشی برای بهینه‌سازی تبدیل کردند."),
    ("۱۹۹۲", "glow", "سیستم مورچه",
     "رساله‌ی دکتری دوریگو با نخستین کاربرد در فروشنده‌ی دوره‌گرد؛ نسخه‌ی کامل در ۱۹۹۶ در نشریه‌ی ⟨IEEE⟩ منتشر شد."),
    ("۱۹۹۷", "violet", "سیستم کلونی مورچه",
     "دوریگو و گامباردلا: فقط بهترین مسیر تقویت می‌شود و قاعده‌ی انتخاب حریصانه‌تر است."),
    ("۲۰۰۰", "coral", "سیستم بیشینه-کمینه",
     "اشتوتسله و هوس: فرومون میان یک کمینه و یک بیشینه محدود می‌شود تا همگرایی زودهنگام رخ ندهد."),
    ("امروز", "teal", "کاربردها",
     "مسیریابی در شبکه‌های مخابراتی، مسیریابی خودروها، زمان‌بندی کارها و طراحی مدار."),
]


def history():
    cols = []
    for i, (year, color, title, text) in enumerate(EVENTS):
        cols.append(
            f'<div class="col rise" style="--i:{2 + i}; flex:1; gap:12px">'
            f'<p class="big" style="font-size:58px; color:var(--{color})">{year}</p>'
            f'<div style="height:6px; border-radius:3px; background:var(--{color})"></div>'
            f'<h3 style="font-family:var(--head); font-weight:400; font-size:34px; line-height:1.25; color:var(--ink)">{title}</h3>'
            f'<p class="d" style="font-size:24px; line-height:1.55; color:var(--soft)">{text}</p></div>')
    body = f"""{head("تاریخچه", "از آزمایش روی مورچه‌های واقعی تا الگوریتم بهینه‌سازی")}
<div class="row" style="gap:30px; align-items:stretch">{"".join(cols)}</div>
<div class="card fade" style="--i:9; flex-direction:row-reverse; align-items:center; gap:24px; padding:22px 32px">
<p class="chip teal" style="flex:none">پروژه‌ی ما</p>
<p class="d" style="font-size:27px">الگوریتم پروژه همان «سیستم مورچه»ی ۱۹۹۲ است: همه‌ی مورچه‌هایی که به مقصد می‌رسند فرومون اضافه می‌کنند. کف فرومونی که اخیراً به کد اضافه شده، شبیه ایده‌ی کمینه‌ی فرومون در سیستم بیشینه-کمینه است.</p></div>"""
    notes = ("این الگوریتم از یک آزمایش زیست‌شناسی شروع شد. در سال ۱۹۸۹ گاس، دنوبورگ و همکارانشان پلی با دو شاخه‌ی کوتاه و بلند بین لانه و غذای مورچه‌های آرژانتینی گذاشتند و دیدند کلونی بعد از مدتی تقریباً فقط از شاخه‌ی کوتاه استفاده می‌کند؛ بدون اینکه هیچ مورچه‌ای نقشه داشته باشد. "
             "در سال ۱۹۹۱ مارکو دوریگو همراه با مانیتسو و کولورنی در پلی‌تکنیک میلان این رفتار را به یک روش محاسباتی تبدیل کردند و دوریگو در ۱۹۹۲ در رساله‌ی دکتری‌اش آن را با نام سیستم مورچه ارائه کرد؛ نخستین کاربردش مسئله‌ی فروشنده‌ی دوره‌گرد بود و نسخه‌ی کامل در ۱۹۹۶ در IEEE چاپ شد. "
             "بعدها نسخه‌های بهتری آمد: سیستم کلونی مورچه در ۱۹۹۷ که فقط بهترین مسیر را تقویت می‌کند، و سیستم بیشینه-کمینه در ۲۰۰۰ که فرومون را بین یک کمینه و بیشینه نگه می‌دارد. "
             "الگوریتم پروژه‌ی ما همان سیستم مورچه‌ی اولیه است، و کف فرومونی که به کد اضافه شده شبیه همان کمینه‌ی فرومون در سیستم بیشینه-کمینه است.")
    return "history", body, notes


# ---------------------------------------------------------------- live double bridge
BRIDGE_JS = r"""
const W=900,H=470,cv=document.getElementById('c'),x=cv.getContext('2d');cv.width=W;cv.height=H;
const hd=document.getElementById('h'),ft=document.getElementById('f');
const NE=[110,220],FO=[790,220];
function bez(a,b,c,d,n){const r=[];for(let i=0;i<=n;i++){const t=i/n,u=1-t;r.push([u*u*u*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t*t*t*d[0],u*u*u*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t*t*t*d[1]])}return r}
const P=[bez(NE,[250,60],[650,60],FO,90),bez(NE,[150,470],[750,470],FO,90)];
const S=P.map(p=>{const s=[0];for(let i=1;i<p.length;i++)s.push(s[i-1]+Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]));return s});
function at(b,d){const s=S[b],p=P[b];let i=1;while(i<s.length-1&&s[i]<d)i++;const f=Math.max(0,Math.min(1,(d-s[i-1])/(s[i]-s[i-1])));return[p[i-1][0]+(p[i][0]-p[i-1][0])*f,p[i-1][1]+(p[i][1]-p[i-1][1])*f]}
let tau,ants,fr,done,wait;
function reset(){tau=[1,1];ants=[];fr=0;done=0;wait=0}
function pick(){const a=tau[0]*tau[0],b=tau[1]*tau[1];return Math.random()<a/(a+b)?0:1}
function step(){
  fr++;
  if(ants.length<36&&fr%9==0)ants.push({b:pick(),d:0,dir:1});
  for(const a of ants){a.d+=6;if(a.d>=S[a.b][S[a.b].length-1]){tau[a.b]+=1;a.d=0;a.dir=-a.dir;a.b=pick()}}
  tau[0]=Math.max(.05,tau[0]*.994);tau[1]=Math.max(.05,tau[1]*.994);
}
function pos(a){const L=S[a.b][S[a.b].length-1];return at(a.b,a.dir>0?a.d:L-a.d)}
function draw(){
  x.clearRect(0,0,W,H);
  const m=Math.max(tau[0],tau[1]);
  for(let b=0;b<2;b++){
    x.beginPath();P[b].forEach((q,i)=>i?x.lineTo(q[0],q[1]):x.moveTo(q[0],q[1]));
    x.lineCap='round';x.strokeStyle='#DDD1C0';x.lineWidth=4;x.stroke();
    x.strokeStyle='rgba(176,97,27,'+(.25+.6*tau[b]/m)+')';x.lineWidth=3+26*tau[b]/m;x.stroke();
  }
  x.fillStyle='#2A2018';
  for(const a of ants){const p=pos(a);x.beginPath();x.arc(p[0],p[1],6,0,7);x.fill()}
  for(const [q,c,t] of [[NE,'#00897D','لانه'],[FO,'#BF3B37','غذا']]){
    x.beginPath();x.arc(q[0],q[1],40,0,7);x.fillStyle=c;x.fill();x.lineWidth=4;x.strokeStyle='#F7F2EA';x.stroke();
    x.fillStyle='#FFFCF7';x.font='bold 24px Tahoma';x.textAlign='center';x.textBaseline='middle';x.fillText(t,q[0],q[1]+1);
  }
  x.fillStyle='#A3520E';x.font='bold 24px Tahoma';x.fillText('مسیر کوتاه',450,44);
  x.fillStyle='#7A6B5A';x.fillText('مسیر بلند',450,450);
  x.fillStyle='#2A2018';
}
function stats(){
  let s=0;for(const a of ants)if(a.b==0)s++;
  const sh=ants.length?Math.round(100*s/ants.length):0,ph=Math.round(100*tau[0]/(tau[0]+tau[1]));
  ft.innerHTML='ثانیه <b>'+Math.floor(fr/30)+'</b> · مورچه‌های مسیر کوتاه: <b>'+sh+'٪</b> · سهم فرومون مسیر کوتاه: <b>'+ph+'٪</b>';
  return sh;
}
reset();
hd.innerHTML='<div class="t">شبیه‌سازی آزمایش پل دوتایی</div><div class="s">ضخامت هر مسیر، مقدار فرومون آن است</div>';
setInterval(()=>{
  if(wait>0){wait--;if(!wait)reset();draw();return}
  step();draw();const sh=stats();
  if(ants.length>=36&&sh>=90)done++;else done=0;
  if(done>90||fr>30*45){ft.innerHTML+=' · <b>کلونی مسیر کوتاه را برگزید</b>';wait=90}
},33);
"""


def ants_live():
    css = ("*{margin:0;box-sizing:border-box}html,body{background:#F7F2EA;color:#2A2018;overflow:hidden;"
           "font-family:Tahoma,'Segoe UI',Arial,sans-serif}body{display:flex;flex-direction:column;align-items:center;gap:10px;direction:rtl}"
           "#h{text-align:center}#h .t{font-size:30px;font-weight:bold;line-height:1.35}#h .s{font-size:24px;color:#4F4335;line-height:1.4}"
           "#f{font-size:24px;text-align:center;line-height:1.45}#f b{color:#A3520E}canvas{display:block;border-radius:12px;background:#EFE6D8}")
    page = f'<style>{css}</style><div id="h"></div><canvas id="c"></canvas><div id="f"></div><script>{BRIDGE_JS}</script>'
    assert "</script" not in BRIDGE_JS and len(page.encode()) < 16000
    emb = f'<x-embed style="position:absolute; left:128px; top:300px; width:900px; height:600px">{page}</x-embed>'
    steps = [
        ("teal", "۱", "در ابتدا فرومون دو مسیر برابر است و مورچه‌ها تقریباً نیمی به هر طرف می‌روند."),
        ("amber", "۲", "مورچه‌های مسیر کوتاه زودتر به غذا می‌رسند و بازمی‌گردند؛ پس در زمان یکسان، فرومون بیشتری روی این مسیر می‌گذارند."),
        ("violet", "۳", "مسیر پرفرومون‌تر احتمال انتخاب بیشتری دارد؛ این بازخورد مثبت به‌سرعت مسیر کوتاه را غالب می‌کند."),
        ("coral", "۴", "تبخیر، فرومون مسیر بلند را به‌تدریج کم می‌کند تا کلونی آن را فراموش کند."),
    ]
    rows = "".join(f'<div class="row slide" style="--i:{2 + k}; gap:18px; align-items:flex-start"><p class="chip {c}" style="flex:none">{n}</p>'
                   f'<p class="txt" style="font-size:27px; line-height:1.55">{t}</p></div>' for k, (c, n, t) in enumerate(steps))
    body = f"""{head("ایده در عمل", "مورچه‌ها چگونه بدون نقشه کوتاه‌ترین مسیر را پیدا می‌کنند")}
{emb}
<div class="row"><div class="col" style="width:680px; gap:22px">{rows}</div></div>"""
    notes = ("این شبیه‌سازی همان آزمایش پل دوتایی است و همین الان اجرا می‌شود. نقطه‌های تیره مورچه‌ها هستند و ضخامت هر مسیر مقدار فرومون آن را نشان می‌دهد. "
             "اول دو مسیر فرومون برابر دارند و مورچه‌ها تقریباً نصف‌نصف تقسیم می‌شوند. ولی مورچه‌هایی که از مسیر کوتاه می‌روند زودتر به غذا می‌رسند و برمی‌گردند، پس در همان مدت فرومون بیشتری روی مسیر کوتاه می‌ریزد. "
             "مورچه‌ها مسیر پرفرومون‌تر را با احتمال بیشتری انتخاب می‌کنند و این بازخورد مثبت باعث می‌شود بعد از چند ثانیه تقریباً همه از مسیر کوتاه بروند. تبخیر هم فرومون مسیر بلند را کم‌کم از بین می‌برد. "
             "عددهای پایین کادر، درصد مورچه‌ها و سهم فرومون مسیر کوتاه را نشان می‌دهند. الگوریتم ما همین ایده را روی جدول پیاده می‌کند.")
    return "ants_live", body, notes


# ---------------------------------------------------------------- flowchart
C1, C2, C3, C4 = 1450, 1040, 620, 210
Y = [60, 160, 260, 360, 460, 560]
BH, DH, BW = 28, 40, 150          # half heights of boxes and diamonds, half width
INK, LINE, CARD, AMBER, TEAL, CORAL, VIOLET, MUTED, BG = ("#2A2018", "#B9A88F", "#FFFCF7", "#B0611B", "#00897D",
                                                         "#BF3B37", "#6E4FC0", "#7A6B5A", "#F7F2EA")
FONT = "font-family=\"IBM Plex Sans Arabic, Tahoma, sans-serif\""


def _txt(x, y, s, size=23, color=INK, weight=400, anchor="middle"):
    return (f'<text x="{x}" y="{y + size * 0.35:.0f}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}" direction="rtl" {FONT}>{s}</text>')


def _box(x, y, s, kind="box", hw=BW, stroke=LINE, i=0):
    if kind == "pill":
        shape = f'<rect x="{x - hw}" y="{y - BH}" width="{2 * hw}" height="{2 * BH}" rx="{BH}" fill="{TEAL}"/>'
        return shape + _txt(x, y, s, color="#FFFCF7", weight=600)
    if kind == "diamond":
        shape = (f'<path d="M{x} {y - DH}L{x + hw} {y}L{x} {y + DH}L{x - hw} {y}Z" fill="{CARD}" stroke="{AMBER}" stroke-width="3"/>')
        return shape + _txt(x, y, s, size=22)
    shape = f'<rect x="{x - hw}" y="{y - BH}" width="{2 * hw}" height="{2 * BH}" rx="12" fill="{CARD}" stroke="{stroke}" stroke-width="3"/>'
    return shape + _txt(x, y, s)


def _edge(pts, label=None, lx=0, ly=0, anchor="middle"):
    d = "M" + "L".join(f"{a} {b}" for a, b in pts)
    out = f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="3" stroke-linejoin="round" marker-end="url(#ah)"/>'
    if label:
        out += _txt(lx, ly, label, size=21, color=AMBER, weight=600, anchor=anchor)
    return out


def flowchart():
    y0, y1, y2, y3, y4, y5 = Y
    parts = [f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             f'<path d="M0 0L10 5L0 10Z" fill="{MUTED}"/></marker></defs>']
    # loop backgrounds: the ant loop and the iteration loop
    parts.append(f'<rect x="{C3 - BW - 30}" y="{y0 - BH - 20}" width="{C2 + BW + 70 - (C3 - BW - 30)}" height="{y4 + DH + 22 - (y0 - BH - 20)}" rx="22" fill="#EFE6D8"/>')
    parts.append(_txt(C3 - BW - 15, y1, "حلقه‌ی هر مورچه", size=22, color=MUTED, weight=600, anchor="end"))
    # edges first, boxes on top
    E = []
    E.append(_edge([(C1, y0 + BH), (C1, y1 - BH)]))
    E.append(_edge([(C1, y1 + BH), (C1, y2 - BH)]))
    E.append(_edge([(C1 - BW, y2), (1265, y2), (1265, y0), (C2 + BW + 2, y0)]))
    E.append(_edge([(C2, y0 + BH), (C2, y1 - BH)]))
    E.append(_edge([(C2, y1 + BH), (C2, y2 - DH)]))
    E.append(_edge([(C2, y2 + DH), (C2, y3 - BH)], "بله", C2 + 32, y2 + DH + 16))
    E.append(_edge([(C2, y3 + BH), (C2, y4 - DH)]))
    E.append(_edge([(C2 + BW, y4), (1225, y4), (1225, y1), (C2 + BW + 2, y1)], "خیر", 1205, y4 - 24))
    E.append(_edge([(C2 - BW, y2), (800, y2), (800, y3), (C3 + BW + 2, y3)], "خیر · مورچه حذف می‌شود", 880, y2 - 26, anchor="start"))
    E.append(_edge([(C2 - BW, y4), (C3 + BW + 2, y4)], "بله", (C2 - BW + C3 + BW) // 2, y4 - 24))
    E.append(_edge([(C3, y4 - BH), (C3, y3 + DH + 2)]))
    E.append(_edge([(C3, y3 - DH), (C3, 10), (C2, 10), (C2, y0 - BH - 2)], "بله", C3 - 30, y3 - DH - 30))
    E.append(_edge([(C3 - BW, y3), (C4 + 130 + 2, y3)], "خیر", (C3 - BW + C4 + 130) // 2, y3 - 24))
    E.append(_edge([(C4, y3 + BH), (C4, y4 - DH - 2)]))
    E.append(_edge([(C4, y4 + DH), (C4, y5 - BH - 2)], "خیر", C4 + 30, y4 + DH + 18))
    E.append(_edge([(C4 - BW, y4), (25, y4), (25, 625), (1640, 625), (1640, y2), (C1 + BW + 2, y2)], "بله", 48, y4 - 24))
    parts += E
    B = [
        _box(C1, y0, "شروع: جدول و پارامترها", "pill"),
        _box(C1, y1, "فرومون اولیه‌ی هر حرکت = ۱"),
        _box(C1, y2, "تکرار بعدی", stroke=AMBER),
        _box(C2, y0, "مورچه‌ی بعدی در خانه‌ی شروع", stroke=TEAL),
        _box(C2, y1, "احتمال همسایه‌ها ∝ τᵅ·ηᵝ", stroke=TEAL),
        _box(C2, y2, "خانه‌ی دیده‌نشده‌ای هست؟", "diamond"),
        _box(C2, y3, "انتخاب تصادفی و حرکت", stroke=TEAL),
        _box(C2, y4, "به مقصد رسید؟", "diamond"),
        _box(C3, y4, "ثبت مسیر و بهترین مسیر", stroke=TEAL),
        _box(C3, y3, "مورچه‌ی دیگری مانده؟", "diamond"),
        _box(C4, y3, "تبخیر و تقویت فرومون", hw=130, stroke=AMBER),
        _box(C4, y4, "تکرار دیگری مانده؟", "diamond", hw=130),
        _box(C4, y5, "پایان: بهترین مسیر", "pill", hw=130),
    ]
    parts += B
    # one ant walking the inner loop
    loop = (f"M{C2} {y0}L{C2} {y4}L{C3} {y4}L{C3} 10L{C2} 10Z")
    parts.append(f'<circle r="11" fill="{AMBER}" stroke="{BG}" stroke-width="3"><animateMotion dur="9s" repeatCount="indefinite" path="{loop}"/></circle>')
    svg = (f'<svg aria-label="فلوچارت الگوریتم: مقداردهی فرومون، حلقه‌ی تکرارها، حلقه‌ی مورچه‌ها با انتخاب احتمالی، حذف در بن‌بست، ثبت مسیر، تبخیر و تقویت" '
           f'width="1664" height="640" viewBox="0 0 1664 640">{"".join(parts)}</svg>')
    body = f"""{head("فلوچارت الگوریتم", "مسیر اجرای کد از ورودی تا بهترین مسیر")}
<div class="fade" style="--i:2">{svg}</div>"""
    notes = ("این فلوچارت کل اجرای کد را نشان می‌دهد و از سمت راست شروع می‌شود. اول جدول و پارامترها گرفته می‌شود و فرومون همه‌ی حرکت‌ها یک می‌شود؛ حرکت به دیوار صفر می‌ماند. "
             "بعد حلقه‌ی تکرارها شروع می‌شود. در هر تکرار، مورچه‌ها یکی‌یکی از خانه‌ی شروع راه می‌افتند؛ این حلقه‌ی داخلی با پس‌زمینه‌ی رنگی مشخص شده. "
             "مورچه برای هر همسایه‌ای که ندیده احتمال را از فرومون به توان آلفا ضرب در هیوریستیک به توان بتا حساب می‌کند، یکی را تصادفی انتخاب می‌کند و جلو می‌رود؛ اگر خانه‌ی دیده‌نشده‌ای نماند، حذف می‌شود. "
             "اگر به مقصد برسد مسیرش ثبت می‌شود و اگر کوتاه‌تر از بهترین مسیر قبلی باشد، جای آن را می‌گیرد. "
             "وقتی همه‌ی مورچه‌ها تمام شدند، فرومون تبخیر و روی مسیرهای موفق تقویت می‌شود و تکرار بعدی شروع می‌شود. در پایان بهترین مسیر برگردانده می‌شود. نقطه‌ی نارنجی یک مورچه را در حلقه‌ی داخلی نشان می‌دهد.")
    return "flowchart", body, notes
