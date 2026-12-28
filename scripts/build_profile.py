#!/usr/bin/env python3
"""Builds the record-sleeve profile.

  sleeve/cover.svg      the front cover, with a spinning record
  sleeve/tracklist.svg  side A (built) and side B (unreleased)
  sleeve/liner.svg      liner notes
  docs/index.html       the live page: every track is clickable and opens a pop-up

Edit the data below, then run:  python3 scripts/build_profile.py
No dependencies. The SVGs use CSS animation only, so they render in a GitHub README.
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W = 900
INK, PAPER = "#111111", "#F4EFE6"
ORANGE, BLUE, YELLOW = "#FF4B1F", "#2B3BFF", "#FFE600"
MUTED = "#B9B2A6"
HEAVY = "'Arial Black','Helvetica Neue',Impact,'Segoe UI',Arial,sans-serif"
SANS = "'Helvetica Neue',Helvetica,'Segoe UI',Arial,sans-serif"
REPO = "https://github.com/Yashvi-tank/"
LIVE_URL = "https://yashvi-tank.github.io/Yashvi-tank/"

# Side A: things that are built. (title, note, description, stack, link, link label)
SIDE_A = [
    ("gdpr-copilot", "compliance assistant",
     "Reads policies, code and documents, flags GDPR risk, and suggests a fix.",
     ["Python", "Streamlit", "OpenAI API", "SQLite"], REPO + "gdpr-copilot", "Open repository"),
    ("fraud-detection-api", "risk scoring",
     "Scores transactions with a rule engine, behavioural history and a Random Forest model.",
     ["FastAPI", "PostgreSQL", "scikit-learn", "Next.js"], REPO + "Fraud-detection-API", "Open repository"),
    ("real-estate-explorer", "geospatial map",
     "An interactive map of the Val-de-Marne housing market, built on French open data.",
     ["React", "FastAPI", "PostGIS"], REPO + "real-estate-explorer", "Open repository"),
    ("cinevault", "movie discovery",
     "A movie discovery platform with real-time search and filters on the TMDB API.",
     ["Flask", "PostgreSQL", "JavaScript"], REPO + "CineVault", "Open repository"),
    ("token-introspect", "security CLI",
     "Tells you who owns a GitHub or GitLab token and what it can reach, without ever printing it.",
     ["Python"], REPO + "token-introspect", "Open repository"),
    ("itinera", "recommendations",
     "A recommendation engine driven by user preferences.",
     ["React", "FastAPI", "Node.js", "PostgreSQL", "MongoDB", "Neo4j"],
     "https://github.com/Yashvi-tank?tab=repositories", "All repositories"),
]
# Side B: not built yet.
SIDE_B = [
    ("LLM applications", "Software with a language model at its core. Not built yet: this is the first one I am heading into the studio for."),
    ("RAG systems", "Giving a model the right documents at the right moment. Not built yet, and next on my list to build."),
    ("AI agents", "Models that plan, call tools and finish a task. Not built yet. The last track on the record, for now."),
]
LINER = [
    ("Based in", "Paris, France"),
    ("Studied", "B.Sc. Computer Science, EPITA Paris"),
    ("Day to day", "Full-stack work at Askeal: React, Node.js, TypeScript, auth flows, databases"),
    ("Open to", "Opportunities, new connections and collaborations"),
]
OPEN_LINE = ["OPEN TO OPPORTUNITIES", "OPEN TO CONNECT", "OPEN TO COLLABORATE"]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def t(x, y, s, size, fill=INK, family=SANS, weight=700, anchor="start", spacing=0, fit=None, extra=""):
    f = f' textLength="{fit}" lengthAdjust="spacingAndGlyphs"' if fit else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" fill="{fill}" text-anchor="{anchor}"{f}{extra}>{esc(s)}</text>')


def svg(h, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}">'
            f'<style>{css}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><clipPath id="c"><rect width="{W}" height="{h}" rx="8"/></clipPath></defs>'
            f'<g clip-path="url(#c)">{body}</g></svg>\n')


def record(cx, cy, r, label=YELLOW):
    g = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>']
    for k in range(int(r * .42), r - 4, 7):
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{k}" fill="none" stroke="#2b2b2b" stroke-width="1"/>')
    # sheen: two soft wedges
    for a in (0, 180):
        g.append(f'<path transform="rotate({a} {cx} {cy})" d="M{cx},{cy} L{cx + r * .94:.0f},{cy - r * .28:.0f} A{r} {r} 0 0 1 {cx + r * .94:.0f},{cy + r * .28:.0f} Z" fill="#fff" opacity=".07"/>')
    lr = r * .36
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{lr:.0f}" fill="{label}"/>')
    g.append(t(cx, cy - lr * .42, "SIDE A", lr * .2, INK, HEAVY, 900, "middle", 2))
    g.append(t(cx, cy + lr * .52, "AI SOFTWARE", lr * .14, INK, SANS, 700, "middle", 2))
    g.append(t(cx, cy + lr * .72, "DEVELOPER", lr * .14, INK, SANS, 700, "middle", 2))
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .03:.1f}" fill="{PAPER}"/>')
    return f'<g class="spin" style="transform-origin:{cx}px {cy}px">{"".join(g)}</g>'


# ───────────────────────── cover ─────────────────────────
def cover():
    H = 500
    period = 780
    css = (".spin{animation:spin 7s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
           f".mq{{animation:mq 16s linear infinite}}@keyframes mq{{to{{transform:translateX(-{period}px)}}}}")
    line = "   ✦   ".join(OPEN_LINE) + "   ✦"
    b = [f'<rect width="{W}" height="{H}" fill="{BLUE}"/>',
         record(612, 228, 205),
         f'<rect width="500" height="{H}" fill="{ORANGE}"/>',
         f'<rect x="494" width="6" height="{H}" fill="{INK}" opacity=".18"/>',
         t(36, 46, "YT—2026   ·   STEREO   ·   RECORDED IN PARIS", 11, INK, SANS, 700, spacing=2.5),
         t(30, 236, "YASHVI", 124, INK, HEAVY, 900, fit=440),
         t(30, 346, "TANK", 124, INK, HEAVY, 900, fit=300),
         f'<rect x="36" y="376" width="428" height="42" fill="{INK}"/>',
         t(52, 403, "AI SOFTWARE DEVELOPER", 17, YELLOW, SANS, 700, spacing=4, fit=396),
         t(W - 30, 46, "6 TRACKS  +  3 UNRELEASED", 11, PAPER, SANS, 700, "end", 2.5),
         f'<rect y="452" width="{W}" height="48" fill="{YELLOW}"/>',
         '<g class="mq">' + "".join(t(20 + k * period, 482, line, 15, INK, SANS, 700, spacing=3, fit=period - 40) for k in range(3)) + '</g>']
    return svg(H, "".join(b), css)


# ───────────────────────── tracklist ─────────────────────────
def eq(x, y, color, seed):
    rnd = random.Random(seed)
    out = []
    for k in range(4):
        d = rnd.uniform(.5, 1.1)
        out.append(f'<rect class="eq" style="animation-duration:{d:.2f}s;animation-delay:-{rnd.uniform(0, 1):.2f}s;transform-origin:{x + k * 9}px {y}px" '
                   f'x="{x + k * 9}" y="{y - 26}" width="5" height="26" fill="{color}"/>')
    return "".join(out)


def tracklist():
    row, top = 64, 128
    yb = top + len(SIDE_A) * row + 16          # where side B starts
    H = yb + 96 + len(SIDE_B) * 58 + 26
    css = (".eq{animation:eq .8s ease-in-out infinite alternate;transform:scaleY(.25)}@keyframes eq{to{transform:scaleY(1)}}"
           ".rec{animation:rec 1.2s step-end infinite}@keyframes rec{50%{opacity:.15}}")
    b = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
         t(34, 84, "SIDE A", 62, YELLOW, HEAVY, 900, fit=250),
         t(W - 36, 60, "THE TRACKLIST", 11, PAPER, SANS, 700, "end", 3),
         t(W - 36, 80, "EVERYTHING HERE IS BUILT", 11, MUTED, SANS, 700, "end", 3)]
    for i, (title, note, _d, stack, *_r) in enumerate(SIDE_A):
        y = top + i * row
        b.append(f'<line x1="36" y1="{y - 18}" x2="{W - 36}" y2="{y - 18}" stroke="#333"/>')
        b.append(t(36, y + 18, f"{i + 1:02d}", 26, ORANGE, HEAVY, 900))
        b.append(t(104, y + 12, title, 25, PAPER, SANS, 700))
        b.append(t(104, y + 32, "feat. " + " · ".join(stack), 12.5, MUTED, SANS, 400, spacing=.3))
        b.append(t(W - 96, y + 16, note.upper(), 10.5, YELLOW, SANS, 700, "end", 2.5))
        b.append(eq(W - 70, y + 26, ORANGE, i))
    b.append(f'<rect y="{yb}" width="{W}" height="{H - yb}" fill="{BLUE}"/>')
    b.append(t(34, yb + 74, "SIDE B", 62, PAPER, HEAVY, 900, fit=250))
    b.append(t(W - 36, yb + 50, "UNRELEASED", 11, YELLOW, SANS, 700, "end", 3))
    b.append(t(W - 36, yb + 70, "NOT BUILT YET", 11, PAPER, SANS, 700, "end", 3))
    for i, (title, _d) in enumerate(SIDE_B):
        y = yb + 122 + i * 58
        b.append(f'<line x1="36" y1="{y - 22}" x2="{W - 36}" y2="{y - 22}" stroke="#fff" stroke-opacity=".3"/>')
        b.append(t(36, y + 14, f"B{i + 1}", 26, YELLOW, HEAVY, 900))
        b.append(t(104, y + 16, title.upper(), 30, "none", HEAVY, 900, spacing=1,
                   extra=f' stroke="{PAPER}" stroke-width="1.2"'))
        b.append(f'<rect x="{W - 190}" y="{y - 8}" width="154" height="28" rx="14" fill="{INK}"/>')
        b.append(f'<circle class="rec" cx="{W - 172}" cy="{y + 6}" r="5" fill="{ORANGE}"/>')
        b.append(t(W - 158, y + 10, "IN THE STUDIO", 10, PAPER, SANS, 700, spacing=2))
    return svg(H, "".join(b), css)


# ───────────────────────── liner notes ─────────────────────────
def liner():
    H = 236
    rnd = random.Random(8)
    b = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
         f'<rect width="{W}" height="10" fill="{ORANGE}"/>',
         t(36, 56, "LINER NOTES", 13, INK, HEAVY, 900, spacing=4)]
    for i, (k, v) in enumerate(LINER):
        y = 96 + i * 32
        b.append(t(36, y, k.upper(), 10.5, ORANGE, SANS, 700, spacing=2.5))
        b.append(t(150, y, v, 15.5, INK, SANS, 400))
    x = W - 190
    while x < W - 40:                                   # barcode, decorative
        w = rnd.choice([1.5, 1.5, 3, 4.5])
        b.append(f'<rect x="{x:.1f}" y="28" width="{w}" height="46" fill="{INK}"/>')
        x += w + rnd.choice([1.5, 3])
    b.append(t(W - 40, 90, "YT—2026", 10.5, INK, SANS, 700, "end", 3))
    b.append(t(W - 40, H - 24, "SAY HELLO.", 30, BLUE, HEAVY, 900, "end"))
    return svg(H, "".join(b))


# ───────────────────────── live page ─────────────────────────
PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yashvi Tank · the record</title>
<meta name="description" content="Yashvi Tank, AI Software Developer. A record sleeve with a clickable tracklist of projects.">
<style>
:root{--ink:#111;--paper:#F4EFE6;--orange:#FF4B1F;--blue:#2B3BFF;--yellow:#FFE600;--muted:#B9B2A6}
*{box-sizing:border-box}
html,body{margin:0;background:var(--paper);color:var(--ink);font-family:'Helvetica Neue',Helvetica,'Segoe UI',Arial,sans-serif}
.heavy{font-family:'Arial Black','Helvetica Neue',Impact,'Segoe UI',Arial,sans-serif;font-weight:900}
.caps{text-transform:uppercase;letter-spacing:.22em;font-weight:700;font-size:11px}
button{font:inherit;color:inherit}
.wrap{max-width:1100px;margin:0 auto}
/* cover */
.cover{display:grid;grid-template-columns:55% 45%;background:var(--blue);position:relative;overflow:hidden;min-height:min(78vh,620px)}
.sleeve{background:var(--orange);padding:34px 36px 40px;display:flex;flex-direction:column;justify-content:space-between;position:relative;z-index:2;box-shadow:8px 0 0 rgba(17,17,17,.18)}
.name{font-size:clamp(64px,13vw,170px);line-height:.84;letter-spacing:-.03em;margin:30px 0 26px}
.role{display:inline-block;background:var(--ink);color:var(--yellow);padding:13px 18px;letter-spacing:.3em;font-size:clamp(11px,1.5vw,16px)}
.deck{position:relative;z-index:1}
.deck .meta{position:absolute;top:34px;right:30px;color:var(--paper);text-align:right}
.vinyl{position:absolute;top:50%;left:-22%;width:min(78vh,96%);aspect-ratio:1;transform:translateY(-50%);border-radius:50%;
 background:repeating-radial-gradient(circle,#111 0 3px,#242424 3px 4px);animation:spin 7s linear infinite}
.vinyl::before{content:"";position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 20deg,transparent 0 40deg,rgba(255,255,255,.09) 55deg,transparent 75deg 220deg,rgba(255,255,255,.09) 235deg,transparent 255deg)}
.vinyl .lab{position:absolute;inset:32%;border-radius:50%;background:var(--yellow);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-size:clamp(7px,1vw,11px);letter-spacing:.2em;font-weight:700;gap:26%}
.vinyl .lab::after{content:"";position:absolute;width:9%;aspect-ratio:1;border-radius:50%;background:var(--paper)}
body.playing .vinyl{animation-duration:2.2s}
@keyframes spin{to{transform:translateY(-50%) rotate(360deg)}}
.marquee{background:var(--yellow);overflow:hidden;white-space:nowrap;padding:15px 0;font-size:14px;letter-spacing:.24em;font-weight:700}
.marquee span{display:inline-block;animation:mq 22s linear infinite;padding-right:0}
@keyframes mq{to{transform:translateX(-50%)}}
/* sides */
.side{padding:44px 36px 34px}
.a{background:var(--ink);color:var(--paper)}
.b{background:var(--blue);color:var(--paper)}
.head{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:22px}
.head h2{font-size:clamp(44px,7vw,74px);line-height:.9;margin:0;letter-spacing:-.02em}
.a .head h2{color:var(--yellow)}
.head .caps{text-align:right;line-height:1.9}
.track{display:grid;grid-template-columns:64px 1fr auto 44px;align-items:center;gap:6px 14px;width:100%;text-align:left;background:none;border:0;border-top:1px solid #333;padding:17px 12px;cursor:pointer;transition:background .18s,color .18s,padding .18s}
.b .track{border-top-color:rgba(255,255,255,.3)}
.track .n{font-size:26px;color:var(--orange)}
.b .track .n{color:var(--yellow)}
.track .ti{font-size:clamp(19px,2.6vw,27px);font-weight:700;display:block}
.track .ft{font-size:13px;color:var(--muted);display:block;margin-top:4px}
.track .no{color:var(--yellow)}
.b .track .ti{font-family:'Arial Black','Helvetica Neue',Impact,Arial,sans-serif;font-weight:900;text-transform:uppercase;color:transparent;-webkit-text-stroke:1.2px var(--paper);letter-spacing:.03em}
.pill{background:var(--ink);color:var(--paper);border-radius:99px;padding:8px 14px 8px 12px;display:inline-flex;align-items:center;gap:9px}
.pill i{width:9px;height:9px;border-radius:50%;background:var(--orange);animation:rec 1.2s step-end infinite}
@keyframes rec{50%{opacity:.15}}
.eq{display:flex;gap:4px;align-items:flex-end;height:26px}
.eq i{width:5px;height:100%;background:var(--orange);transform-origin:bottom;transform:scaleY(.25);animation:eq .8s ease-in-out infinite alternate;animation-play-state:paused}
.eq i:nth-child(2){animation-duration:.55s}.eq i:nth-child(3){animation-duration:1s}.eq i:nth-child(4){animation-duration:.7s}
@keyframes eq{to{transform:scaleY(1)}}
.track:hover,.track:focus-visible,.track.on{background:var(--orange);color:var(--ink);padding-left:22px;outline:none}
.b .track:hover,.b .track:focus-visible,.b .track.on{background:var(--yellow)}
.track:hover .n,.track:hover .ft,.track:hover .no,.track.on .n,.track.on .ft,.track.on .no,.track:focus-visible .n,.track:focus-visible .ft,.track:focus-visible .no{color:var(--ink)}
.b .track:hover .ti,.b .track.on .ti,.b .track:focus-visible .ti{-webkit-text-stroke-color:var(--ink)}
.track:hover .eq i,.track.on .eq i{background:var(--ink);animation-play-state:running}
/* liner */
.liner{padding:44px 36px 60px;border-top:10px solid var(--orange);display:grid;grid-template-columns:1fr auto;gap:30px;align-items:end}
.liner dl{display:grid;grid-template-columns:120px 1fr;gap:12px 16px;margin:22px 0 0;font-size:16px}
.liner dt{color:var(--orange);padding-top:4px}
.liner dd{margin:0}
.hello{font-size:clamp(34px,5vw,56px);color:var(--blue);line-height:.9;text-align:right}
.links{margin-top:18px;text-align:right}
.links a{color:var(--ink);margin-left:20px;text-decoration:none;border-bottom:3px solid var(--ink);padding-bottom:3px}
.links a:hover{color:var(--orange);border-color:var(--orange)}
/* pop-up */
.veil{position:fixed;inset:0;background:rgba(17,17,17,.72);display:grid;place-items:center;padding:18px;opacity:0;pointer-events:none;transition:opacity .2s;z-index:20}
.veil.show{opacity:1;pointer-events:auto}
.pop{width:min(760px,100%);background:var(--paper);display:grid;grid-template-columns:230px 1fr;box-shadow:14px 14px 0 var(--ink);transform:translateY(18px) rotate(-1.2deg) scale(.96);transition:transform .32s cubic-bezier(.2,.9,.2,1.15);position:relative}
.veil.show .pop{transform:none}
.pop .art{background:var(--accent,var(--orange));padding:22px;display:flex;flex-direction:column;justify-content:space-between;min-height:320px;overflow:hidden;position:relative}
.pop .art .num{font-size:92px;line-height:.8;letter-spacing:-.04em;position:relative;z-index:1}
.mini{position:absolute;right:-96px;bottom:-96px;width:210px;aspect-ratio:1;border-radius:50%;background:repeating-radial-gradient(circle,#111 0 3px,#242424 3px 4px);animation:spin2 2.2s linear infinite}
.mini::after{content:"";position:absolute;inset:34%;border-radius:50%;background:var(--paper)}
@keyframes spin2{to{transform:rotate(360deg)}}
.pop .info{padding:26px 28px 24px}
.pop h3{font-size:clamp(26px,4.4vw,40px);line-height:.95;margin:10px 0 14px;letter-spacing:-.02em;overflow-wrap:anywhere}
.pop p{font-size:16px;line-height:1.5;margin:0 0 18px}
.chips{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:22px}
.chips span{border:2px solid var(--ink);padding:5px 10px;font-size:10.5px;letter-spacing:.14em;font-weight:700;text-transform:uppercase}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.go{background:var(--ink);color:var(--paper);text-decoration:none;padding:14px 18px;transition:background .15s,color .15s}
.go:hover{background:var(--accent,var(--orange));color:var(--ink)}
.nav{border:2px solid var(--ink);background:none;width:46px;height:46px;cursor:pointer;font-size:15px}
.nav:hover{background:var(--ink);color:var(--paper)}
.x{position:absolute;top:-16px;right:-16px;width:44px;height:44px;border-radius:50%;border:0;background:var(--ink);color:var(--paper);font-size:20px;cursor:pointer}
.x:hover{background:var(--orange);color:var(--ink)}
@media (max-width:720px){
 .cover{grid-template-columns:1fr;min-height:0}.deck{height:230px}.vinyl{left:auto;right:-18%;width:300px}
 .track{grid-template-columns:44px 1fr 34px}.track .no{display:none}
 .liner{grid-template-columns:1fr}.hello,.links{text-align:left}.links a{margin:0 20px 0 0}
 .pop{grid-template-columns:1fr}.pop .art{min-height:120px;flex-direction:row;align-items:flex-start}.x{top:8px;right:8px}
 .liner dl{grid-template-columns:1fr;gap:2px}.liner dt{margin-top:12px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<div class="wrap">
  <header class="cover">
    <div class="sleeve">
      <div class="caps">YT—2026 &nbsp;·&nbsp; Stereo &nbsp;·&nbsp; Recorded in Paris</div>
      <div>
        <h1 class="name heavy">YASHVI<br>TANK</h1>
        <div class="role caps">AI Software Developer</div>
      </div>
    </div>
    <div class="deck">
      <div class="vinyl"><div class="lab"><span class="heavy">SIDE A</span><span>AI SOFTWARE<br>DEVELOPER</span></div></div>
      <div class="meta caps">6 tracks + 3 unreleased<br>pick a track</div>
    </div>
  </header>
  <div class="marquee"><span>__MARQUEE__</span></div>
  <section class="side a">
    <div class="head"><h2 class="heavy">SIDE A</h2><div class="caps">The tracklist<br><span style="color:var(--muted)">everything here is built</span></div></div>
    __TRACKS_A__
  </section>
  <section class="side b">
    <div class="head"><h2 class="heavy">SIDE B</h2><div class="caps"><span style="color:var(--yellow)">Unreleased</span><br>not built yet</div></div>
    __TRACKS_B__
  </section>
  <footer class="liner">
    <div>
      <div class="heavy caps" style="font-size:13px">Liner notes</div>
      <dl>__LINER__</dl>
    </div>
    <div>
      <div class="hello heavy">SAY<br>HELLO.</div>
      <div class="links caps"><a href="https://www.linkedin.com/in/yashvi-tank-247b2230/">LinkedIn</a><a href="https://github.com/Yashvi-tank">GitHub</a></div>
    </div>
  </footer>
</div>
<div class="veil" id="veil">
  <div class="pop" id="pop" role="dialog" aria-modal="true" aria-labelledby="p-title">
    <button class="x" id="x" aria-label="Close">×</button>
    <div class="art"><div class="caps" id="p-state"></div><div class="num heavy" id="p-num"></div><div class="mini"></div></div>
    <div class="info">
      <div class="caps" id="p-note" style="color:#6b655c"></div>
      <h3 class="heavy" id="p-title"></h3>
      <p id="p-desc"></p>
      <div class="chips" id="p-chips"></div>
      <div class="row">
        <a class="go caps" id="p-go" target="_blank" rel="noopener"></a>
        <button class="nav" id="prev" aria-label="Previous track">◀</button>
        <button class="nav" id="next" aria-label="Next track">▶</button>
      </div>
    </div>
  </div>
</div>
<script>
const T = __DATA__;
const ACC = ['#FF4B1F', '#FFE600', '#2B3BFF'];
const veil = document.getElementById('veil'), $ = id => document.getElementById(id);
const rows = [...document.querySelectorAll('.track')];
let cur = -1;
function show(i){
  cur = (i + T.length) % T.length; const d = T[cur];
  rows.forEach((r, k) => r.classList.toggle('on', k === cur));
  const acc = d.built ? ACC[cur % 3] : '#FFE600';
  $('pop').style.setProperty('--accent', acc);
  document.querySelector('.pop .art').style.color = acc === '#2B3BFF' ? '#F4EFE6' : '#111';
  $('p-state').textContent = d.built ? 'Now playing' : 'In the studio';
  $('p-num').textContent = d.num; $('p-note').textContent = d.note;
  $('p-title').textContent = d.title; $('p-desc').textContent = d.desc;
  $('p-chips').innerHTML = ''; d.stack.forEach(s => { const e = document.createElement('span'); e.textContent = s; $('p-chips').appendChild(e); });
  $('p-go').href = d.href; $('p-go').textContent = d.label + '  →';
  veil.classList.add('show'); document.body.classList.add('playing');
  try { history.replaceState(null, '', '#' + d.id); } catch (e) {}
}
function hide(){
  veil.classList.remove('show'); document.body.classList.remove('playing');
  rows.forEach(r => r.classList.remove('on')); cur = -1;
  try { history.replaceState(null, '', location.pathname); } catch (e) {}
}
rows.forEach((r, i) => r.addEventListener('click', () => show(i)));
$('x').addEventListener('click', hide);
$('prev').addEventListener('click', () => show(cur - 1));
$('next').addEventListener('click', () => show(cur + 1));
veil.addEventListener('click', e => { if (e.target === veil) hide(); });
document.addEventListener('keydown', e => {
  if (cur < 0) return;
  if (e.key === 'Escape') hide(); if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1);
});
const start = T.findIndex(d => d.id === location.hash.slice(1)); if (start >= 0) show(start);
</script>
</body>
</html>
"""


def live_page():
    data, ra, rb = [], [], []
    eqs = '<span class="eq"><i></i><i></i><i></i><i></i></span>'
    for i, (title, note, desc, stack, href, lab) in enumerate(SIDE_A):
        num = f"{i + 1:02d}"
        data.append(dict(id=title, num=num, title=title, note=note, desc=desc, stack=stack, href=href, label=lab, built=True))
        ra.append(f'<button class="track"><span class="n heavy">{num}</span><span><span class="ti">{esc(title)}</span>'
                  f'<span class="ft">feat. {esc(" · ".join(stack))}</span></span><span class="no caps">{esc(note)}</span>{eqs}</button>')
    for i, (title, desc) in enumerate(SIDE_B):
        num = f"B{i + 1}"
        data.append(dict(id=title.lower().replace(" ", "-"), num=num, title=title, note="unreleased", desc=desc, stack=[],
                         href=REPO + "Ai-Engineering-Lab", label="Open AI Engineering Lab", built=False))
        rb.append(f'<button class="track"><span class="n heavy">{num}</span><span><span class="ti">{esc(title)}</span></span>'
                  f'<span class="no pill caps"><i></i>In the studio</span><span></span></button>')
    mq = " &nbsp; ✦ &nbsp; ".join(OPEN_LINE * 4) + " &nbsp; ✦ &nbsp; "
    liner_html = "".join(f'<dt class="caps">{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in LINER)
    return (PAGE.replace("__TRACKS_A__", "\n".join(ra)).replace("__TRACKS_B__", "\n".join(rb))
            .replace("__MARQUEE__", mq + mq).replace("__LINER__", liner_html).replace("__DATA__", json.dumps(data)))


if __name__ == "__main__":
    (ROOT / "sleeve").mkdir(exist_ok=True)
    (ROOT / "docs").mkdir(exist_ok=True)
    for name, fn in [("cover", cover), ("tracklist", tracklist), ("liner", liner)]:
        (ROOT / "sleeve" / f"{name}.svg").write_text(fn(), encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(live_page(), encoding="utf-8")
    print("built sleeve/*.svg and docs/index.html")
