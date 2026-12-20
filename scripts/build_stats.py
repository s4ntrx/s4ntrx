"""Builds assets/stats.svg. REST gives repo stats; with GITHUB_TOKEN set, GraphQL adds commits, PRs, issues and the contribution calendar.
Run: python scripts/build_stats.py [username]"""
import json, os, urllib.request
from datetime import date, datetime, timedelta, timezone
from build_hero import api, USER
from common import sticker

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SHADES = ["#141414", "#2b2b2b", "#555555", "#9a9a9a", "#f5f5f5"]
QUERY = """query($login:String!,$from:DateTime!){user(login:$login){contributionsCollection(from:$from){
totalCommitContributions totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions
contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""


def repo_stats():
    repos, page = [], 1
    while True:
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    return {"stars": sum(r["stargazers_count"] for r in own), "forks_received": sum(r["forks_count"] for r in own),
            "original": len(own), "forked": len(repos) - len(own)}


def contributions():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    since = (datetime.now(timezone.utc) - timedelta(days=365)).strftime("%Y-%m-%dT00:00:00Z")
    req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                 data=json.dumps({"query": QUERY, "variables": {"login": USER, "from": since}}).encode(),
                                 headers={"Authorization": "Bearer " + token, "User-Agent": "stats-build"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]["user"]["contributionsCollection"]


def fmt(iso):
    d = date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}"


def streaks(days):
    runs, run = [], []
    for d in days:
        if d["contributionCount"]:
            run.append(d)
        else:
            if run:
                runs.append(run)
            run = []
    if run:
        runs.append(run)
    info = lambda r: {"days": len(r), "from": fmt(r[0]["date"]), "to": fmt(r[-1]["date"])}
    best = max(runs, key=len) if runs else None
    last = runs[-1] if runs else None
    alive = last and (last[-1] is days[-1] or last[-1] is days[-2])
    return (info(last) if alive else {"days": 0, "from": "", "to": ""}), (info(best) if best else {"days": 0, "from": "", "to": ""})


def streak_data(cal, created):
    if cal:
        days = [d for w in cal["weeks"] for d in w["contributionDays"]]
        cur, best = streaks(days)
        start = max(days[0]["date"], created[:10])
        return {"total": cal["totalContributions"], "total_from": fmt(start), "current": cur, "longest": best}
    try:
        return json.load(open("streak_seed.json"))
    except FileNotFoundError:
        return None


FLAME = "M12 2c1 3-1 4-2 6-1.3 2.4.2 4 1 4.5C10.5 11 12 9 14 8c0 3 3 4.5 3 8a5 5 0 0 1-10 0c0-2 .8-3.3 2-4.5C8 8 11 6 12 2z"


def streak_block(sd, y):
    w = 824 / 3
    out = f'<rect x="28.5" y="{y + .5}" width="823" height="137" rx="6" fill="none" stroke="#333"/>'
    y += 18
    for i in (1, 2):
        out += f'<line x1="{28 + i * w:.1f}" y1="{y + 4}" x2="{28 + i * w:.1f}" y2="{y + 100}" stroke="#262626"/>'
    def col(i, value, label, rng, bold=False):
        cx = 28 + w * (i + .5)
        return (f'<text x="{cx:.1f}" y="{y + 52}" font-size="30" font-weight="700" fill="#fff" text-anchor="middle">{value:,}</text>'
                f'<text x="{cx:.1f}" y="{y + 82}" font-size="12" fill="#e5e5e5" text-anchor="middle">{label}</text>'
                f'<text x="{cx:.1f}" y="{y + 100}" font-size="11" fill="#737373" text-anchor="middle">{rng}</text>')
    out += col(0, sd["total"], "Total contributions", f"{sd['total_from']} - Present")
    cx, cy = 28 + w * 1.5, y + 38
    cur = sd["current"]
    out += (f'<circle cx="{cx:.1f}" cy="{cy}" r="34" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" '
            f'stroke-dasharray="190 23.6" transform="rotate(-71.5 {cx:.1f} {cy})"/>'
            f'<svg x="{cx - 10:.1f}" y="{cy - 45}" width="20" height="20" viewBox="0 0 24 24"><path fill="#fff" d="{FLAME}"/></svg>'
            f'<text x="{cx:.1f}" y="{cy + 9}" font-size="26" font-weight="700" fill="#fff" text-anchor="middle">{cur["days"]:,}</text>'
            f'<text x="{cx:.1f}" y="{y + 92}" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">Current streak</text>'
            f'<text x="{cx:.1f}" y="{y + 110}" font-size="11" fill="#737373" text-anchor="middle">{cur["from"]} - {cur["to"]}</text>')
    lo = sd["longest"]
    out += col(2, lo["days"], "Longest streak", f"{lo['from']} - {lo['to']}")
    return out


def tiles(items, y, x0=28, width=824):
    w, out = width / len(items), ""
    for i, (label, value) in enumerate(items):
        x = x0 + i * w + (16 if i else 0)
        if i:
            out += f'<line x1="{x0 + i * w}" y1="{y}" x2="{x0 + i * w}" y2="{y + 56}" stroke="#262626"/>'
        out += f'<text x="{x}" y="{y + 14}" font-size="12" fill="#737373">{label}</text>'
        out += f'<text x="{x}" y="{y + 50}" font-size="30" font-weight="700" fill="#fff">{value:,}</text>'
    return out


def activity_data(cal):
    if cal:
        days = [d for w in cal["weeks"] for d in w["contributionDays"]]
        top = max(d["contributionCount"] for d in days) or 1
        level = lambda n: 0 if n == 0 else min(4, -(-4 * n // top))
        weeks = cal["weeks"][-52:]
        recent = days[-30:]
        return {"start": weeks[0]["contributionDays"][0]["date"],
                "levels": [[level(d["contributionCount"]) for d in w["contributionDays"]] for w in weeks],
                "recent": [d["contributionCount"] for d in recent], "recent_from": recent[0]["date"], "recent_to": recent[-1]["date"]}
    try:
        return json.load(open("activity_seed.json"))
    except FileNotFoundError:
        return None


def card(y, h):
    return f'<rect x="28.5" y="{y + .5}" width="823" height="{h - 1}" rx="6" fill="none" stroke="#333"/>'


GREYS = ["none", "#4d4d4d", "#808080", "#b8b8b8", "#ffffff"]


def cell(x, y, lvl, size=11.5):
    if lvl == 0:
        return f'<rect x="{x + .5:g}" y="{y + .5:g}" width="{size - 1}" height="{size - 1}" rx="2" fill="none" stroke="#2e2e2e"/>'
    return f'<rect x="{x:g}" y="{y:g}" width="{size}" height="{size}" rx="2" fill="{GREYS[lvl]}"/>'


def heat_card(act, y):
    gx, pitch = 74, (852 - 16 - 74) / 52
    out, start, prev_m, last_lab = card(y, 182), date.fromisoformat(act["start"]), None, -9
    for k in range(len(act["levels"])):
        m = (start + timedelta(days=7 * k)).month
        if m != prev_m and k - last_lab >= 2:
            out += f'<text x="{gx + k * pitch:.1f}" y="{y + 26}" font-size="11" fill="#737373">{(start + timedelta(days=7 * k)).strftime("%b")}</text>'
            last_lab = k
        prev_m = m
    top = y + 36
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out += f'<text x="44" y="{top + r * pitch + 9:.1f}" font-size="11" fill="#737373">{name}</text>'
    for k, col in enumerate(act["levels"]):
        for r, v in enumerate(col):
            out += cell(gx + k * pitch, top + r * pitch, v)
    ly = top + 7 * pitch + 12
    out += f'<text x="{852 - 16 - 5 * 15 - 68:.1f}" y="{ly + 9}" font-size="11" fill="#737373">Less</text>'
    for i in range(5):
        out += cell(852 - 16 - 5 * 15 - 34 + i * 15, ly, i)
    return out + f'<text x="{852 - 16}" y="{ly + 9}" font-size="11" fill="#737373" text-anchor="end">More</text>'


def smooth(pts):
    n = len(pts)
    dx = [pts[i + 1][0] - pts[i][0] for i in range(n - 1)]
    sl = [(pts[i + 1][1] - pts[i][1]) / dx[i] for i in range(n - 1)]
    m = [sl[0]] + [0 if sl[i - 1] * sl[i] <= 0 else 2 * sl[i - 1] * sl[i] / (sl[i - 1] + sl[i]) for i in range(1, n - 1)] + [sl[-1]]
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n - 1):
        d += f"C{pts[i][0] + dx[i] / 3:.1f},{pts[i][1] + m[i] * dx[i] / 3:.1f} {pts[i + 1][0] - dx[i] / 3:.1f},{pts[i + 1][1] - m[i + 1] * dx[i] / 3:.1f} {pts[i + 1][0]:.1f},{pts[i + 1][1]:.1f}"
    return d


def activity_card(act, y):
    vals, x0, x1, ty, by = act["recent"], 78, 836, y + 80, y + 180
    top = max(max(vals), 4)
    pts = [(x0 + i * (x1 - x0) / (len(vals) - 1), by - v / top * (by - ty)) for i, v in enumerate(vals)]
    out = card(y, 220)
    out += f'<text x="44" y="{y + 32}" font-size="15" font-weight="700" fill="#fff" letter-spacing="1">30-DAY ACTIVITY // {sum(vals)} CONTRIBUTIONS</text>'
    out += f'<text x="44" y="{y + 52}" font-size="11" fill="#737373">{act["recent_from"]} / {act["recent_to"]}  |  UPDATED DAILY</text>'
    for i in range(5):
        gy = by - i * (by - ty) / 4
        out += f'<line x1="{x0}" y1="{gy:.1f}" x2="{x1}" y2="{gy:.1f}" stroke="#1f1f1f"/><text x="{x0 - 10}" y="{gy + 4:.1f}" font-size="11" fill="#737373" text-anchor="end">{round(top * i / 4)}</text>'
    curve = smooth(pts)
    out += f'<path d="{curve}L{x1},{by}L{x0},{by}Z" fill="url(#actfill)"/><path d="{curve}" fill="none" stroke="#e5e5e5" stroke-width="2"/>'
    out += "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="#000" stroke="#e5e5e5" stroke-width="1.5"/>' for px, py in pts)
    end = date.fromisoformat(act["recent_to"])
    for i in (0, 7, 14, 21, 29):
        d = end - timedelta(days=29 - i)
        out += f'<text x="{pts[i][0]:.1f}" y="{by + 22}" font-size="11" fill="#737373" text-anchor="{'end' if i == 29 else 'middle'}">{d.strftime("%b")} {d.day:02d}</text>'
    return out


def build():
    s, c = repo_stats(), contributions()
    cal = c["contributionCalendar"] if c else None
    sd = streak_data(cal, api(f"/users/{USER}")["created_at"] if c else "")
    act = activity_data(cal)
    body = tiles([("total stars", s["stars"]), ("forks received", s["forks_received"]),
                  ("original repos", s["original"]), ("forked repos", s["forked"])], 76)
    h = 150
    if sd:
        body += streak_block(sd, 158)
        h = 312
    if act:
        body += heat_card(act, 320) + activity_card(act, 518)
        h = 754
    if c:
        body += tiles([("commits, 12 months", c["totalCommitContributions"]), ("pull requests", c["totalPullRequestContributions"]),
                       ("issues", c["totalIssueContributions"]), ("reviews", c["totalPullRequestReviewContributions"])], 762)
        h = 838
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {h}" width="880" height="{h}" role="img" aria-label="GitHub stats for {USER}">
<rect x=".5" y=".5" width="879" height="{h - 1}" rx="8" fill="#000" stroke="#262626"/>
<defs><linearGradient id="actfill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<g font-family="{MONO}"><text x="28" y="38" font-size="15" font-weight="700" fill="#fff">GitHub stats</text>
<text x="132" y="38" font-size="12" fill="#737373">as of {date.today().isoformat()}</text>
<line x1="28" y1="56" x2="852" y2="56" stroke="#262626"/>{body}</g>{sticker("verified", 726, 8, 40, 3)}</svg>'''


if __name__ == "__main__":
    open("assets/stats.svg", "w").write(build())
