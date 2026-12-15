"""Build an offline presentation (one HTML file) from the generated deck.

    python experiments/deck/present.py <deck_dir> <out.html> [lab_link]

Arrow keys / space / click move between slides, F toggles full screen.
Open with ?print to lay out every slide for printing to PDF (1920x1080 pages).
The live colony animations run as sandboxed iframes, exactly as in the deck.
"""
import html
import json
import os
import re
import sys

deck, out = sys.argv[1], sys.argv[2]
lab_link = sys.argv[3] if len(sys.argv) > 3 else None
order = json.load(open(os.path.join(deck, "order.json")))
css = open(os.path.join(deck, "project", "deck.css"), encoding="utf-8").read()

BASE = """* { margin: 0 }
body { font: 32px/1.2 sans-serif }
section { width: 1920px; height: 1080px; overflow: hidden; box-sizing: border-box; position: relative; isolation: isolate }
aside { display: none }
h1 { font-size: 96px; font-weight: 600 } h2 { font-size: 64px; font-weight: 600 } h3 { font-size: 44px; font-weight: 600 }
table { width: 100%; border-collapse: separate; border-spacing: 0; border: solid #fff3; border-width: 2px 0 0 2px }
th, td { padding: .35em .6em; border: solid #fff3; border-width: 0 2px 2px 0 }
x-shape, x-icon { display: block }
x-shape[kind="arrow-left"] { clip-path: polygon(0 50%, 40% 0, 40% 25%, 100% 25%, 100% 75%, 40% 75%, 40% 100%) }
iframe { border: 0 }
/* screen: one slide at a time, scaled to the window */
html.show, html.show body { height: 100%; background: #0d0b09; overflow: hidden }
html.show #stage { position: absolute; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: 0 0 }
html.show section { display: none }
html.show section.on { display: flex }
#hud { position: fixed; left: 12px; bottom: 10px; font: 14px Tahoma, sans-serif; color: #9C8E7D; direction: ltr; user-select: none }
#hud button { font: inherit; color: #C9BBA8; background: #2A231D; border: 1px solid #3A3028; border-radius: 6px; padding: 2px 10px; margin-right: 4px; cursor: pointer }
/* print: every slide on its own 1920x1080 page */
html.print #hud { display: none }
html.print section { display: flex; break-after: page; page-break-after: always }
@page { size: 1920px 1080px; margin: 0 }
"""

JS = """
(function () {
  var printMode = /[?&]print/.test(location.search);
  document.documentElement.className = printMode ? 'print' : 'show';
  var slides = [].slice.call(document.querySelectorAll('#stage > section'));
  var templates = slides.map(function (s) { return s.outerHTML; });
  if (printMode) return;
  var stage = document.getElementById('stage'), cur = 0;
  function fit() {
    var k = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    stage.style.transform = 'scale(' + k + ') translate(-50%, -50%)';
  }
  function show(i) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    // re-create the slide so its animations and live colonies start again
    var fresh = document.createElement('div');
    fresh.innerHTML = templates[i];
    fresh = fresh.firstElementChild;
    slides[cur].classList.remove('on');
    stage.replaceChild(fresh, slides[i]);
    slides[i] = fresh;
    fresh.classList.add('on');
    cur = i;
    document.getElementById('n').textContent = (i + 1) + ' / ' + slides.length;
    history.replaceState(null, '', '#' + (i + 1));
  }
  document.addEventListener('keydown', function (e) {
    // same keys as PowerPoint, so a presentation clicker works too
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].indexOf(e.key) >= 0) { e.preventDefault(); show(cur + 1); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].indexOf(e.key) >= 0) { e.preventDefault(); show(cur - 1); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(slides.length - 1);
    else if (e.key === 'f' || e.key === 'F') { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); }
  });
  document.getElementById('prev').onclick = function () { show(cur - 1); };
  document.getElementById('next').onclick = function () { show(cur + 1); };
  document.getElementById('full').onclick = function () { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); };
  window.addEventListener('resize', fit);
  fit();
  var start = parseInt((location.hash || '#1').slice(1), 10) - 1;
  show(isNaN(start) ? 0 : start);
})();
"""

emb = re.compile(r'<x-embed style="([^"]*)">(.*?)</x-embed>', re.S)
parts = []
for sid in order:
    s = open(os.path.join(deck, "project", "slides", sid + ".html"), encoding="utf-8").read()
    s = emb.sub(lambda m: f'<iframe style="{m.group(1)}" srcdoc="{html.escape(m.group(2), quote=True)}"></iframe>', s)
    if lab_link:
        s = s.replace('href="https://claude.ai/artifact/6uhbMin58Hf7YHgUjSkJsz"', f'href="{lab_link}" target="_blank"')
    parts.append(s)

page = ("<!doctype html>\n<html lang=\"fa\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>مسیریابی با کلونی مورچه‌ها · اسلایدها</title>"
        "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Lalezar&family=IBM+Plex+Sans+Arabic:wght@300;400;600&family=IBM+Plex+Mono:wght@400;600&display=swap\">"
        f"<style>{BASE}\n{css}</style></head><body>\n<div id=\"stage\">\n" + "\n".join(parts) + "</div>\n"
        "<div id=\"hud\"><button id=\"prev\" type=\"button\">‹</button><button id=\"next\" type=\"button\">›</button>"
        "<button id=\"full\" type=\"button\">F</button> <span id=\"n\"></span> · کلیدهای جهت یا Space برای جابه‌جایی</div>\n"
        f"<script>{JS}</script>\n</body></html>\n")
open(out, "w", encoding="utf-8").write(page)
print("wrote", out, len(page.encode()) // 1024, "KB")
