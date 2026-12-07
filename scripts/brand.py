"""Shared palette and embedded fonts for every profile SVG. Standard library only."""
import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT_DIR = ASSETS / "fonts"

# One accent (signal orange) on ink and paper. Heat = contribution levels 0..4.
THEMES = {
    "dark": dict(bg="#0E0E0C", fg="#F2EFE8", muted="#8C887F", line="#2B2A27", accent="#FF5B1F",
                 heat=["#1C1B19", "#4A2416", "#8A3A1C", "#C9481D", "#FF5B1F"]),
    "light": dict(bg="#F2EFE8", fg="#0E0E0C", muted="#6E6A62", line="#D9D4C9", accent="#E8490F",
                  heat=["#E4DFD4", "#F7C6AE", "#F59A72", "#EE6D38", "#E8490F"]),
}

# family name -> (file, weight). D = display, M = mono, MB = mono bold.
FONTS = {
    "D": ("inter-900.woff2", 900),
    "T": ("inter-400.woff2", 400),
    "M": ("jbmono-400.woff2", 400),
    "MB": ("jbmono-700.woff2", 700),
}


def font_css(*families):
    """@font-face rules with the fonts inlined, so the SVG renders the same inside <img>."""
    rules = []
    for fam in families:
        file, weight = FONTS[fam]
        data = base64.b64encode((FONT_DIR / file).read_bytes()).decode()
        rules.append(
            f"@font-face{{font-family:'{fam}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}"
        )
    return "\n".join(rules)


REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
