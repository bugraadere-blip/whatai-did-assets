#!/usr/bin/env python3
"""whatai.did render engine.

Usage:  python3 engine/render.py posts/2026-12-02-am/spec.json
Writes carousel PNGs (1080x1350), a story PNG (1080x1920) and, if the spec
has a "reel", an MP4 (1080x1920, 30fps) next to the spec.
"""
import html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sound import soundtrack
import kinetic

ENGINE = Path(__file__).resolve().parent
W, H_POST, H_STORY = 1080, 1350, 1920
FPS = 30

LOGO = """<svg width="{s}" height="{s}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
<defs><filter id="g{id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<g filter="url(#g{id})" fill="none" stroke-linecap="round">
<path d="M14 30 C26 44 30 52 36 60 C40 66 40 70 44 74" stroke="#6ED8F2" stroke-width="3"/>
<path d="M30 14 C40 24 46 30 56 34 C62 36 66 38 70 44" stroke="#6ED8F2" stroke-width="3"/>
<path d="M22 22 L60 60" stroke="#F4F6F8" stroke-width="3"/>
<path d="M52 61 L61 61 L61 52" stroke="#F4F6F8" stroke-width="3"/>
<circle cx="14" cy="30" r="3.5" fill="#6ED8F2"/><circle cx="30" cy="14" r="3.5" fill="#6ED8F2"/>
</g>
<rect x="46" y="46" width="40" height="40" fill="#FF5A4F" opacity="0.92" filter="url(#g{id})"/>
</svg>"""


def logo(size=56, uid="a"):
    return LOGO.format(s=size, id=uid)


def md(text):
    """Tiny markup: *coral*, _cyan_, **bold**. Everything else escaped."""
    t = html.escape(text or "")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r'<span class="hl">\1</span>', t)
    t = re.sub(r"(?<![\w])_(.+?)_(?![\w])", r'<span class="hl2">\1</span>', t)
    return t.replace("\n", "<br>")


def page(inner, w, h, extra_css=""):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{(ENGINE / 'brand.css').as_uri()}">
<style>body{{width:{w}px;height:{h}px}} .frame{{width:{w}px;height:{h}px}} {extra_css}</style></head>
<body>{inner}
<script>
// shrink any .fit element until it fits its max-height
document.fonts.ready.then(()=>{{
  document.querySelectorAll('[data-max]').forEach(el=>{{
    let fs=parseFloat(getComputedStyle(el).fontSize); const max=+el.dataset.max;
    while(el.scrollHeight>max && fs>20){{fs-=2; el.style.fontSize=fs+'px';}}
  }});
  document.body.dataset.ready='1';
}});
</script></body></html>"""


def chrome(handle, n, total):
    counter = f'<div class="counter">{n:02d} / {total:02d}</div>' if total > 1 else ""
    return f'<div class="topbar"><div class="handle">{logo(40, "t")} @{handle}</div>{counter}</div>'


def slide_html(s, n, total, spec):
    handle, series = spec.get("handle", "whatai.did"), spec.get("series", "What AI did today")
    k, last = s["kind"], n == total
    bottom_r = '<div class="swipe">Swipe <span>&rarr;</span></div>' if not last else '<div class="swipe">Save for later <span>&#9733;</span></div>'
    bottom = f'<div class="bottombar"><div>{html.escape(series)}</div>{bottom_r}</div>'
    pad = "position:absolute;left:80px;right:80px;"

    kick = lambda d: f'<div style="{pad}top:200px" class="mono kicker">{html.escape(s.get("label", d))}</div>'
    box = lambda c, just="center": f'<div style="{pad}top:290px;bottom:170px;display:flex;flex-direction:column;justify-content:{just};gap:56px">{c}</div>'

    if k == "cover":
        inner = f"""
<div style="position:absolute;right:-40px;top:120px;opacity:0.10">{logo(460,'c')}</div>
<div style="{pad}top:200px" class="mono kicker">{html.escape(s.get('kicker',''))}</div>
{box(f'<div style="font-size:{s.get("size",124)}px;max-height:760px" data-max="760" class="title">{md(s["title"])}</div><div class="body" style="color:#C3CCD6">{md(s.get("sub",""))}</div>', "space-between")}"""
    elif k == "point":
        inner = kick("What happened") + box(f'<div style="font-size:80px;max-height:420px" data-max="420" class="title">{md(s["title"])}</div><div style="max-height:560px" data-max="560" class="body">{md(s.get("body",""))}</div>')
    elif k == "take":
        inner = kick("Designer's take") + box(f"""<div class="card"><div style="font-family:Grotesk;font-weight:700;font-size:150px;line-height:0.6;color:var(--coral);height:70px">&ldquo;</div>
<div style="font-family:Grotesk;font-weight:500;font-size:72px;line-height:1.12;letter-spacing:-0.015em;max-height:560px" data-max="560">{md(s['title'])}</div></div>
<div style="max-height:300px" data-max="300" class="body">{md(s.get('body',''))}</div>""")
    elif k == "steps":
        items = "".join(f'<div class="step"><div class="n">{i+1:02d}</div><div class="t">{md(x)}</div></div>' for i, x in enumerate(s["items"]))
        title = f'<div style="font-size:76px" class="title">{md(s["title"])}</div>' if s.get("title") else ""
        inner = kick("Try this") + box(f'{title}<div style="max-height:720px" data-max="720">{items}</div>')
    elif k == "stat":
        inner = kick("By the numbers") + box(f"""<div style="font-size:260px;line-height:0.9;color:var(--coral);text-shadow:0 0 60px rgba(255,90,79,.35)" class="title">{html.escape(s['value'])}</div>
<div style="font-size:66px;max-height:330px" data-max="330" class="title">{md(s['title'])}</div>
<div style="max-height:160px" data-max="160" class="body">{md(s.get('body',''))}</div>""")
    elif k == "deal":
        inner = f"""
<div style="{pad}top:200px;display:flex;justify-content:space-between;align-items:center"><div class="mono kicker">{html.escape(s.get('label','Deal alert'))}</div>
<div class="mono" style="font-size:24px;color:var(--bg);background:var(--coral);padding:10px 20px;border-radius:8px">Ends {html.escape(s['ends'])}</div></div>
{box(f"""<div style="font-family:Grotesk;font-weight:700;font-size:64px;letter-spacing:-0.02em">{md(s['product'])}</div>
<div style="font-family:Grotesk;font-weight:700;font-size:300px;line-height:0.85;color:var(--coral);text-shadow:0 0 70px rgba(255,90,79,.35)">{html.escape(s['discount'])}</div>
<div style="display:flex;align-items:baseline;gap:32px"><div style="font-family:Grotesk;font-weight:700;font-size:96px">{html.escape(s['price'])}</div>
<div style="font-family:Grotesk;font-size:56px;color:var(--muted);text-decoration:line-through">{html.escape(s.get('was',''))}</div></div>
<div class="body" style="max-height:220px" data-max="220">{md(s.get('body',''))}</div>
<div class="mono" style="font-size:22px;color:var(--muted)">{html.escape(s.get('fine',''))}</div>""")}"""
    elif k == "cta":
        inner = f"""
<div style="position:absolute;left:0;right:0;top:250px;display:flex;justify-content:center">{logo(220,'x')}</div>
<div style="{pad}top:540px;text-align:center;font-size:96px" class="title">{md(s.get('title','What did AI do *today*?'))}</div>
<div style="{pad}top:790px;text-align:center;color:#C3CCD6" class="body">{md(s.get('body','AI news for designers & marketers.\nEvery morning and evening.'))}</div>
<div style="{pad}top:990px;display:flex;justify-content:center"><div class="mono" style="font-size:30px;padding:22px 40px;border:2px solid var(--coral);border-radius:999px;color:var(--ink)">Follow @{handle}</div></div>
<div style="{pad}top:1135px;text-align:center;font-size:22px;color:var(--muted)" class="mono">{html.escape(s.get('source',''))}</div>"""
    else:
        raise ValueError(f"unknown slide kind {k}")
    return page(f'<div class="frame">{chrome(handle, n, total)}{inner}{bottom}</div>', W, H_POST)


def story_html(spec):
    st, handle = spec["story"], spec.get("handle", "whatai.did")
    if st.get("kind") == "deal":
        return deal_story_html(st, handle)
    pad = "position:absolute;left:90px;right:90px;"
    inner = f"""<div class="frame">
<div class="topbar" style="top:150px;left:90px;right:90px"><div class="handle">{logo(44,'t')} @{handle}</div>
<div class="mono" style="font-size:24px;color:var(--bg);background:var(--coral);padding:12px 22px;border-radius:8px">New post</div></div>
<div style="{pad}top:420px" class="mono kicker">{html.escape(st.get('kicker',''))}</div>
<div style="{pad}top:510px;bottom:420px;display:flex;flex-direction:column;justify-content:center;gap:70px">
<div style="font-size:128px;max-height:820px" data-max="820" class="title">{md(st['title'])}</div>
<div style="max-height:240px;font-size:46px" data-max="240" class="body">{md(st.get('sub',''))}</div></div>
<div style="{pad}bottom:230px;display:flex;justify-content:center"><div class="mono" style="font-size:30px;padding:24px 44px;border:2px solid var(--coral);border-radius:999px">Full breakdown on our feed &uarr;</div></div>
<div style="position:absolute;right:-60px;top:330px;opacity:0.08">{logo(560,'c')}</div>
</div>"""
    return page(inner, W, H_STORY)


def deal_story_html(st, handle):
    pad = "position:absolute;left:90px;right:90px;"
    inner = f"""<div class="frame">
<div class="topbar" style="top:150px;left:90px;right:90px"><div class="handle">{logo(44,'t')} @{handle}</div>
<div class="mono" style="font-size:24px;color:var(--bg);background:var(--coral);padding:12px 22px;border-radius:8px">Ends {html.escape(st['ends'])}</div></div>
<div style="{pad}top:400px;bottom:330px;display:flex;flex-direction:column;justify-content:center;gap:56px">
<div class="mono kicker">{html.escape(st.get('label','Deal alert'))}</div>
<div style="font-family:Grotesk;font-weight:700;font-size:76px;letter-spacing:-0.02em;line-height:1.05">{md(st['product'])}</div>
<div style="font-family:Grotesk;font-weight:700;font-size:360px;line-height:0.85;color:var(--coral);text-shadow:0 0 80px rgba(255,90,79,.4)">{html.escape(st['discount'])}</div>
<div style="display:flex;align-items:baseline;gap:36px"><div style="font-family:Grotesk;font-weight:700;font-size:110px">{html.escape(st['price'])}</div>
<div style="font-family:Grotesk;font-size:64px;color:var(--muted);text-decoration:line-through">{html.escape(st.get('was',''))}</div></div>
<div class="body" style="font-size:44px">{md(st.get('body',''))}</div>
<div class="mono" style="font-size:24px;color:var(--muted)">{html.escape(st.get('fine',''))}</div></div>
<div style="{pad}bottom:200px;display:flex;justify-content:center"><div class="mono" style="font-size:30px;padding:24px 44px;border:2px solid var(--coral);border-radius:999px">Follow for daily AI deals &amp; news</div></div>
<div style="position:absolute;right:-80px;top:300px;opacity:0.07">{logo(600,'c')}</div>
</div>"""
    return page(inner, W, H_STORY)


REEL_JS = r"""
const S = __SCENES__; const T = __TOTAL__;
const ease = x => 1 - Math.pow(1 - Math.min(Math.max(x,0),1), 3);
function render(t){
  let acc = 0;
  S.forEach((sc, i) => {
    const el = document.getElementById('s'+i), a = acc, b = acc + sc.dur; acc = b;
    const on = t >= a && t < b; el.style.display = on ? 'block' : 'none'; if(!on) return;
    const lt = t - a, out = Math.max(0, lt - (sc.dur - 0.35)) / 0.35;
    el.style.opacity = 1 - out; el.style.transform = `translateY(${-30*ease(out)}px)`;
    el.querySelectorAll('.w').forEach((w, j) => {
      const p = ease((lt - 0.12 - j*0.07) / 0.45);
      w.style.opacity = p; w.style.transform = `translateY(${(1-p)*60}px)`; w.style.filter = `blur(${(1-p)*8}px)`;
    });
    el.querySelectorAll('.fade').forEach(f => { const p = ease((lt - 0.5)/0.5); f.style.opacity = p; });
  });
  document.getElementById('bar').style.width = (100*t/T) + '%';
  const g = document.getElementById('glow'); g.style.transform = `translate(${Math.sin(t*0.6)*60}px, ${Math.cos(t*0.5)*80}px)`;
  const lg = document.getElementById('bglogo'); lg.style.transform = `rotate(${t*2}deg) scale(${1+0.03*Math.sin(t)})`;
}
"""


def reel_html(spec):
    reel, handle = spec["reel"], spec.get("handle", "whatai.did")
    scenes, divs = reel["scenes"], []
    for i, sc in enumerate(scenes):
        # markup is applied per word, so highlight each word: "*two* *words*"
        words = " ".join(f'<span class="w" style="display:inline-block">{md(w)}</span>' for w in sc["text"].split(" "))
        size = sc.get("size", 118)
        kick = f'<div class="mono kicker fade" style="margin-bottom:44px">{html.escape(sc["kicker"])}</div>' if sc.get("kicker") else ""
        sub = f'<div class="body fade" style="margin-top:56px;font-size:44px">{md(sc["sub"])}</div>' if sc.get("sub") else ""
        divs.append(f'<div id="s{i}" style="position:absolute;left:90px;right:90px;top:600px;display:none">{kick}<div class="title" style="font-size:{size}px">{words}</div>{sub}</div>')
    total = sum(s["dur"] for s in scenes)
    js = REEL_JS.replace("__SCENES__", json.dumps([{"dur": s["dur"]} for s in scenes])).replace("__TOTAL__", str(total))
    inner = f"""<div class="frame">
<div id="glow" style="position:absolute;left:500px;top:200px;width:700px;height:700px;border-radius:50%;background:radial-gradient(rgba(255,90,79,0.22),transparent 65%)"></div>
<div id="bglogo" style="position:absolute;right:-120px;bottom:120px;opacity:0.07">{logo(700,'b')}</div>
<div class="topbar" style="top:150px;left:90px;right:90px"><div class="handle">{logo(44,'t')} @{handle}</div><div class="mono" style="font-size:24px;color:var(--muted)">{html.escape(spec.get('series','What AI did today'))}</div></div>
<div style="position:absolute;left:90px;right:90px;top:240px;height:6px;background:rgba(255,255,255,0.08);border-radius:3px"><div id="bar" style="height:6px;background:var(--coral);border-radius:3px;width:0"></div></div>
{''.join(divs)}
<div class="bottombar" style="bottom:260px;left:90px;right:90px"><div>Follow for daily AI news</div><div style="color:var(--coral)">@{handle}</div></div>
</div><script>{js}</script>"""
    return page(inner, W, H_STORY), total


def shoot(pw_page, html_str, path, w, h):
    tmp = ENGINE / "_tmp.html"
    tmp.write_text(html_str)
    pw_page.set_viewport_size({"width": w, "height": h})
    pw_page.goto(tmp.as_uri())
    pw_page.wait_for_selector("body[data-ready='1']", timeout=15000)
    pw_page.screenshot(path=str(path), clip={"x": 0, "y": 0, "width": w, "height": h})


def main(spec_path):
    spec_path = Path(spec_path).resolve()
    out = spec_path.parent
    spec = json.loads(spec_path.read_text())
    produced = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("google-chrome") or None, args=["--no-sandbox"])
        pg = browser.new_page()
        slides = spec.get("slides", [])
        for i, s in enumerate(slides, 1):
            f = out / f"slide-{i:02d}.png"
            shoot(pg, slide_html(s, i, len(slides), spec), f, W, H_POST)
            produced.append(f.name)
        if slides:
            # LinkedIn document carousel: one PDF page per slide
            from PIL import Image as _Im
            pages = [_Im.open(out / f"slide-{i:02d}.png").convert("RGB") for i in range(1, len(slides) + 1)]
            pages[0].save(out / "carousel.pdf", save_all=True, append_images=pages[1:], resolution=150)
            produced.append("carousel.pdf")
        if spec.get("story"):
            f = out / "story.png"
            shoot(pg, story_html(spec), f, W, H_STORY)
            produced.append(f.name)
        if spec.get("reel"):
            classic = spec["reel"].get("style") == "classic"
            if classic:
                doc, total = reel_html(spec)
                cuts, acc = [], 0
                for sc in spec["reel"]["scenes"][:-1]:
                    acc += sc["dur"]; cuts.append(acc)
                hits, booms, cover_t, bpm = [], [], 1.2, 96
            else:
                bpm = 118
                doc, total, cuts, hits, booms, cover_t = kinetic.reel_html(spec, page, logo, W, H_STORY, bpm)
            tmp = ENGINE / "_tmp.html"; tmp.write_text(doc)
            pg.set_viewport_size({"width": W, "height": H_STORY})
            pg.goto(tmp.as_uri()); pg.wait_for_selector("body[data-ready='1']", timeout=20000)
            frames = Path(tempfile.mkdtemp())
            n = int(total * FPS)
            for fi in range(n):
                pg.evaluate(f"render({fi / FPS})")
                pg.screenshot(path=str(frames / f"f{fi:05d}.jpg"), type="jpeg", quality=92)
            mp4 = out / "reel.mp4"
            wav = frames / "audio.wav"
            soundtrack(wav, total, cuts, bpm=bpm, seed=len(spec_path.parent.name), hits=hits, booms=booms)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%05d.jpg"),
                            "-i", str(wav),
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
            # cover frame for the reel thumbnail: the hook, fully on screen
            shutil.copy(frames / f"f{min(n - 1, int(cover_t * FPS)):05d}.jpg", out / "reel-cover.jpg")
            shutil.rmtree(frames)
            produced += ["reel.mp4", "reel-cover.jpg"]
        browser.close()
    (ENGINE / "_tmp.html").unlink(missing_ok=True)
    print(json.dumps({"dir": str(out), "files": produced}))


if __name__ == "__main__":
    main(sys.argv[1])
