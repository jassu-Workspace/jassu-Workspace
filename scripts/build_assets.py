#!/usr/bin/env python3
"""Build the hero and section-label SVGs. Run locally when copy changes.

Needs fontTools (to measure text so the name block is set flush to both margins).
The daily CI job does not run this file.
"""
import html

from fontTools.ttLib import TTFont

from brand import ASSETS, FONT_DIR, REDUCED_MOTION, THEMES, font_css

W, M = 1200, 56
INNER = W - 2 * M

_display = TTFont(FONT_DIR / "inter-900.woff2")
_UPM = _display["head"].unitsPerEm
_CAP = _display["OS/2"].sCapHeight / _UPM
_CMAP, _HMTX = _display.getBestCmap(), _display["hmtx"]


def em_width(text):
    """Advance width of text in em for the display face (kerning ignored, textLength corrects it)."""
    return sum(_HMTX[_CMAP[ord(ch)]][0] for ch in text) / _UPM


_text = TTFont(FONT_DIR / "inter-400.woff2")
_T_UPM, _T_CMAP, _T_HMTX = _text["head"].unitsPerEm, _text.getBestCmap(), _text["hmtx"]


def wrap(text, size, max_width, display=False):
    """Greedy word wrap using real glyph advances (display = Inter Black, else Inter Regular)."""
    def width(s):
        if display:
            return em_width(s) * size
        return sum(_T_HMTX[_T_CMAP[ord(ch)]][0] for ch in s) / _T_UPM * size

    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and width(trial) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


SECTIONS = [("01", "About"), ("02", "Selected work"), ("03", "Stack"), ("04", "Numbers"), ("05", "Contact")]


def hero(theme):
    t = THEMES[theme]
    first, second = "JASWANTH", "SRI SAI VENKAT DANGETI"
    # Line 1 = name + accent square, set to the full measure.
    s1 = INNER / (em_width(first) + 0.06 + 0.17)
    w1 = em_width(first) * s1
    sq = 0.17 * s1
    y_rule1 = 100
    y1 = y_rule1 + 40 + _CAP * s1
    s2 = INNER / em_width(second)
    y2 = y1 + 30 + _CAP * s2
    y_rule2 = y2 + 40
    y_b = y_rule2 + 44
    h = round(y_b + 44)
    ox, oy = W - M - 12, y_b - 5

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Jaswanth Sri Sai Venkat Dangeti. AI Full-Stack Engineer at Indus Network LLC.">
<defs>
<clipPath id="c1"><rect x="0" y="{y1 - _CAP * s1 - 8:.1f}" width="{W}" height="{_CAP * s1 + 16:.1f}"/></clipPath>
<clipPath id="c2"><rect x="0" y="{y2 - _CAP * s2 - 6:.1f}" width="{W}" height="{_CAP * s2 + 12:.1f}"/></clipPath>
<style>
{font_css("D", "M", "MB")}
.d{{font-family:'D';font-weight:900;fill:{t["fg"]}}}
.m{{font-family:'M';font-size:15px;letter-spacing:2px;fill:{t["fg"]}}}
.mu{{fill:{t["muted"]}}}
.rule{{stroke:{t["line"]};stroke-width:1.5;stroke-dasharray:{INNER};animation:draw 1.1s cubic-bezier(.7,0,.2,1) backwards}}
.r2{{animation-delay:.55s}}
.up{{animation:up .95s cubic-bezier(.2,.8,.2,1) backwards}}
.u2{{animation-delay:.14s}}
.fade{{animation:fade .8s ease-out backwards}}
.f1{{animation-delay:.2s}}.f2{{animation-delay:.85s}}.f3{{animation-delay:1s}}
.blink{{animation:blink 1.1s steps(1) 1.6s infinite}}
@keyframes draw{{from{{stroke-dashoffset:{INNER}}}}}
@keyframes up{{from{{transform:translateY({_CAP * s1 + 20:.0f}px)}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(6px)}}}}
@keyframes blink{{50%{{opacity:0}}}}
{REDUCED_MOTION}
</style>
</defs>


<g class="fade f1">
  <rect x="{M}" y="60" width="9" height="9" fill="{t["accent"]}"/>
  <text x="{M + 22}" y="69" class="m">AI FULL-STACK ENGINEER</text>
  <text x="{W - M}" y="69" text-anchor="end" class="m mu">INDUS NETWORK LLC</text>
</g>
<line class="rule" x1="{M}" y1="{y_rule1}" x2="{W - M}" y2="{y_rule1}"/>

<g clip-path="url(#c1)">
  <g class="up">
    <text x="{M}" y="{y1:.1f}" class="d" font-size="{s1:.1f}" textLength="{w1:.1f}" lengthAdjust="spacing">{first}</text>
    <rect class="blink" x="{M + INNER - sq:.1f}" y="{y1 - sq:.1f}" width="{sq:.1f}" height="{sq:.1f}" fill="{t["accent"]}"/>
  </g>
</g>
<g clip-path="url(#c2)">
  <text class="d up u2" x="{M}" y="{y2:.1f}" font-size="{s2:.1f}" textLength="{INNER}" lengthAdjust="spacing">{second}</text>
</g>

<line class="rule r2" x1="{M}" y1="{y_rule2:.1f}" x2="{W - M}" y2="{y_rule2:.1f}"/>
<g class="fade f2">
  <text x="{M}" y="{y_b:.1f}" class="m">LOCAL-FIRST AI · PRIVACY BY DESIGN</text>
</g>
<g class="fade f3">
  <text x="{ox - 26}" y="{y_b:.1f}" text-anchor="end" class="m mu">SIH 2026 — ISRO PS 26171</text>
  <circle cx="{ox}" cy="{oy:.1f}" r="12" fill="none" stroke="{t["muted"]}" stroke-width="1"/>
  <circle cx="{ox}" cy="{oy:.1f}" r="2.5" fill="{t["fg"]}"/>
  <circle r="3.5" fill="{t["accent"]}">
    <animateMotion dur="4s" repeatCount="indefinite" path="M{ox + 12},{oy:.1f} a12,12 0 1,1 -24,0 a12,12 0 1,1 24,0"/>
  </circle>
</g>
</svg>
"""


def label(theme, num, title):
    t = THEMES[theme]
    h = 112
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{num} {title}">
<style>
{font_css("D", "MB")}
.n{{font-family:'MB';font-weight:700;font-size:16px;letter-spacing:2px;fill:{t["accent"]}}}
.d{{font-family:'D';font-weight:900;font-size:54px;letter-spacing:-1.5px;fill:{t["fg"]}}}
.s{{font-family:'MB';font-weight:700;font-size:14px;letter-spacing:2px;fill:{t["muted"]}}}
.rule{{stroke:{t["fg"]};stroke-width:2;stroke-dasharray:{INNER};animation:draw 1s cubic-bezier(.7,0,.2,1) backwards}}
.in{{animation:in .8s cubic-bezier(.2,.8,.2,1) .15s backwards}}
@keyframes draw{{from{{stroke-dashoffset:{INNER}}}}}
@keyframes in{{from{{opacity:0;transform:translateX(-14px)}}}}
{REDUCED_MOTION}
</style>

<g class="in">
  <text x="{M}" y="74" class="n">{num}</text>
  <text x="{M + 52}" y="80" class="d">{title.upper()}</text>
</g>
<text x="{W - M}" y="74" text-anchor="end" class="s">{num} / {SECTIONS[-1][0]}</text>
<line class="rule" x1="{M}" y1="{h - 4}" x2="{W - M}" y2="{h - 4}"/>
</svg>
"""


CONTACTS = [  # slug, index, title, value shown (links live in the README)
    ("portfolio", "01", "PORTFOLIO", "JASWANTH.DPDNS.ORG"),
    ("linkedin", "02", "LINKEDIN", "IN/JASWANTH-SRI-SAI-VENKAT-DANGETI"),
    ("email", "03", "EMAIL", "JASWANTHSRISAI096@GMAIL.COM"),
]

STACK = ["PYTHON", "FASTAPI", "CELERY", "REDIS", "PGVECTOR", "PYTORCH", "ONNX RUNTIME", "WEBGPU",
         "NEXT.JS", "REACT", "TYPESCRIPT", "TAILWIND", "SUPABASE", "DOCKER", "RUST", "JAVA"]


def tile(theme, index, title, value, delay):
    """Contact tile: border draws on load, arrow keeps nudging toward the link."""
    t = THEMES[theme]
    w, h, p = 400, 170, 28
    perim = 2 * (w - 3) + 2 * (h - 3)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}: {value}">
<style>
{font_css("D", "M", "MB")}
.d{{font-family:'D';font-weight:900;font-size:46px;letter-spacing:-1px;fill:{t["fg"]}}}
.n{{font-family:'MB';font-weight:700;font-size:14px;letter-spacing:2px;fill:{t["accent"]}}}
.v{{font-family:'M';font-size:13.5px;letter-spacing:.5px;fill:{t["muted"]}}}
.box{{fill:none;stroke:{t["line"]};stroke-width:1.5;stroke-dasharray:{perim};animation:draw 1.2s cubic-bezier(.7,0,.2,1) {delay}s backwards}}
.in{{animation:in .8s cubic-bezier(.2,.8,.2,1) {delay + .35:.2f}s backwards}}
.arrow{{animation:nudge 1.6s ease-in-out {delay + 1:.2f}s infinite alternate}}
@keyframes draw{{from{{stroke-dashoffset:{perim}}}}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}}}
@keyframes nudge{{to{{transform:translate(4px,-4px)}}}}
{REDUCED_MOTION}
</style>
<rect class="box" x="1.5" y="1.5" width="{w - 3}" height="{h - 3}"/>
<g class="in">
  <text x="{p}" y="44" class="n">{index}</text>
  <text x="{p}" y="104" class="d">{title}</text>
  <text x="{p}" y="140" class="v">{value}</text>
</g>
<g class="arrow"><path d="M{w - p - 18},48 L{w - p},30 M{w - p - 13},30 L{w - p},30 L{w - p},43" fill="none" stroke="{t["accent"]}" stroke-width="2.5" stroke-linecap="square"/></g>
</svg>
"""


def marquee(theme):
    """Endless stack ticker: alternating solid and outlined words, orange squares between."""
    t = THEMES[theme]
    h, size, gap = 96, 44, 30
    sq = 10
    parts, x = [], 0.0
    for i, word in enumerate(STACK):
        cls = "d" if i % 2 == 0 else "d o"
        parts.append(f'<text x="{x:.1f}" y="64" class="{cls}">{word}</text>')
        x += em_width(word) * size + gap
        parts.append(f'<rect x="{x:.1f}" y="{50 - sq / 2:.1f}" width="{sq}" height="{sq}" fill="{t["accent"]}"/>')
        x += sq + gap
    run = x
    words = "\n".join(parts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Stack: {", ".join(STACK).title()}">
<defs>
<linearGradient id="fade" x1="0" x2="1">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/>
  <stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<mask id="edges"><rect width="{W}" height="{h}" fill="url(#fade)"/></mask>
<style>
{font_css("D")}
.d{{font-family:'D';font-weight:900;font-size:{size}px;fill:{t["fg"]}}}
.o{{fill:none;stroke:{t["fg"]};stroke-width:1.2}}
.run{{animation:run {run / 70:.1f}s linear infinite}}
@keyframes run{{to{{transform:translateX(-{run:.1f}px)}}}}
{REDUCED_MOTION}
</style>
</defs>
<g mask="url(#edges)"><g class="run">
<g>{words}</g>
<g transform="translate({run:.1f},0)">{words}</g>
</g></g>
</svg>
"""


ABOUT_HEADLINE = "I write production software for AI products, from the React screens to the models behind them."
ABOUT_COLUMNS = [
    ("01  INDUS NETWORK", "Full Stack Engineer on four projects: Komute, PawStay, Indus Defender and HomeCrew. I contribute to live driver verification."),
    ("02  FULL-STACK", "React and Next.js screens, FastAPI services, and tests before release."),
    ("03  APPLIED AI", "Retrieval, OCR, and models that run in the browser or on a CPU."),
]
ABOUT_ROLES = "AI FULL-STACK ENGINEER  ·  AI ENGINEER  ·  FORWARD DEPLOYED ENGINEER"

# slug, title, status, one-line pitch, role tags, stack
PROJECTS = [
    ("komute-local", "Komute Local", "PROTOTYPE",
     "Offline driver verification. Median check: 1.43 s on a CPU.",
     "EDGE VISION · OFFLINE · CPU INFERENCE", "PYTHON"),
    ("vaani-tutor", "Vaani Tutor", "LIVE",
     "Voice physics tutor in Telugu and English, with 313 passing tests.",
     "VOICE AI · INDIC LANGUAGES", "REACT · FASTAPI · DOCKER"),
    ("171-code", "Project 171", "IN PROGRESS",
     "Masks personal data before a cloud model sees it. Found 247 of 250 items on synthetic pages.",
     "BROWSER AGENT · PII REDACTION · SIH 2026", "TYPESCRIPT · ONNX RUNTIME WEB"),
    ("lightning-ocr", "Lightning OCR", "RESEARCH",
     "53% smaller OCR model. Matched all 24 synthetic test slips.",
     "QUANTIZATION · CPU INFERENCE", "PYTHON · LLAMA.CPP"),
    ("authentitrace-vision", "AuthentiTrace Vision", "EXPERIMENTAL",
     "Image forensics. ROC-AUC: 0.995 on familiar sources, 0.556 on unseen ones.",
     "VISION TRANSFORMER · FINE-TUNING", "PYTORCH · ONNX"),
    ("rag-qb-answerer", "Question Bank", "PROTOTYPE",
     "Answers exam papers from your notes. Java 21, 68 passing tests.",
     "RETRIEVAL · RAG · ZERO DEPENDENCIES", "JAVA 21"),
]


def about(theme):
    t = THEMES[theme]
    hl_size, hl_lead = 56, 64
    head = wrap(ABOUT_HEADLINE, hl_size, INNER, display=True)
    y = 40 + hl_size * _CAP
    out = []
    for i, line in enumerate(head):
        ly = y + i * hl_lead
        out.append(f'<g clip-path="url(#l{i})"><text class="h up" style="animation-delay:{i * .12:.2f}s" '
                   f'x="{M}" y="{ly:.1f}">{html.escape(line)}</text></g>')
    clips = "".join(f'<clipPath id="l{i}"><rect x="0" y="{y + i * hl_lead - hl_size:.1f}" width="{W}" '
                    f'height="{hl_lead + 4}"/></clipPath>' for i in range(len(head)))
    y_cols = y + (len(head) - 1) * hl_lead + 70
    gap = 40
    cw = (INNER - 2 * gap) / 3
    max_lines = 0
    for i, (label_, body) in enumerate(ABOUT_COLUMNS):
        x = M + i * (cw + gap)
        lines = wrap(body, 24, cw)
        max_lines = max(max_lines, len(lines))
        body_svg = "".join(f'<text x="{x:.1f}" y="{y_cols + 44 + j * 35:.1f}" class="b">{html.escape(s)}</text>'
                           for j, s in enumerate(lines))
        out.append(f'<g class="fade" style="animation-delay:{.45 + i * .12:.2f}s">'
                   f'<rect x="{x:.1f}" y="{y_cols - 26:.1f}" width="28" height="3" fill="{t["accent"]}"/>'
                   f'<text x="{x:.1f}" y="{y_cols:.1f}" class="n">{label_}</text>{body_svg}</g>')
    y_rule = y_cols + 44 + (max_lines - 1) * 35 + 46
    y_roles = y_rule + 42
    h = round(y_roles + 30)
    out.append(f'<line class="rule" x1="{M}" y1="{y_rule:.1f}" x2="{W - M}" y2="{y_rule:.1f}"/>')
    out.append(f'<g class="fade" style="animation-delay:.9s"><text x="{M}" y="{y_roles:.1f}" class="n mu">OPEN TO</text>'
               f'<text x="{M + 110}" y="{y_roles:.1f}" class="n fg">{ABOUT_ROLES}</text></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(ABOUT_HEADLINE)}">
<defs>{clips}
<style>
{font_css("D", "T", "MB")}
.h{{font-family:'D';font-weight:900;font-size:{hl_size}px;letter-spacing:-1.5px;fill:{t["fg"]}}}
.b{{font-family:'T';font-size:24px;fill:{t["fg"]};fill-opacity:.82}}
.n{{font-family:'MB';font-weight:700;font-size:15px;letter-spacing:2px;fill:{t["accent"]}}}
.mu{{fill:{t["muted"]}}}.fg{{fill:{t["fg"]}}}
.rule{{stroke:{t["line"]};stroke-width:1.5;stroke-dasharray:{INNER};animation:draw 1.1s cubic-bezier(.7,0,.2,1) .7s backwards}}
.up{{animation:up .9s cubic-bezier(.2,.8,.2,1) backwards}}
.fade{{animation:fade .8s cubic-bezier(.2,.8,.2,1) backwards}}
@keyframes up{{from{{transform:translateY({hl_lead}px)}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(12px)}}}}
@keyframes draw{{from{{stroke-dashoffset:{INNER}}}}}
{REDUCED_MOTION}
</style></defs>
{"".join(out)}
</svg>
"""


def card(theme, index, title, status, pitch, tags, stack):
    """Project card: border draws in, content rises, a live dot pulses."""
    t = THEMES[theme]
    w, h, p = 600, 350, 36
    perim = 2 * (w - 3) + 2 * (h - 3)
    delay = (index - 1) % 2 * .15 + (index - 1) // 2 * .1
    lines = wrap(pitch, 25, w - 2 * p)
    assert len(lines) <= 3, f"{title}: pitch does not fit the card"
    pitch_svg = "".join(f'<text x="{p}" y="{154 + j * 35}" class="b">{html.escape(s)}</text>' for j, s in enumerate(lines))
    status_w = len(status) * (15 * 0.6 + 1.5)
    dot_x = w - p - status_w - 14
    live = status == "LIVE"
    dot_fill = t["accent"] if live else t["muted"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}: {html.escape(pitch)}">
<style>
{font_css("D", "T", "MB")}
.d{{font-family:'D';font-weight:900;font-size:44px;letter-spacing:-1.2px;fill:{t["fg"]}}}
.b{{font-family:'T';font-size:25px;fill:{t["fg"]};fill-opacity:.85}}
.n{{font-family:'MB';font-weight:700;font-size:15px;letter-spacing:1.2px;fill:{t["accent"]}}}
.mu{{fill:{t["muted"]}}}.fg{{fill:{t["fg"]}}}
.box{{fill:none;stroke:{t["line"]};stroke-width:1.5;stroke-dasharray:{perim};animation:draw 1.2s cubic-bezier(.7,0,.2,1) {delay:.2f}s backwards}}
.in{{animation:in .8s cubic-bezier(.2,.8,.2,1) {delay + .3:.2f}s backwards}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 1.8s ease-out {delay + 1:.2f}s infinite}}
.arrow{{animation:nudge 1.6s ease-in-out {delay + 1.2:.2f}s infinite alternate}}
@keyframes draw{{from{{stroke-dashoffset:{perim}}}}}
@keyframes in{{from{{opacity:0;transform:translateY(12px)}}}}
@keyframes pulse{{from{{transform:scale(1);opacity:.7}}to{{transform:scale(3);opacity:0}}}}
@keyframes nudge{{to{{transform:translate(4px,-4px)}}}}
{REDUCED_MOTION}
</style>
<rect class="box" x="1.5" y="1.5" width="{w - 3}" height="{h - 3}"/>
<g class="in">
  <text x="{p}" y="52" class="n">{index:02d}</text>
  {f'<circle class="pulse" cx="{dot_x:.1f}" cy="47.5" r="4" fill="{dot_fill}"/>' if live else ''}
  <circle cx="{dot_x:.1f}" cy="47.5" r="4" fill="{dot_fill}"/>
  <text x="{w - p}" y="52" text-anchor="end" class="n {'fg' if live else 'mu'}">{status}</text>
  <text x="{p}" y="108" class="d">{html.escape(title)}</text>
  {pitch_svg}
  <text x="{p}" y="{h - 78}" class="n">{tags}</text>
  <line x1="{p}" y1="{h - 58}" x2="{w - p}" y2="{h - 58}" stroke="{t["line"]}" stroke-width="1.5"/>
  <text x="{p}" y="{h - 26}" class="n mu">{stack}</text>
  <text x="{w - p - 30}" y="{h - 26}" text-anchor="end" class="n fg">VIEW CODE</text>
</g>
<g class="arrow"><path d="M{w - p - 16},{h - 26} L{w - p},{h - 42} M{w - p - 11},{h - 42} L{w - p},{h - 42} L{w - p},{h - 31}" fill="none" stroke="{t["accent"]}" stroke-width="2.5" stroke-linecap="square"/></g>
</svg>
"""


STACK_GROUPS = [
    ("01  AI AND ML", ["PyTorch", "RAG pipelines", "Embeddings, pgvector", "ONNX Runtime Web", "WebGPU and WASM", "Quantized models", "Gemini, Groq APIs"]),
    ("02  BACKEND AND DATA", ["Python 3.12", "FastAPI", "Celery, Redis", "PostgreSQL", "Supabase", "Java 21"]),
    ("03  FRONTEND", ["TypeScript", "React 19", "Next.js 16", "Tailwind CSS 4"]),
    ("04  SYSTEMS AND TOOLS", ["Docker", "Rust", "Git, GitHub Actions", "Vercel"]),
]


def stack_panel(theme):
    """Four grouped columns; items appear one after another."""
    t = THEMES[theme]
    gap = 32
    cw = (INNER - 3 * gap) / 4
    lead, y0 = 40, 44
    out = []
    rows = max(len(items) for _, items in STACK_GROUPS)
    for c, (label_, items) in enumerate(STACK_GROUPS):
        x = M + c * (cw + gap)
        out.append(f'<g class="fade" style="animation-delay:{c * .1:.2f}s">'
                   f'<rect x="{x:.1f}" y="{y0 - 26}" width="28" height="3" fill="{t["accent"]}"/>'
                   f'<text x="{x:.1f}" y="{y0}" class="n">{label_}</text></g>')
        for r, item in enumerate(items):
            y = y0 + 30 + (r + 1) * lead - 14
            out.append(f'<g class="fade" style="animation-delay:{.25 + c * .1 + r * .06:.2f}s">'
                       f'<line x1="{x:.1f}" y1="{y + 14:.1f}" x2="{x + cw:.1f}" y2="{y + 14:.1f}" class="rule"/>'
                       f'<text x="{x:.1f}" y="{y:.1f}" class="b">{html.escape(item)}</text></g>')
    h = round(y0 + 30 + rows * lead + 16)
    alt = "; ".join(f"{l.split(maxsplit=1)[1].title()}: {', '.join(i)}" for l, i in STACK_GROUPS)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{html.escape(alt)}">
<style>
{font_css("T", "MB")}
.b{{font-family:'T';font-size:23px;fill:{t["fg"]}}}
.n{{font-family:'MB';font-weight:700;font-size:15px;letter-spacing:2px;fill:{t["accent"]}}}
.rule{{stroke:{t["line"]};stroke-width:1}}
.fade{{animation:fade .7s cubic-bezier(.2,.8,.2,1) backwards}}
@keyframes fade{{from{{opacity:0;transform:translateY(10px)}}}}
{REDUCED_MOTION}
</style>
{"".join(out)}
</svg>
"""


def main():
    for theme in THEMES:
        (ASSETS / f"hero-{theme}.svg").write_text(hero(theme), encoding="utf-8")
        for num, title in SECTIONS:
            slug = title.lower().replace(" ", "-")
            (ASSETS / f"label-{slug}-{theme}.svg").write_text(label(theme, num, title), encoding="utf-8")
        for i, (slug, index, title, value) in enumerate(CONTACTS):
            (ASSETS / f"contact-{slug}-{theme}.svg").write_text(
                tile(theme, index, title, value, round(i * 0.15, 2)), encoding="utf-8")
        (ASSETS / f"stack-marquee-{theme}.svg").write_text(marquee(theme), encoding="utf-8")
        (ASSETS / f"stack-{theme}.svg").write_text(stack_panel(theme), encoding="utf-8")
        (ASSETS / f"about-{theme}.svg").write_text(about(theme), encoding="utf-8")
        for i, (slug, *fields) in enumerate(PROJECTS, start=1):
            (ASSETS / f"project-{slug}-{theme}.svg").write_text(card(theme, i, *fields), encoding="utf-8")
    print("Built hero, labels, contact tiles and marquee for", ", ".join(THEMES))


if __name__ == "__main__":
    main()
