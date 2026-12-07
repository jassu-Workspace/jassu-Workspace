#!/usr/bin/env python3
"""Write stats-dark.svg and stats-light.svg from the GitHub GraphQL API.

Standard library only (runs daily in CI). Needs GITHUB_TOKEN in the environment.
"""
import datetime
import html
import json
import os
import urllib.request

from brand import ASSETS, REDUCED_MOTION, THEMES, font_css

LOGIN = os.environ.get("PROFILE_LOGIN", "jassu-Workspace")
W, M = 1200, 56
INNER = W - 2 * M

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def fetch_user():
    token = os.environ["GITHUB_TOKEN"]
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats-generator"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def streaks(days):
    """(current, longest). Today counts only once it has a contribution."""
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    tail = counts[:-1] if counts and counts[-1] == 0 else counts
    current = 0
    for c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest


def levels(days):
    """Map each day to a heat level 0..4 using quartiles of the non-zero days."""
    nonzero = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    if not nonzero:
        return {d["date"]: 0 for d in days}
    cuts = [nonzero[int((len(nonzero) - 1) * q)] for q in (0.25, 0.5, 0.75)]
    return {d["date"]: 0 if not d["contributionCount"]
            else 1 + sum(d["contributionCount"] > c for c in cuts) for d in days}


def summarise(user):
    cc = user["contributionsCollection"]
    weeks = cc["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    current, longest = streaks(days)
    repos = user["repositories"]["nodes"]
    lang = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            lang[e["node"]["name"]] = lang.get(e["node"]["name"], 0) + e["size"]
    total = sum(lang.values()) or 1
    return {
        "weeks": weeks,
        "level": levels(days),
        "big": [(cc["contributionCalendar"]["totalContributions"], "CONTRIBUTIONS"),
                (current, "DAY CURRENT STREAK"), (longest, "DAY LONGEST STREAK")],
        "small": [(cc["totalCommitContributions"], "COMMITS"),
                  (cc["totalPullRequestContributions"], "PULL REQUESTS"),
                  (user["repositories"]["totalCount"], "REPOSITORIES"),
                  (sum(r["stargazerCount"] for r in repos), "STARS"),
                  (user["followers"]["totalCount"], "FOLLOWERS")],
        "langs": [(n, s / total * 100) for n, s in sorted(lang.items(), key=lambda kv: -kv[1])[:6]],
    }


def render(theme, s, today):
    t = THEMES[theme]
    out = []
    add = out.append

    add(f'<text x="{M}" y="40" class="m mu">LAST 12 MONTHS</text>')
    add(f'<text x="{W - M}" y="40" text-anchor="end" class="m mu">UPDATED {today}</text>')

    col = INNER / 3
    for i, (value, label) in enumerate(s["big"]):
        x = M + col * i
        fill = t["accent"] if i == 1 else t["fg"]
        add(f'<g class="fade" style="animation-delay:{0.1 + i * 0.12:.2f}s">'
            f'<text x="{x:.1f}" y="140" class="d" font-size="88" fill="{fill}">{value}</text>'
            f'<text x="{x + 2:.1f}" y="174" class="m mu">{label}</text></g>')

    # Contribution heatmap, revealed column by column.
    weeks, gap = s["weeks"], 4
    cell = (INNER + gap) / len(weeks) - gap
    y0 = 236
    last_month = None
    for wi, week in enumerate(weeks):
        x = M + wi * (cell + gap)
        month = week["contributionDays"][0]["date"][5:7]
        if month != last_month and wi < len(weeks) - 2:
            name = datetime.date(2000, int(month), 1).strftime("%b").upper()
            add(f'<text x="{x:.1f}" y="{y0 - 12}" class="m mu sm">{name}</text>')
            last_month = month
        delay = 0.3 + wi * 0.018
        add(f'<g class="pop" style="animation-delay:{delay:.3f}s">')
        for day in week["contributionDays"]:
            dow = datetime.date.fromisoformat(day["date"]).isoweekday() % 7
            y = y0 + dow * (cell + gap)
            add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" '
                f'fill="{t["heat"][s["level"][day["date"]]]}"/>')
        add("</g>")
    y_end = y0 + 7 * (cell + gap) - gap

    lx = W - M - 5 * 16
    add(f'<text x="{lx - 12:.1f}" y="{y_end + 30:.1f}" text-anchor="end" class="m mu sm">LESS</text>')
    for i, c in enumerate(t["heat"]):
        add(f'<rect x="{lx + i * 16:.1f}" y="{y_end + 19:.1f}" width="12" height="12" rx="2" fill="{c}"/>')
    add(f'<text x="{M}" y="{y_end + 30:.1f}" class="m mu sm">ONE SQUARE = ONE DAY</text>')

    y_rule = y_end + 60
    add(f'<line x1="{M}" y1="{y_rule:.1f}" x2="{W - M}" y2="{y_rule:.1f}" class="rule"/>')

    col5 = INNER / 5
    for i, (value, label) in enumerate(s["small"]):
        x = M + col5 * i
        add(f'<text x="{x:.1f}" y="{y_rule + 62:.1f}" class="d" font-size="40" fill="{t["fg"]}">{value}</text>'
            f'<text x="{x + 1:.1f}" y="{y_rule + 88:.1f}" class="m mu sm">{label}</text>')

    y_rule2 = y_rule + 124
    add(f'<line x1="{M}" y1="{y_rule2:.1f}" x2="{W - M}" y2="{y_rule2:.1f}" class="rule"/>')

    y_bar = y_rule2 + 40
    add(f'<text x="{M}" y="{y_bar - 14:.1f}" class="m mu sm">LANGUAGES BY CODE SIZE</text>')
    x = float(M)
    shades = [1, 0.75, 0.55, 0.4, 0.28, 0.18]
    for i, (name, pct) in enumerate(s["langs"]):
        w = INNER * pct / 100
        fill = t["accent"] if i == 0 else t["fg"]
        op = 1 if i == 0 else shades[i]
        add(f'<rect class="grow" x="{x:.1f}" y="{y_bar:.1f}" width="{w:.1f}" height="10" fill="{fill}" '
            f'fill-opacity="{op}" style="animation-delay:{1.2 + i * 0.08:.2f}s"/>')
        x += w
    col6 = INNER / 3
    for i, (name, pct) in enumerate(s["langs"]):
        cx = M + col6 * (i % 3)
        cy = y_bar + 44 + (i // 3) * 28
        fill = t["accent"] if i == 0 else t["fg"]
        op = 1 if i == 0 else shades[i]
        add(f'<rect x="{cx:.1f}" y="{cy - 10:.1f}" width="10" height="10" fill="{fill}" fill-opacity="{op}"/>'
            f'<text x="{cx + 20:.1f}" y="{cy:.1f}" class="m">{html.escape(name.upper())}'
            f'<tspan class="mu"> {pct:.1f}%</tspan></text>')
    h = round(y_bar + 44 + 28 * ((len(s["langs"]) + 2) // 3) + 16)

    css = f"""{font_css("D", "M")}
.d{{font-family:'D';font-weight:900;letter-spacing:-1px}}
.m{{font-family:'M';font-size:15px;letter-spacing:1.5px;fill:{t["fg"]}}}
.sm{{font-size:13px}}
.mu{{fill:{t["muted"]}}}
.rule{{stroke:{t["line"]};stroke-width:1.5}}
.fade{{animation:fade .8s cubic-bezier(.2,.8,.2,1) backwards}}
.pop{{animation:pop .5s ease-out backwards}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow .7s cubic-bezier(.2,.8,.2,1) backwards}}
@keyframes fade{{from{{opacity:0;transform:translateY(10px)}}}}
@keyframes pop{{from{{opacity:0}}}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
{REDUCED_MOTION}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'role="img" aria-label="GitHub activity: contributions, streaks, heatmap and languages">\n'
            f"<style>\n{css}\n</style>\n" + "\n".join(out) + "\n</svg>\n")


def main():
    s = summarise(fetch_user())
    today = datetime.date.today().isoformat()
    for theme in THEMES:
        (ASSETS / f"stats-{theme}.svg").write_text(render(theme, s, today), encoding="utf-8")
    print("Wrote stats-dark.svg and stats-light.svg")


if __name__ == "__main__":
    main()
