"""Renders the live 'git stats' card from the GitHub contribution calendar.

    GITHUB_TOKEN=... python3 scripts/stats.py <login> <out.svg>

Runs daily in GitHub Actions (see .github/workflows/stats.yml). Standard library only.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

from term import BG, BORDER, FG, MUTED, DIM, RED, BLUE, RED_T, BLUE_T, GREEN, W, CHW, PLEN, Card, esc, spans, prompt

QUERY = """query($login:String!){user(login:$login){createdAt
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{contributionCount date weekday}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "terminal-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def streaks(days):
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, cur)
    # current: ending today, or yesterday if today has nothing yet
    current = 0
    tail = days[:-1] if days and days[-1]["contributionCount"] == 0 else days
    for d in reversed(tail):
        if d["contributionCount"] == 0:
            break
        current += 1
    return current, longest


def render(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    current, longest = streaks(days)
    best = max(days, key=lambda d: d["contributionCount"])
    active = sum(1 for d in days if d["contributionCount"] > 0)
    by_wd = [0] * 7
    for d in days:
        by_wd[d["weekday"]] += d["contributionCount"]
    wd_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    busiest = wd_names[max(range(7), key=lambda i: by_wd[i])]
    since = user["createdAt"][:4]
    today = dt.date.today().isoformat()

    H = 430
    c = Card("git stats — daniel@ticode", H, f"GitHub activity: {total} contributions in the last year, "
                                               f"current streak {current} days, longest streak {longest} days")
    X = 40
    c.body.append(prompt(X, 70))
    c.typed(X + PLEN * CHW, 70, "git stats --author=daniel --since='1 year ago'", 0.3, 1.2)

    # stat tiles
    best_date = dt.date.fromisoformat(best["date"]).strftime("%b %d")
    tiles = [("contributions", f"{total:,}".replace(",", " "), "last 12 months", BLUE_T),
             ("current streak", f"{current}", "days in a row", RED_T if current else MUTED),
             ("longest streak", f"{longest}", "days in a row", FG),
             ("best day", f"{best['contributionCount']}", f"on {best_date}", GREEN)]
    tw, gap, ty = 182, 17, 92
    for i, (label, val, sub, col) in enumerate(tiles):
        x = X + i * (tw + gap)
        cls = f"tile{i}"
        c.fade(cls, 1.6 + i * 0.12, 0.35)
        c.body.append(f'<g class="{cls}"><rect x="{x}" y="{ty}" width="{tw}" height="78" rx="8" fill="#0b0f14" stroke="{BORDER}"/>'
                      f'<text x="{x + 14}" y="{ty + 22}" fill="{MUTED}" style="font-size:12px">{esc(label)}</text>'
                      f'<text x="{x + 14}" y="{ty + 50}" fill="{col}" style="font-size:26px;font-weight:bold">{esc(val)}</text>'
                      f'<text x="{x + 14}" y="{ty + 68}" fill="{DIM}" style="font-size:11.5px">{esc(sub)}</text></g>')

    # heatmap
    hx, hy, pitch, cell = X, 222, 14.7, 11.5
    nz = sorted(d["contributionCount"] for d in days if d["contributionCount"] > 0) or [1]
    q = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)]
    ramp = ["#161b22", "#0c2d6b", "#14479e", "#1e6eff", "#7fb0ff"]

    def level(n):
        if n == 0:
            return 0
        return 1 + sum(n > t for t in q)

    c.css.append(".hc{opacity:0;animation:in .4s ease-out forwards}"
                 ".hb{animation:in .4s ease-out forwards,hp 2s ease-in-out infinite}@keyframes hp{50%{opacity:.45}}")
    months_done = set()
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            date = dt.date.fromisoformat(d["date"])
            x, y = hx + wi * pitch, hy + d["weekday"] * pitch
            if date.day <= 7 and d["weekday"] == 0 and (date.year, date.month) not in months_done and wi < len(weeks) - 1:
                months_done.add((date.year, date.month))
                c.body.append(f'<text x="{x}" y="{hy - 8}" fill="{MUTED}" style="font-size:11px">{date.strftime("%b")}</text>')
            n = d["contributionCount"]
            is_best = d is best
            fill = RED if is_best else ramp[level(n)]
            cls = "hc hb" if is_best else "hc"
            c.body.append(f'<rect class="{cls}" style="animation-delay:{1.9 + wi * 0.022:.3f}s{",3s" if is_best else ""}" '
                          f'x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}">'
                          f'<title>{n} on {d["date"]}</title></rect>')
    # legend
    ly = hy + 7 * pitch + 20
    lx = hx + len(weeks) * pitch - 5 * 15 - 70
    c.fade("leg", 3.0, 0.3)
    leg = [f'<text x="{lx - 6}" y="{ly}" fill="{MUTED}" text-anchor="end" style="font-size:11px">less</text>']
    for k, col in enumerate(ramp):
        leg.append(f'<rect x="{lx + k * 15}" y="{ly - 10}" width="11.5" height="11.5" rx="2.5" fill="{col}"/>')
    leg.append(f'<text x="{lx + 5 * 15 + 4}" y="{ly}" fill="{MUTED}" style="font-size:11px">more</text>')
    leg.append(f'<rect x="{lx + 5 * 15 + 44}" y="{ly - 10}" width="11.5" height="11.5" rx="2.5" fill="{RED}"/>'
               f'<text x="{lx + 5 * 15 + 60}" y="{ly}" fill="{MUTED}" style="font-size:11px">best</text>')
    c.body.append('<g class="leg">' + "".join(leg) + "</g>")

    # summary lines
    sy = ly + 34
    c.fade("s1", 3.2, 0.3)
    c.body.append(f'<text class="s1" x="{X}" y="{sy}" xml:space="preserve">'
                  + spans([("› active days   ", MUTED), (f"{active}", FG), (f" / {len(days)}", MUTED),
                           ("     › daily average  ", MUTED), (f"{total / max(1, len(days)):.1f}", FG),
                           ("     › busiest weekday  ", MUTED), (busiest, BLUE_T)]) + "</text>")
    c.fade("s2", 3.4, 0.3)
    c.body.append(f'<text class="s2" x="{X}" y="{H - 18}" fill="{DIM}" style="font-size:11.5px">'
                  f'# on GitHub since {since} · auto-updated daily · last run {today}</text>')
    return c.render()


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is not set")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render(fetch(login, token)))
    print("wrote", out)
