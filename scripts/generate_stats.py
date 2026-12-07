#!/usr/bin/env python3
"""Write dark and light stats SVGs into assets/ from the GitHub GraphQL API.

Standard library only. Needs GITHUB_TOKEN in the environment.
"""
import html
import json
import os
import pathlib
import urllib.request

LOGIN = os.environ.get("PROFILE_LOGIN", "jassu-Workspace")
TOKEN = os.environ["GITHUB_TOKEN"]
ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": dict(bg="#0B1120", card="#111B30", border="#1E293B", title="#22D3EE",
                 label="#94A3B8", value="#F8FAFC", text="#CBD5E1"),
    "light": dict(bg="#F8FAFC", card="#FFFFFF", border="#CBD5E1", title="#0E7490",
                  label="#64748B", value="#0F172A", text="#334155"),
}
FONT = "'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif"


def fetch_user():
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "profile-stats-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def summarise(user):
    repos = user["repositories"]["nodes"]
    lang_bytes, lang_color = {}, {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
            lang_color[name] = edge["node"]["color"] or "#8B949E"
    total = sum(lang_bytes.values()) or 1
    top = sorted(lang_bytes.items(), key=lambda kv: -kv[1])[:6]
    contrib = user["contributionsCollection"]
    stats = [
        ("Commits", contrib["totalCommitContributions"]),
        ("Pull requests", contrib["totalPullRequestContributions"]),
        ("Issues", contrib["totalIssueContributions"]),
        ("Stars", sum(r["stargazerCount"] for r in repos)),
        ("Repositories", user["repositories"]["totalCount"]),
        ("Followers", user["followers"]["totalCount"]),
    ]
    languages = [(name, size / total * 100, lang_color[name]) for name, size in top]
    return stats, languages


def render(theme, stats, languages):
    t = THEMES[theme]
    width, height = 840, 300
    cell = (width - 64) / len(stats)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="GitHub stats and top languages">',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="16" '
        f'fill="{t["card"]}" stroke="{t["border"]}"/>',
        f'<text x="32" y="44" font-family="{FONT}" font-size="20" font-weight="600" '
        f'fill="{t["title"]}">GitHub at a glance</text>',
    ]
    for i, (label, value) in enumerate(stats):
        cx = 32 + cell * i + cell / 2
        parts.append(
            f'<text x="{cx:.1f}" y="110" text-anchor="middle" font-family="{FONT}" '
            f'font-size="30" font-weight="700" fill="{t["value"]}">{value}</text>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="136" text-anchor="middle" font-family="{FONT}" '
            f'font-size="13" fill="{t["label"]}">{html.escape(label)}</text>'
        )
    parts.append(f'<line x1="32" y1="160" x2="{width - 32}" y2="160" stroke="{t["border"]}"/>')
    parts.append(
        f'<text x="32" y="192" font-family="{FONT}" font-size="15" font-weight="600" '
        f'fill="{t["title"]}">Top languages</text>'
    )
    x = 32.0
    bar_width = width - 64
    for name, pct, color in languages:
        seg = bar_width * pct / 100
        parts.append(f'<rect x="{x:.1f}" y="206" width="{seg:.1f}" height="12" fill="{color}"/>')
        x += seg
    for i, (name, pct, color) in enumerate(languages):
        col, row = i % 3, i // 3
        lx = 32 + col * 260
        ly = 248 + row * 22
        parts.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>')
        parts.append(
            f'<text x="{lx + 16}" y="{ly}" font-family="{FONT}" font-size="13" '
            f'fill="{t["text"]}">{html.escape(name)} {pct:.1f}%</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    stats, languages = summarise(fetch_user())
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"stats-{theme}.svg").write_text(render(theme, stats, languages), encoding="utf-8")
    print("Wrote stats-dark.svg and stats-light.svg")


if __name__ == "__main__":
    main()
