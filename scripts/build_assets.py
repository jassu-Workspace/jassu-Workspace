#!/usr/bin/env python3
"""Build the hero and section-label SVGs. Run locally when copy changes.

Needs fontTools (to measure text so the name block is set flush to both margins).
The daily CI job does not run this file.
"""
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

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Jaswanth Sri Sai Venkat Dangeti. AI Systems Engineer.">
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
  <text x="{M + 22}" y="69" class="m">AI SYSTEMS ENGINEER</text>
  <text x="{W - M}" y="69" text-anchor="end" class="m mu">FULL-STACK PRODUCT BUILDER</text>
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


def main():
    for theme in THEMES:
        (ASSETS / f"hero-{theme}.svg").write_text(hero(theme), encoding="utf-8")
        for num, title in SECTIONS:
            slug = title.lower().replace(" ", "-")
            (ASSETS / f"label-{slug}-{theme}.svg").write_text(label(theme, num, title), encoding="utf-8")
    print("Built hero and", len(SECTIONS), "labels for", ", ".join(THEMES))


if __name__ == "__main__":
    main()
