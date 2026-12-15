"""Export the offline presentation as PowerPoint (with the live colonies as looping videos) and as one MP4.

    python experiments/deck/export_media.py <slides.html> <out_dir>

Needs Google Chrome, ffmpeg on PATH, and `pip install playwright python-pptx`.
Every slide is recorded in Chrome at 1920x1080. Slides with a live colony become a
video that starts by itself and loops; the other slides become a picture.
Speaker notes come from the slide's notes.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import base64

from lxml import etree
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.util import Emu

SRC, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
STATIC_SEC, LIVE_SEC, SETTLE_SEC = 5, 16, 2.5   # seconds recorded per slide; entrance animations take ~2.5 s
FPS = 25


def record(tmp):
    """Return [(poster_png, frames[(t, jpg)], is_live, notes)] for every slide."""
    slides = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto("file:///" + SRC.replace("\\", "/") + "#1")
        page.add_style_tag(content="#hud { display: none !important }")
        page.wait_for_function("document.fonts.status === 'loaded'")
        n = page.evaluate("document.querySelectorAll('#stage > section').length")
        cdp = page.context.new_cdp_session(page)
        frames = []

        def on_frame(ev):
            frames.append((ev["metadata"]["timestamp"], base64.b64decode(ev["data"])))
            cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        cdp.on("Page.screencastFrame", on_frame)
        for i in range(n):
            if i:
                frames.clear()
                page.keyboard.press("ArrowRight")
            frames.clear()
            cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 1920, "maxHeight": 1080})
            live = page.evaluate("document.querySelector('section.on').querySelectorAll('iframe').length") > 0
            page.wait_for_timeout(SETTLE_SEC * 1000)
            poster = os.path.join(tmp, f"s{i + 1:02d}.png")
            page.screenshot(path=poster)
            page.wait_for_timeout(((LIVE_SEC if live else STATIC_SEC) - SETTLE_SEC) * 1000)
            cdp.send("Page.stopScreencast")
            page.wait_for_timeout(200)
            notes = page.evaluate("(document.querySelector('section.on aside') || {}).textContent || ''")
            notes = re.sub("[⁦-⁩]", "", html.unescape(notes)).strip()
            slides.append((poster, list(frames), live, notes))
            print(f"slide {i + 1}/{n}", "live" if live else "", len(frames), "frames", flush=True)
        browser.close()
    return slides


def encode(frames, total, out, tmp, start=0.0):
    """Frames with timestamps -> constant-rate H.264 MP4 of `total` seconds (from `start`)."""
    t0 = frames[0][0]
    keep = [(t - t0, b) for t, b in frames]
    first = max([k for k, (t, _) in enumerate(keep) if t <= start] or [0])
    keep = keep[first:]
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for k, (t, b) in enumerate(keep):
            p = os.path.join(tmp, f"f{k:05d}.jpg")
            open(p, "wb").write(b)
            nxt = keep[k + 1][0] if k + 1 < len(keep) else total
            f.write(f"file '{p}'\nduration {max(nxt - max(t, start), 0.001):.3f}\n")
        f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", f"fps={FPS},scale=1920:1080,format=yuv420p", "-c:v", "libx264", "-crf", "20",
                    "-preset", "medium", "-movflags", "+faststart", out], check=True)
    for k in range(len(keep)):
        os.remove(os.path.join(tmp, f"f{k:05d}.jpg"))


P = "http://schemas.openxmlformats.org/presentationml/2006/main"


def autoplay_loop(slide, spid, dur_ms):
    """Replace the click-to-play timing python-pptx writes with: play automatically, loop until next slide."""
    old = slide._element.find(f"{{{P}}}timing")
    if old is not None:
        slide._element.remove(old)
    xml = f"""<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="{dur_ms}" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:cmd>
</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>
</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
<p:video><p:cMediaNode vol="80000" showWhenStopped="1"><p:cTn id="7" repeatCount="indefinite" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cMediaNode></p:video>
</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"""
    el = etree.fromstring(xml)
    ext = slide._element.find(f"{{{P}}}extLst")
    if ext is not None:
        ext.addprevious(el)
    else:
        slide._element.append(el)


def main():
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="deck_media_")
    slides = record(tmp)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)   # 16:9
    W, H = prs.slide_width, prs.slide_height
    clips = []
    for i, (poster, frames, live, notes) in enumerate(slides, 1):
        full = os.path.join(tmp, f"full{i:02d}.mp4")
        encode(frames, LIVE_SEC if live else STATIC_SEC, full, tmp)
        clips.append(full)
        s = prs.slides.add_slide(prs.slide_layouts[6])
        if live:
            loop = os.path.join(tmp, f"loop{i:02d}.mp4")
            encode(frames, LIVE_SEC, loop, tmp, start=SETTLE_SEC)
            mv = s.shapes.add_movie(loop, 0, 0, W, H, poster_frame_image=poster, mime_type="video/mp4")
            autoplay_loop(s, mv.shape_id, int((LIVE_SEC - SETTLE_SEC) * 1000))
        else:
            s.shapes.add_picture(poster, 0, 0, W, H)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
    pptx_path = os.path.join(OUT, "slides.pptx")
    prs.save(pptx_path)
    lst = os.path.join(tmp, "clips.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    mp4_path = os.path.join(OUT, "slides.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", mp4_path], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    for p in (pptx_path, mp4_path):
        print("wrote", p, os.path.getsize(p) // 1024 // 1024, "MB")


if __name__ == "__main__":
    main()
