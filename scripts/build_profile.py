#!/usr/bin/env python3
"""Builds the night-sky graphics for the profile README.

  assets/sky.svg            the title sky
  assets/constellation.svg  projects as stars, shared stack as the lines between them
  assets/horizon.svg        the closing horizon
  assets/star-*.svg         one card per star, shown when it is opened in the README

Edit the data below, then run:  python3 scripts/build_profile.py
No dependencies. The SVGs are self-contained (CSS animation only, no scripts,
no web fonts) so they render inside a GitHub README.
"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 900

SKY_TOP, SKY_BOTTOM = "#0B0C0E", "#17181B"
WHITE, SILVER, GREY, DIM = "#F2F3F5", "#C4C8CE", "#8A8F97", "#5E636B"
STAR_TINTS = ["#FFFFFF", "#FFFFFF", "#DDE7FF", "#C9D8FF", "#FFEBD6", "#FFD9B8"]
SANS = "'Helvetica Neue','Segoe UI',Helvetica,Arial,sans-serif"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def label(x, y, s, size, fill=WHITE, anchor="middle", weight=300, spacing=0, italic=False, upper=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" fill="{fill}" text-anchor="{anchor}"{st}>{esc(s.upper() if upper else s)}</text>')


def starfield(h, seed, density=1.0, keep_clear=()):
    """A photographic-looking field: mostly very faint points, a few bright ones with a soft halo."""
    rnd = random.Random(seed)
    area = W * h / 1000
    out = []

    def spot():
        while True:
            x, y = rnd.uniform(0, W), rnd.uniform(0, h)
            if not any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in keep_clear):
                return x, y

    for _ in range(int(area * 2.6 * density)):          # dust: barely visible
        x, y = rnd.uniform(0, W), rnd.uniform(0, h)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.25, .55):.2f}" fill="{rnd.choice(STAR_TINTS)}" opacity="{rnd.uniform(.12, .5):.2f}"/>')
    for _ in range(int(area * .35 * density)):          # ordinary stars, a few of them shimmer
        x, y = spot()
        tw = f' class="tw tw{rnd.randint(1, 5)}"' if rnd.random() < .35 else ""
        out.append(f'<circle{tw} cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.6, 1.0):.2f}" fill="{rnd.choice(STAR_TINTS)}" opacity="{rnd.uniform(.55, .95):.2f}"/>')
    for _ in range(int(area * .028 * density)):         # bright stars with a halo
        x, y = spot()
        col = rnd.choice(STAR_TINTS)
        r = rnd.uniform(1.1, 1.6)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 3.2:.1f}" fill="{col}" opacity=".22" filter="url(#soft)"/>'
                   f'<circle class="tw tw{rnd.randint(1, 5)}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{col}"/>')
    return "".join(out)


def milky_way(h, cx, cy, angle, rx, ry, opacity=.55, seed=4):
    """A diagonal band of unresolved starlight and dust, made from fractal noise."""
    return (f'<g opacity="{opacity}" transform="rotate({angle} {cx} {cy})">'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#band)"/>'
            f'<rect x="{cx - rx}" y="{cy - ry}" width="{rx * 2}" height="{ry * 2}" filter="url(#dust{seed})" mask="url(#bandmask{seed})"/>'
            f'</g>')


def defs(h, bands=()):
    d = [f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY_TOP}"/><stop offset="1" stop-color="{SKY_BOTTOM}"/></linearGradient>',
         '<filter id="soft" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2"/></filter>',
         '<filter id="halo" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="5"/></filter>',
         '<filter id="fog" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="9"/></filter>',
         '<radialGradient id="band"><stop offset="0" stop-color="#AEB4BF" stop-opacity=".20"/><stop offset=".6" stop-color="#8E949E" stop-opacity=".07"/><stop offset="1" stop-color="#8E949E" stop-opacity="0"/></radialGradient>',
         '<linearGradient id="spike" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
         f'<linearGradient id="trail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>',
         f'<clipPath id="clip"><rect width="{W}" height="{h}" rx="10"/></clipPath>']
    for seed, cx, cy, rx, ry in bands:
        d.append(f'<filter id="dust{seed}" x="0" y="0" width="100%" height="100%">'
                 f'<feTurbulence type="fractalNoise" baseFrequency=".009 .022" numOctaves="5" seed="{seed}"/>'
                 '<feColorMatrix values="0 0 0 0 .78  0 0 0 0 .80  0 0 0 0 .84  0 0 0 2.4 -1.05"/></filter>'
                 f'<radialGradient id="bandfade{seed}"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
                 f'<mask id="bandmask{seed}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#bandfade{seed})"/></mask>')
    return "".join(d)


BASE_CSS = (
    ".tw{animation:tw 4s ease-in-out infinite}"
    ".tw2{animation-duration:5.5s;animation-delay:-1.2s}.tw3{animation-duration:7s;animation-delay:-3s}"
    ".tw4{animation-duration:3.2s;animation-delay:-2s}.tw5{animation-duration:9s;animation-delay:-5s}"
    "@keyframes tw{0%,100%{opacity:1}50%{opacity:.45}}"
    "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
)


def frame(h, body, css="", bands=()):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}">
<style>{BASE_CSS}{css}</style>
<defs>{defs(h, bands)}</defs>
<g clip-path="url(#clip)">
<rect width="{W}" height="{h}" fill="url(#sky)"/>
{body}
</g>
</svg>
'''


def bright_star(x, y, size=1.0, tint="#FFFFFF", cls=""):
    """A bright star as a camera sees it: hot core, soft halo, hairline diffraction spikes."""
    L = 22 * size
    c = f' class="{cls}"' if cls else ""
    return (f'<circle cx="{x}" cy="{y}" r="{9 * size:.1f}" fill="{tint}" opacity=".30" filter="url(#halo)"/>'
            f'<g{c}><rect x="{x - L}" y="{y - .35}" width="{2 * L}" height=".7" fill="url(#spike)"/>'
            f'<rect x="{x - L}" y="{y - .35}" width="{2 * L}" height=".7" fill="url(#spike)" transform="rotate(90 {x} {y})"/></g>'
            f'<circle cx="{x}" cy="{y}" r="{3.4 * size:.1f}" fill="{tint}" opacity=".55" filter="url(#soft)"/>'
            f'<circle cx="{x}" cy="{y}" r="{1.9 * size:.1f}" fill="#fff"/>')


PING_CSS = (".ping{animation:ping 7.2s ease-out infinite;transform-box:fill-box;transform-origin:center;opacity:0}"
            "@keyframes ping{0%{transform:scale(.25);opacity:.9}30%,100%{transform:scale(1);opacity:0}}")


def target(x, y, r, delay=0.0):
    """Selection ring around a star: a hairline circle with four ticks, plus a ring that pings outward."""
    t = r * .55
    ticks = "".join(f'<line x1="{x + dx * t}" y1="{y + dy * t}" x2="{x + dx * (t + 4)}" y2="{y + dy * (t + 4)}" stroke="#fff" stroke-opacity=".55" stroke-width=".8"/>'
                    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)])
    return (f'<circle cx="{x}" cy="{y}" r="{t}" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width=".7"/>{ticks}'
            f'<circle class="ping" style="animation-delay:{delay:.1f}s" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#fff" stroke-width=".9"/>')


# ───────────────────────── 1. title sky ─────────────────────────
def sky():
    H = 400
    css = (".shoot{animation:shoot 13s ease-in infinite;opacity:0}"
           "@keyframes shoot{0%,84%{opacity:0;transform:translate(560px,30px) rotate(24deg)}"
           "85%{opacity:.9}89%{opacity:.9}91%,100%{opacity:0;transform:translate(800px,137px) rotate(24deg)}}")
    b = [milky_way(H, 450, 200, -24, 620, 150, .42, 4),
         starfield(H, 7, keep_clear=[(230, 130, 670, 215)]),
         '<g class="shoot"><rect x="-90" y="-.5" width="90" height="1" fill="url(#trail)"/></g>',
         label(450, 70, "48.8566° N   2.3522° E   Paris", 10.5, GREY, spacing=4, weight=400, upper=True),
         label(450, 196, "Yashvi Tank", 68, WHITE, weight=200, spacing=5),
         f'<line x1="410" y1="232" x2="490" y2="232" stroke="{SILVER}" stroke-opacity=".5" stroke-width=".8"/>',
         label(450, 270, "AI Software Developer", 15, SILVER, spacing=8, weight=400, upper=True),
         label(450, 320, "Building software today, charting a course into AI.", 16, GREY, weight=300),
         label(450, 366, "open to opportunities   ·   open to connect   ·   open to collaborate", 10, SILVER, spacing=3, weight=400, upper=True)]
    return frame(H, "\n".join(b), css, bands=[(4, 450, 200, 620, 150)])


# ───────────────────────── 2. constellation ─────────────────────────
# Things already built: key -> (x, y, label, note, star tint)
STARS = {
    "gdpr":   (170, 250, "gdpr-copilot", "compliance assistant", "#DDE7FF"),
    "token":  (120, 430, "token-introspect", "security CLI", "#FFFFFF"),
    "fraud":  (410, 310, "fraud-detection-api", "risk scoring", "#FFEBD6"),
    "estate": (660, 390, "real-estate-explorer", "geospatial map", "#C9D8FF"),
    "cine":   (790, 230, "cinevault", "movie discovery", "#FFD9B8"),
    "itin":   (480, 470, "itinera", "recommendations", "#FFFFFF"),
}
# What two projects have in common: (a, b, label, label dx, label dy)
LINKS = [
    ("gdpr", "token", "Python · security", 74, 14),
    ("gdpr", "fraud", "Python · data", 0, -14),
    ("fraud", "estate", "FastAPI · PostgreSQL", 28, -16),
    ("estate", "cine", "Python · SQL", 54, 0),
    ("estate", "itin", "React", 14, 22),
    ("fraud", "itin", "FastAPI", -40, 0),
]
# Where the chart is heading next. Not built yet.
FORMING = [(330, 130, "LLM applications"), (500, 104, "RAG systems"), (650, 160, "AI agents")]
FORMING_PATH = ["gdpr", 0, 1, 2]  # dotted route from a built star through the forming ones


def constellation():
    H = 570
    css = PING_CSS + ".breathe{animation:br 6s ease-in-out infinite}@keyframes br{0%,100%{opacity:.5}50%{opacity:1}}"
    b = [milky_way(H, 480, 150, 8, 520, 150, .38, 9),
         starfield(H, 21, density=.8),
         label(40, 50, "The chart", 11, SILVER, anchor="start", spacing=5, weight=400, upper=True),
         label(40, 74, "Each star is something I built. Each line is what two of them share.", 13.5, GREY, anchor="start")]

    for a, c, text, dx, dy in LINKS:
        x1, y1 = STARS[a][:2]
        x2, y2 = STARS[c][:2]
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{SILVER}" stroke-opacity=".30" stroke-width=".7"/>')
        b.append(label((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, text, 9, GREY, spacing=1.5, weight=400, upper=True))

    pts = [STARS[p][:2] if isinstance(p, str) else FORMING[p][:2] for p in FORMING_PATH]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    b.append(f'<path d="{d}" fill="none" stroke="{SILVER}" stroke-opacity=".55" stroke-width="1" stroke-dasharray="1 6" stroke-linecap="round"/>')

    for i, (x, y, text) in enumerate(FORMING):  # faint, unresolved glows: stars that have not ignited yet
        b.append(f'<g class="breathe" style="animation-delay:-{i * 2}s">'
                 f'<circle cx="{x}" cy="{y}" r="17" fill="#B4C2E8" opacity=".8" filter="url(#fog)"/>'
                 f'<circle cx="{x + 2}" cy="{y - 1}" r="5" fill="#EEF2FF" opacity=".9" filter="url(#soft)"/></g>')
        b.append(label(x, y - 26, text, 14, SILVER, italic=True))
        b.append(label(x, y + 32, "forming", 8.5, GREY, spacing=3, weight=400, upper=True))

    for i, (x, y, text, note, tint) in enumerate(STARS.values()):
        b.append(target(x, y, 26, delay=i * 1.2))
        b.append(bright_star(x, y, 1.0, tint, cls=f"tw tw{i % 5 + 1}"))
        b.append(label(x, y + 34, text, 14.5, WHITE, weight=400))
        b.append(label(x, y + 50, note, 8.5, GREY, spacing=2, weight=400, upper=True))

    b.append(f'<circle cx="46" cy="{H - 35}" r="1.8" fill="#fff"/><circle cx="46" cy="{H - 35}" r="5" fill="#fff" opacity=".4" filter="url(#soft)"/>')
    b.append(label(60, H - 31.5, "built", 9.5, GREY, anchor="start", spacing=3, weight=400, upper=True))
    b.append(f'<circle cx="132" cy="{H - 35}" r="6" fill="#AAB6D6" opacity=".6" filter="url(#soft)"/>')
    b.append(label(148, H - 31.5, "forming next", 9.5, GREY, anchor="start", spacing=3, weight=400, upper=True))
    return frame(H, "\n".join(b), css, bands=[(9, 480, 150, 520, 150)])


# ───────────────────────── 3. horizon ─────────────────────────
def horizon():
    H = 160
    ridge = "M0,128 L60,121 L120,125 L190,112 L250,119 L330,108 L400,117 L470,111 L540,120 L620,106 L700,116 L770,110 L840,120 L900,113"
    b = [starfield(H - 40, 3, density=.9, keep_clear=[(300, 30, 600, 80)]),
         f'<ellipse cx="450" cy="{H - 20}" rx="520" ry="46" fill="#8D8474" opacity=".22" filter="url(#fog)"/>',
         f'<path d="{ridge} L900,{H} L0,{H} Z" fill="#060607"/>',
         label(450, 66, "Clear skies. Say hello.", 20, WHITE, weight=200, spacing=2)]
    return frame(H, "\n".join(b))


# ───────────────────────── 4. star cards (opened from the README) ─────────────────────────
# file slug -> (name, note, tint, description lines, stack, call to action)
CARDS = {
    "gdpr-copilot": ("gdpr-copilot", "compliance assistant", "#DDE7FF",
                     ["Reads policies, code and documents, flags GDPR risk,", "and suggests a fix."],
                     ["Python", "Streamlit", "OpenAI API", "SQLite"], "open repository"),
    "fraud-detection-api": ("fraud-detection-api", "risk scoring", "#FFEBD6",
                            ["Scores transactions with a rule engine, behavioural history", "and a Random Forest model."],
                            ["FastAPI", "PostgreSQL", "scikit-learn", "Next.js"], "open repository"),
    "real-estate-explorer": ("real-estate-explorer", "geospatial map", "#C9D8FF",
                             ["An interactive map of the Val-de-Marne housing market,", "built on French open data."],
                             ["React", "FastAPI", "PostGIS"], "open repository"),
    "cinevault": ("cinevault", "movie discovery", "#FFD9B8",
                  ["A movie discovery platform with real-time search", "and filters on the TMDB API."],
                  ["Flask", "PostgreSQL", "JavaScript"], "open repository"),
    "token-introspect": ("token-introspect", "security CLI", "#FFFFFF",
                         ["Tells you who owns a GitHub or GitLab token and what it can", "reach, without ever printing it."],
                         ["Python"], "open repository"),
    "itinera": ("itinera", "recommendations", "#FFFFFF",
                ["A recommendation engine driven by user preferences."],
                ["React", "FastAPI", "Node.js", "PostgreSQL", "MongoDB", "Neo4j"], "all repositories"),
}


def cta(text):
    return label(W - 44, 50, text + "  →", 10, SILVER, anchor="end", spacing=3, weight=400, upper=True)


def chips(x, y, items):
    out = []
    for it in items:
        w = len(it) * 8.4 + 26
        out.append(f'<rect x="{x}" y="{y - 15}" width="{w:.0f}" height="23" rx="11.5" fill="#fff" fill-opacity=".05" stroke="{SILVER}" stroke-opacity=".35" stroke-width=".8"/>')
        out.append(label(x + w / 2, y, it, 9.5, SILVER, spacing=1.5, weight=400, upper=True))
        x += w + 8
    return "".join(out)


def star_card(seed, name, note, tint, desc, stack, action):
    H = 230
    b = [starfield(H, seed, density=.55, keep_clear=[(190, 30, 880, 210)]),
         f'<circle cx="112" cy="115" r="60" fill="{tint}" opacity=".10" filter="url(#fog)"/>',
         target(112, 115, 58),
         bright_star(112, 115, 1.9, tint, cls="tw"),
         label(222, 62, note, 10, GREY, anchor="start", spacing=3, weight=400, upper=True),
         label(220, 104, name, 34, WHITE, anchor="start", weight=200, spacing=1),
         cta(action)]
    for i, line in enumerate(desc):
        b.append(label(222, 136 + i * 21, line, 14.5, SILVER, anchor="start"))
    b.append(chips(222, 198, stack))
    return frame(H, "\n".join(b), PING_CSS)


def forming_card():
    H = 230
    css = ".breathe{animation:br 6s ease-in-out infinite}@keyframes br{0%,100%{opacity:.5}50%{opacity:1}}"
    b = [starfield(H, 31, density=.55),
         label(44, 50, "Forming next", 10, GREY, anchor="start", spacing=3, weight=400, upper=True),
         cta("open AI engineering lab")]
    for i, (x, text) in enumerate([(190, "LLM applications"), (450, "RAG systems"), (710, "AI agents")]):
        b.append(f'<g class="breathe" style="animation-delay:-{i * 2}s">'
                 f'<circle cx="{x}" cy="104" r="22" fill="#B4C2E8" opacity=".8" filter="url(#fog)"/>'
                 f'<circle cx="{x + 2}" cy="103" r="6" fill="#EEF2FF" opacity=".9" filter="url(#soft)"/></g>')
        b.append(label(x, 152, text, 17, WHITE, weight=300, italic=True))
    b.append(label(450, 196, "Not built yet. I am learning in the open, and the chart gains a star each time one ships.", 13.5, GREY))
    return frame(H, "\n".join(b), css)


def coordinates_card():
    H = 230
    rows = [("Based in", "Paris, France"),
            ("Studied", "B.Sc. Computer Science, EPITA Paris"),
            ("Day to day", "Full-stack work at Askeal: React, Node.js, TypeScript, auth flows, databases"),
            ("Open to", "Opportunities, new connections and collaborations")]
    b = [starfield(H, 44, density=.55, keep_clear=[(30, 70, 880, 215)]),
         label(44, 50, "Coordinates", 10, GREY, anchor="start", spacing=3, weight=400, upper=True),
         cta("connect on LinkedIn")]
    for i, (k, v) in enumerate(rows):
        y = 96 + i * 34
        b.append(f'<circle cx="48" cy="{y - 4.5}" r="1.6" fill="#fff"/><circle cx="48" cy="{y - 4.5}" r="4.5" fill="#fff" opacity=".35" filter="url(#soft)"/>')
        b.append(label(66, y, k, 9.5, GREY, anchor="start", spacing=3, weight=400, upper=True))
        b.append(label(200, y, v, 14.5, WHITE, anchor="start"))
    return frame(H, "\n".join(b))


# ───────────────────────── 5. live star map (GitHub Pages: docs/index.html) ─────────────────────────
REPO = "https://github.com/Yashvi-tank/"
# star key -> (card slug, link, link label)
LIVE = {
    "gdpr": ("gdpr-copilot", REPO + "gdpr-copilot", "Open repository"),
    "token": ("token-introspect", REPO + "token-introspect", "Open repository"),
    "fraud": ("fraud-detection-api", REPO + "Fraud-detection-API", "Open repository"),
    "estate": ("real-estate-explorer", REPO + "real-estate-explorer", "Open repository"),
    "cine": ("cinevault", REPO + "CineVault", "Open repository"),
    "itin": ("itinera", "https://github.com/Yashvi-tank?tab=repositories", "All repositories"),
}
FORMING_TEXT = {
    "LLM applications": "Software with a language model at its core. Not built yet: this is the first thing I am heading towards.",
    "RAG systems": "Giving a model the right documents at the right moment. Not built yet, and next on my list to learn properly.",
    "AI agents": "Models that plan, call tools and finish a task. Not built yet. The furthest star on this chart, for now.",
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yashvi Tank · star chart</title>
<meta name="description" content="Yashvi Tank, AI Software Developer. An interactive star chart of projects.">
<style>
*{box-sizing:border-box}
html,body{margin:0;background:#0B0C0E;color:#F2F3F5;font-family:'Helvetica Neue','Segoe UI',Helvetica,Arial,sans-serif;font-weight:300}
a{color:inherit}
header{text-align:center;padding:56px 20px 26px}
.coords,.role,.hint,.open,.note,.chip,.kicker,footer a{text-transform:uppercase;letter-spacing:.3em;font-weight:400}
.coords{font-size:10.5px;color:#8A8F97}
h1{font-weight:200;font-size:clamp(38px,7vw,68px);letter-spacing:.07em;margin:22px 0 14px}
.role{font-size:clamp(11px,1.6vw,15px);letter-spacing:.5em;color:#C4C8CE}
.open{font-size:10px;color:#C4C8CE;margin-top:22px}
.hint{font-size:10px;color:#8A8F97;text-align:center;margin:0 0 14px}
main{max-width:1180px;margin:0 auto;padding:0 14px}
.chart{position:relative}
.chart svg{display:block;width:100%;height:auto;border-radius:12px}
.tw{animation:tw 4s ease-in-out infinite}
.tw2{animation-duration:5.5s;animation-delay:-1.2s}.tw3{animation-duration:7s;animation-delay:-3s}
.tw4{animation-duration:3.2s;animation-delay:-2s}.tw5{animation-duration:9s;animation-delay:-5s}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.45}}
.ping{animation:ping 7.2s ease-out infinite;transform-box:fill-box;transform-origin:center;opacity:0}
@keyframes ping{0%{transform:scale(.25);opacity:.9}30%,100%{transform:scale(1);opacity:0}}
.breathe{animation:br 6s ease-in-out infinite}@keyframes br{0%,100%{opacity:.5}50%{opacity:1}}
.hot{cursor:pointer;outline:none}
.hot .core{transition:transform .35s cubic-bezier(.2,.8,.2,1);transform-box:fill-box;transform-origin:center}
.hot:hover .core,.hot:focus-visible .core,.hot.sel .core{transform:scale(1.35)}
.hot .name{transition:fill .25s}
.hot .sel-ring{opacity:0;transition:opacity .3s;transform-box:fill-box;transform-origin:center;animation:spin 14s linear infinite}
.hot:hover .sel-ring,.hot:focus-visible .sel-ring{opacity:.55}
.hot.sel .sel-ring{opacity:1}
@keyframes spin{to{transform:rotate(360deg)}}
.link{transition:stroke-opacity .3s,stroke-width .3s}
.link.on{stroke-opacity:.95;stroke-width:1.2}
.chart.dim .hot:not(.sel):not(:hover){opacity:.45;transition:opacity .3s}
.pop{position:absolute;z-index:5;width:340px;max-width:calc(100vw - 28px);padding:22px 22px 20px;border-radius:16px;
 background:rgba(22,23,27,.78);backdrop-filter:blur(18px) saturate(1.2);-webkit-backdrop-filter:blur(18px) saturate(1.2);
 border:1px solid rgba(196,200,206,.22);box-shadow:0 24px 70px rgba(0,0,0,.6),0 0 0 1px rgba(255,255,255,.03) inset;
 opacity:0;transform:translateY(8px) scale(.97);pointer-events:none;transition:opacity .22s,transform .28s cubic-bezier(.2,.8,.2,1)}
.pop.show{opacity:1;transform:none;pointer-events:auto}
.pop .note{font-size:9.5px;color:#8A8F97}
.pop h2{font-weight:200;font-size:28px;letter-spacing:.02em;margin:8px 0 10px}
.pop p{font-size:14.5px;line-height:1.55;color:#C4C8CE;margin:0 0 16px}
.chips{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:18px}
.chip{font-size:9px;letter-spacing:.16em;color:#C4C8CE;padding:6px 11px;border-radius:99px;border:1px solid rgba(196,200,206,.32);background:rgba(255,255,255,.04)}
.go{display:inline-flex;align-items:center;gap:10px;font-size:10px;text-transform:uppercase;letter-spacing:.3em;font-weight:400;text-decoration:none;
 color:#0B0C0E;background:#F2F3F5;padding:11px 16px;border-radius:99px;transition:background .2s,transform .2s}
.go:hover{background:#fff;transform:translateX(2px)}
.x{position:absolute;top:12px;right:12px;width:30px;height:30px;border-radius:50%;border:1px solid rgba(196,200,206,.25);background:none;color:#C4C8CE;font-size:15px;line-height:1;cursor:pointer}
.x:hover{background:rgba(255,255,255,.08);color:#fff}
.about{max-width:760px;margin:44px auto 0;padding:0 20px;display:grid;grid-template-columns:130px 1fr;gap:14px 18px;font-size:15px}
.kicker{font-size:9.5px;color:#8A8F97;padding-top:5px}
footer{text-align:center;padding:54px 20px 70px}
footer p{font-weight:200;font-size:22px;letter-spacing:.08em;margin:0 0 22px}
footer a{font-size:10px;color:#C4C8CE;text-decoration:none;margin:0 14px;border-bottom:1px solid rgba(196,200,206,.35);padding-bottom:4px}
footer a:hover{color:#fff;border-color:#fff}
@media (max-width:640px){
 .pop{position:fixed;left:14px!important;right:14px;top:auto!important;bottom:14px;width:auto}
 .about{grid-template-columns:1fr;gap:4px 0}.about .kicker{margin-top:12px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<header>
  <div class="coords">48.8566° N &nbsp; 2.3522° E &nbsp; Paris</div>
  <h1>Yashvi Tank</h1>
  <div class="role">AI Software Developer</div>
  <div class="open">open to opportunities &nbsp;·&nbsp; open to connect &nbsp;·&nbsp; open to collaborate</div>
</header>
<main>
  <p class="hint">Select a star</p>
  <div class="chart" id="chart">
    __SVG__
    <div class="pop" id="pop" role="dialog" aria-live="polite">
      <button class="x" id="close" aria-label="Close">×</button>
      <div class="note" id="p-note"></div>
      <h2 id="p-name"></h2>
      <p id="p-desc"></p>
      <div class="chips" id="p-chips"></div>
      <a class="go" id="p-go" target="_blank" rel="noopener"><span id="p-label"></span> <span>→</span></a>
    </div>
  </div>
</main>
<section class="about">
  <div class="kicker">Based in</div><div>Paris, France</div>
  <div class="kicker">Studied</div><div>B.Sc. Computer Science, EPITA Paris</div>
  <div class="kicker">Day to day</div><div>Full-stack work at Askeal: React, Node.js, TypeScript, auth flows, databases</div>
  <div class="kicker">Open to</div><div>Opportunities, new connections and collaborations</div>
</section>
<footer>
  <p>Clear skies. Say hello.</p>
  <a href="https://www.linkedin.com/in/yashvi-tank-247b2230/">LinkedIn</a>
  <a href="https://github.com/Yashvi-tank">GitHub</a>
</footer>
<script>
const DATA = __DATA__;
const chart = document.getElementById('chart'), pop = document.getElementById('pop');
const $ = id => document.getElementById(id);
let current = null;
function place(el){
  const c = chart.getBoundingClientRect(), r = el.querySelector('.hit').getBoundingClientRect();
  const cx = r.left + r.width/2 - c.left, cy = r.top + r.height/2 - c.top;
  const w = pop.offsetWidth, h = pop.offsetHeight, gap = r.width/2 + 14;
  let x = cx + gap; if (x + w > c.width - 8) x = cx - gap - w; if (x < 8) x = Math.max(8, (c.width - w)/2);
  let y = cy - h/2; y = Math.max(8, Math.min(y, c.height - h - 8));
  pop.style.left = x + 'px'; pop.style.top = y + 'px';
}
function open(el){
  const d = DATA[el.dataset.id]; if (!d) return;
  if (current) current.classList.remove('sel');
  current = el; el.classList.add('sel'); chart.classList.add('dim');
  $('p-note').textContent = d.note; $('p-name').textContent = d.name; $('p-desc').textContent = d.desc;
  $('p-chips').innerHTML = ''; d.stack.forEach(t => { const s = document.createElement('span'); s.className = 'chip'; s.textContent = t; $('p-chips').appendChild(s); });
  $('p-go').href = d.href; $('p-label').textContent = d.label;
  document.querySelectorAll('.link').forEach(l => l.classList.toggle('on', l.dataset.a === el.dataset.id || l.dataset.b === el.dataset.id));
  place(el); pop.classList.add('show');
  history.replaceState(null, '', '#' + el.dataset.id);
}
function close(){
  pop.classList.remove('show'); chart.classList.remove('dim');
  if (current) current.classList.remove('sel'); current = null;
  document.querySelectorAll('.link.on').forEach(l => l.classList.remove('on'));
  history.replaceState(null, '', location.pathname);
}
document.querySelectorAll('.hot').forEach(el => {
  el.addEventListener('click', e => { e.stopPropagation(); current === el ? close() : open(el); });
  el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(el); } });
  el.addEventListener('mouseenter', () => { if (!current) document.querySelectorAll('.link').forEach(l => l.classList.toggle('on', l.dataset.a === el.dataset.id || l.dataset.b === el.dataset.id)); });
  el.addEventListener('mouseleave', () => { if (!current) document.querySelectorAll('.link.on').forEach(l => l.classList.remove('on')); });
});
$('close').addEventListener('click', close);
pop.addEventListener('click', e => e.stopPropagation());
document.addEventListener('click', close);
document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
addEventListener('resize', () => { if (current) place(current); });
const first = document.querySelector('.hot[data-id="' + location.hash.slice(1) + '"]'); if (first) open(first);
</script>
</body>
</html>
"""


def live_page():
    import json
    H = 570
    b = [milky_way(H, 480, 150, 8, 520, 150, .38, 9), starfield(H, 21, density=.8),
         label(40, 50, "The chart", 11, SILVER, anchor="start", spacing=5, weight=400, upper=True),
         label(40, 74, "Each star is something I built. Each line is what two of them share.", 13.5, GREY, anchor="start")]
    for a, c, text, dx, dy in LINKS:
        x1, y1 = STARS[a][:2]
        x2, y2 = STARS[c][:2]
        b.append(f'<line class="link" data-a="{a}" data-b="{c}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{SILVER}" stroke-opacity=".30" stroke-width=".7"/>')
        b.append(label((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, text, 9, GREY, spacing=1.5, weight=400, upper=True))
    pts = [STARS[p][:2] if isinstance(p, str) else FORMING[p][:2] for p in FORMING_PATH]
    b.append(f'<path d="M{" L".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{SILVER}" stroke-opacity=".55" stroke-dasharray="1 6" stroke-linecap="round"/>')

    data = {}

    def hot(key, x, y, r, inner, name):
        ring = (f'<circle class="sel-ring" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#fff" stroke-width="1" stroke-dasharray="3 6"/>')
        return (f'<g class="hot" data-id="{key}" tabindex="0" role="button" aria-label="{esc(name)}">'
                f'{ring}<g class="core">{inner}</g><circle class="hit" cx="{x}" cy="{y}" r="{r + 6}" fill="#000" fill-opacity="0"/></g>')

    for i, (x, y, text) in enumerate(FORMING):
        key = "forming-" + text.split()[0].lower()
        inner = (f'<g class="breathe" style="animation-delay:-{i * 2}s">'
                 f'<circle cx="{x}" cy="{y}" r="17" fill="#B4C2E8" opacity=".8" filter="url(#fog)"/>'
                 f'<circle cx="{x + 2}" cy="{y - 1}" r="5" fill="#EEF2FF" opacity=".9" filter="url(#soft)"/></g>')
        b.append(hot(key, x, y, 24, inner, text))
        b.append(label(x, y - 28, text, 14, SILVER, italic=True))
        b.append(label(x, y + 38, "forming", 8.5, GREY, spacing=3, weight=400, upper=True))
        data[key] = dict(name=text, note="forming next", desc=FORMING_TEXT[text], stack=[],
                         href=REPO + "Ai-Engineering-Lab", label="Open AI Engineering Lab")

    for i, (key, (x, y, text, note, tint)) in enumerate(STARS.items()):
        slug, href, lab = LIVE[key]
        c = CARDS[slug]
        inner = target(x, y, 26, delay=i * 1.2) + bright_star(x, y, 1.0, tint, cls=f"tw tw{i % 5 + 1}")
        b.append(hot(key, x, y, 24, inner, text))
        b.append(label(x, y + 40, text, 14.5, WHITE, weight=400))
        b.append(label(x, y + 56, note, 8.5, GREY, spacing=2, weight=400, upper=True))
        data[key] = dict(name=c[0], note=c[1], desc=" ".join(c[3]), stack=c[4], href=href, label=lab)

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Star chart of projects">'
           f'<defs>{defs(H, [(9, 480, 150, 520, 150)])}</defs><rect width="{W}" height="{H}" fill="url(#sky)"/>' + "\n".join(b) + '</svg>')
    return PAGE.replace("__SVG__", svg).replace("__DATA__", json.dumps(data))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in [("sky", sky), ("constellation", constellation), ("horizon", horizon)]:
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name, (OUT / f"{name}.svg").stat().st_size, "bytes")
    for i, (slug, c) in enumerate(CARDS.items()):
        (OUT / f"star-{slug}.svg").write_text(star_card(50 + i, *c), encoding="utf-8")
    (OUT / "star-forming.svg").write_text(forming_card(), encoding="utf-8")
    (OUT / "star-coordinates.svg").write_text(coordinates_card(), encoding="utf-8")
    print("wrote", len(CARDS) + 2, "cards")
    docs = OUT.parent / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "index.html").write_text(live_page(), encoding="utf-8")
    print("wrote docs/index.html")
