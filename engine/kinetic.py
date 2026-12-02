"""Kinetic-typography reels for whatai.did.

A reel is a list of scenes. Python lays out the timeline (scene starts, word
pop times, hit sounds) and the page renders any time t deterministically via
render(t), so every frame is exact.

Scene types (field "type", default "words"):
  hook   huge words that pop one by one (first scene).        fields: text, kicker?
  words  words pop one by one, big and centred.               fields: text, kicker?, sub?, size?
  stat   number counts up, punch + burst, label pops below.   fields: value ("+68%", "2x", "500K"), label, kicker?
  list   title, then items fly in one by one.                  fields: title, items[], kicker?
  cta    question pops in, then a pulsing follow button.       fields: text, sub?, button?
Markup in text: *coral*, _cyan_, **boxed** (white text on a coral block that wipes in).
Mark each word separately: "*two* *words*". A "\\n" token forces a line break.
"dur" is optional; it is computed from the word count if missing.
"""
import html, json, re

PACE = {"hook": 0.20, "words": 0.17, "cta": 0.17}
HOLD = {"hook": 1.1, "words": 1.2, "cta": 1.6}


def _md(word):
    t = html.escape(word)
    t = re.sub(r"\*\*(.+?)\*\*", r'<b class="box"><i></i><span>\1</span></b>', t)
    t = re.sub(r"\*(.+?)\*", r'<span class="hl">\1</span>', t)
    t = re.sub(r"(?<![\w])_(.+?)_(?![\w])", r'<span class="hl2">\1</span>', t)
    return t


def _words(text):
    out = []
    for line in text.split("\n"):
        if out:
            out.append(None)  # line break
        out += [w for w in line.split(" ") if w]
    return out


def timeline(scenes):
    """Fill in dur, word start times and sound hits. Returns (scenes, total, cuts, hits, booms)."""
    t0, cuts, hits, booms = 0.0, [], [], []
    for i, sc in enumerate(scenes):
        typ = sc.setdefault("type", "hook" if i == 0 else "words")
        sc["start"] = t0
        if typ in ("hook", "words", "cta"):
            ws = [w for w in _words(sc["text"]) if w]
            pace = sc.get("pace", PACE[typ])
            sc["wt"] = [0.18 + j * pace for j in range(len(ws))]
            end = sc["wt"][-1] if ws else 0
            if typ == "cta":
                sc["bt"] = end + 0.45
                end = sc["bt"]
            sc.setdefault("dur", round(end + HOLD[typ] + (0.9 if sc.get("sub") else 0), 2))
            hits += [t0 + x for x in sc["wt"]]
        elif typ == "stat":
            ws = _words(sc.get("label", ""))
            sc["wt"] = [1.25 + j * 0.12 for j in range(len([w for w in ws if w]))]
            sc.setdefault("dur", 3.2)
            booms.append(t0 + 1.15)
        elif typ == "list":
            sc["it"] = [0.75 + j * 0.55 for j in range(len(sc["items"]))]
            sc.setdefault("dur", round(sc["it"][-1] + 1.8, 2))
            hits += [t0 + x for x in sc["it"]]
        t0 += sc["dur"]
        cuts.append(t0)
    return scenes, round(t0, 2), cuts[:-1], hits, booms


def _wordspans(text, cls=""):
    parts = []
    for w in _words(text):
        parts.append('<br>' if w is None else f'<span class="w {cls}">{_md(w)}</span>')
    return " ".join(parts)


def _kick(sc):
    return f'<div class="mono kicker kk" style="justify-content:center;margin-bottom:48px">{html.escape(sc["kicker"])}</div>' if sc.get("kicker") else ""


def _scene(i, sc):
    typ = sc["type"]
    if typ in ("hook", "words", "cta"):
        size = sc.get("size", {"hook": 150, "words": 124, "cta": 118}[typ])
        sub = f'<div class="body sub" style="margin-top:56px;font-size:46px;text-align:center">{html.escape(sc["sub"])}</div>' if sc.get("sub") else ""
        btn = ""
        if typ == "cta":
            btn = f'<div class="btnwrap"><div class="btn mono">{html.escape(sc.get("button", "Follow @whatai.did"))}</div></div>'
        body = f'{_kick(sc)}<div class="title fitme" data-size="{size}" style="font-size:{size}px">{_wordspans(sc["text"])}</div>{sub}{btn}'
    elif typ == "stat":
        m = re.match(r"^([^\d]*)([\d.,]+)(.*)$", sc["value"])
        pre, num, suf = (m.group(1), m.group(2), m.group(3)) if m else ("", "0", sc["value"])
        dec = len(num.split(".")[1]) if "." in num else 0
        body = (f'{_kick(sc)}<div class="ring"></div><div class="num" data-to="{num.replace(",", "")}" data-dec="{dec}" '
                f'data-pre="{html.escape(pre)}" data-suf="{html.escape(suf)}">{html.escape(sc["value"])}</div>'
                f'<div class="title fitme" data-size="80" style="font-size:80px;margin-top:40px">{_wordspans(sc.get("label", ""))}</div>')
    elif typ == "list":
        items = "".join(f'<div class="item"><span class="n">{j + 1:02d}</span><span class="t">{_md(it)}</span></div>' for j, it in enumerate(sc["items"]))
        body = f'{_kick(sc)}<div class="title ltitle">{_wordspans(sc.get("title", ""))}</div><div class="items">{items}</div>'
    else:
        raise ValueError(f"unknown scene type {typ}")
    return f'<div class="scene {typ}" id="s{i}"><div class="inner">{body}</div></div>'


CSS = """
.scene{position:absolute;left:70px;right:70px;top:300px;bottom:470px;display:flex;align-items:center;justify-content:center;opacity:0}
.inner{width:100%;text-align:center;will-change:transform}
.scene .title{line-height:1.04}
.w{display:inline-block;opacity:0;transform-origin:50% 80%}
.hl{color:var(--coral);text-shadow:0 0 40px rgba(255,90,79,.45)}
.hl2{color:var(--cyan);text-shadow:0 0 40px rgba(110,216,242,.4)}
.box{position:relative;display:inline-block;padding:0 .14em;font-weight:700}
.box i{position:absolute;inset:.06em 0 .02em 0;background:var(--coral);border-radius:.08em;transform-origin:left center;transform:scaleX(0)}
.box span{position:relative;color:#fff}
.num{font-family:Grotesk;font-weight:700;font-size:300px;line-height:.9;color:var(--coral);letter-spacing:-.04em;text-shadow:0 0 90px rgba(255,90,79,.55)}
.ring{position:absolute;left:50%;top:50%;width:300px;height:300px;margin:-150px 0 0 -150px;border:6px solid var(--coral);border-radius:50%;opacity:0}
.stat .inner{position:relative}
.ltitle{font-size:96px;margin-bottom:60px}
.items{display:flex;flex-direction:column;gap:30px;text-align:left}
.item{display:flex;gap:30px;align-items:center;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);border-radius:26px;padding:32px 40px;opacity:0}
.item .n{font-family:Mono;font-weight:700;font-size:40px;color:var(--coral)}
.item .t{font-family:Grotesk;font-weight:700;font-size:58px;line-height:1.12}
.btnwrap{display:flex;justify-content:center;margin-top:80px}
.btn{font-size:36px;color:var(--bg);background:var(--coral);padding:30px 56px;border-radius:999px;opacity:0;box-shadow:0 0 60px rgba(255,90,79,.5)}
.sub,.kk{opacity:0}
#flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none}
.pt{position:absolute;width:14px;height:14px;background:var(--coral);opacity:.35}
.pt.c{background:var(--cyan)}
"""

JS = r"""
const S = __SCENES__, T = __TOTAL__, BEAT = __BEAT__;
const cl = x => Math.min(Math.max(x, 0), 1);
const eo = x => 1 - Math.pow(1 - cl(x), 3);
const ei = x => Math.pow(cl(x), 3);
const spring = x => x <= 0 ? 0 : 1 - Math.exp(-7 * x) * Math.cos(11 * x);   // overshoots ~1.15
const fitAll = () => document.querySelectorAll('.fitme').forEach(el => {
  const box = el.closest('.scene'); let fs = +el.dataset.size;
  el.closest('.scene').style.opacity = 1;
  while ((el.scrollWidth > el.clientWidth + 2 || el.closest('.inner').scrollHeight > box.clientHeight) && fs > 40) { fs -= 4; el.style.fontSize = fs + 'px'; }
  el.closest('.scene').style.opacity = 0;
});
function pop(el, lt, j) {
  const p = spring((lt) / 0.55);
  el.style.opacity = cl(lt / 0.08);
  const r = (j % 2 ? 1 : -1) * 7 * (1 - eo(lt / 0.35));
  el.style.transform = `translateY(${(1 - p) * 70}px) scale(${0.35 + 0.65 * p}) rotate(${r}deg)`;
  el.style.filter = `blur(${Math.max(0, 1 - lt / 0.18) * 10}px)`;
  const bx = el.querySelector('.box i'); if (bx) bx.style.transform = `scaleX(${eo((lt - 0.12) / 0.3)})`;
}
function render(t) {
  S.forEach((sc, i) => {
    const el = document.getElementById('s' + i), lt = t - sc.start;
    const on = lt >= 0 && lt < sc.dur; el.style.opacity = on ? 1 : 0; if (!on) return;
    const inner = el.querySelector('.inner');
    // punch-in at start, whip out at the end, slow push in between
    const pin = eo(lt / 0.28), outp = ei((lt - (sc.dur - 0.22)) / 0.22), dir = i % 2 ? -1 : 1;
    const sc0 = (i === 0 ? 1 : 1.22 - 0.22 * pin) * (1 + 0.035 * lt / sc.dur);
    inner.style.transform = `translateX(${dir * 1150 * outp}px) scale(${sc0}) skewX(${-dir * 12 * outp}deg)`;
    inner.style.filter = `blur(${(i === 0 ? 0 : (1 - pin) * 14) + outp * 18}px)`;
    el.querySelectorAll('.kk').forEach(k => { k.style.opacity = eo(lt / 0.3); });
    if (sc.wt) el.querySelectorAll('.w').forEach((w, j) => pop(w, lt - sc.wt[j], j));
    if (sc.type === 'stat') {
      const n = el.querySelector('.num'), to = +n.dataset.to, dec = +n.dataset.dec;
      const p = eo((lt - 0.15) / 1.0), v = to * p;
      n.textContent = n.dataset.pre + (dec ? v.toFixed(dec) : Math.round(v).toLocaleString('en-US')) + n.dataset.suf;
      const hit = lt - 1.15, punch = hit > 0 ? 1 + 0.18 * Math.exp(-hit * 6) * Math.cos(hit * 14) : 0.8 + 0.2 * eo(lt / 0.3);
      n.style.transform = `scale(${punch})`; n.style.opacity = eo(lt / 0.15);
      const r = el.querySelector('.ring');
      r.style.opacity = hit > 0 ? Math.max(0, 0.8 - hit * 1.2) : 0; r.style.transform = `scale(${hit > 0 ? 1 + hit * 4 : 1})`;
    }
    if (sc.type === 'list') {
      el.querySelector('.ltitle').querySelectorAll('.w').forEach((w, j) => pop(w, lt - 0.1 - j * 0.08, j));
      el.querySelectorAll('.item').forEach((it, j) => {
        const q = lt - sc.it[j], p = spring(q / 0.6);
        it.style.opacity = cl(q / 0.1); it.style.transform = `translateX(${(1 - p) * 500}px)`;
      });
    }
    const last = sc.wt && sc.wt.length ? sc.wt[sc.wt.length - 1] : 0;
    el.querySelectorAll('.sub').forEach(s => { const p = eo((lt - last - 0.4) / 0.4); s.style.opacity = p; s.style.transform = `translateY(${(1 - p) * 30}px)`; });
    if (sc.type === 'cta') {
      const b = el.querySelector('.btn'), q = lt - sc.bt;
      b.style.opacity = cl(q / 0.1);
      b.style.transform = `scale(${(0.4 + 0.6 * spring(q / 0.6)) * (1 + 0.05 * Math.max(0, Math.sin((q) * Math.PI / BEAT)))})`;
    }
  });
  // flash on every cut
  let fl = 0; S.forEach(sc => { const d = t - sc.start; if (d >= 0 && d < 0.18 && sc.start > 0) fl = 0.15 * (1 - d / 0.18); });
  document.getElementById('flash').style.opacity = fl;
  document.getElementById('bar').style.width = (100 * t / T) + '%';
  // beat-synced background
  const ph = (t % BEAT) / BEAT, pulse = Math.exp(-ph * 5);
  const f = document.querySelector('.frame');
  f.style.backgroundPosition = `0 0, 0 0, 0 ${t * 60}px, ${t * 30}px 0`;
  const g = document.getElementById('glow');
  g.style.transform = `translate(${Math.sin(t * 0.7) * 120}px, ${Math.cos(t * 0.55) * 160}px) scale(${1 + 0.12 * pulse})`;
  g.style.opacity = 0.75 + 0.25 * pulse;
  const g2 = document.getElementById('glow2');
  g2.style.transform = `translate(${Math.cos(t * 0.5) * 140}px, ${Math.sin(t * 0.6) * 120}px)`;
  document.getElementById('bglogo').style.transform = `rotate(${t * 6}deg) scale(${1 + 0.04 * pulse})`;
  document.querySelectorAll('.pt').forEach((p, k) => {
    const sp = 40 + (k * 37) % 60, x = (k * 173) % 1080, y = 1920 - ((t * sp + k * 211) % 2100);
    p.style.transform = `translate(${x + Math.sin(t + k) * 30}px, ${y}px) rotate(${t * (k % 2 ? 90 : -70)}deg)`;
  });
}
document.fonts.ready.then(() => { fitAll(); render(0); document.body.dataset.ready = '1'; });
"""


def reel_html(spec, page, logo, W, H, bpm):
    reel, handle = spec["reel"], spec.get("handle", "whatai.did")
    scenes, total, cuts, hits, booms = timeline([dict(s) for s in reel["scenes"]])
    divs = "".join(_scene(i, sc) for i, sc in enumerate(scenes))
    parts = "".join(f'<div class="pt{" c" if k % 3 == 0 else ""}"></div>' for k in range(14))
    js_scenes = [{k: sc.get(k) for k in ("type", "start", "dur", "wt", "it", "bt")} for sc in scenes]
    js = JS.replace("__SCENES__", json.dumps(js_scenes)).replace("__TOTAL__", str(total)).replace("__BEAT__", str(60 / bpm))
    inner = f"""<div class="frame">
<div id="glow" style="position:absolute;left:420px;top:150px;width:800px;height:800px;border-radius:50%;background:radial-gradient(rgba(255,90,79,0.28),transparent 65%)"></div>
<div id="glow2" style="position:absolute;left:-200px;top:1100px;width:800px;height:800px;border-radius:50%;background:radial-gradient(rgba(110,216,242,0.16),transparent 65%)"></div>
<div id="bglogo" style="position:absolute;right:-160px;bottom:80px;opacity:0.06">{logo(760, 'b')}</div>
{parts}
<div class="topbar" style="top:150px;left:90px;right:90px"><div class="handle">{logo(44, 't')} @{handle}</div><div class="mono" style="font-size:24px;color:var(--muted)">{html.escape(spec.get('series', 'What AI did today'))}</div></div>
<div style="position:absolute;left:90px;right:90px;top:240px;height:6px;background:rgba(255,255,255,0.08);border-radius:3px"><div id="bar" style="height:6px;background:var(--coral);border-radius:3px;width:0;box-shadow:0 0 16px var(--coral)"></div></div>
{divs}
<div id="flash"></div>
</div>"""
    doc = page(inner, W, H, CSS).replace("document.body.dataset.ready='1';", "") .replace("</body>", f"<script>{js}</script></body>")
    cover_t = scenes[0]["dur"] - 0.35
    return doc, total, cuts, hits, booms, cover_t
