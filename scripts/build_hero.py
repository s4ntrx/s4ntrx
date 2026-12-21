"""Builds assets/hero.svg from GitHub profile data. Run: python scripts/build_hero.py [username]"""
import io, json, math, os, sys, urllib.request
from datetime import datetime, timezone
from PIL import Image, ImageOps

USER = sys.argv[1] if len(sys.argv) > 1 else "s4ntrx"
GRID, PITCH, CELL, LEFT, TOP = 98, 4, 3.3, 464, 16
SHADES = ["#0a0a0a", "#1c1c1c", "#333333", "#4d4d4d", "#6b6b6b", "#8f8f8f", "#bdbdbd", "#f5f5f5"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
NAME_UPM, NAME_WIDTH = 1000, 7162
NAME_GLYPHS = '''<path transform="translate(0 0)" d="M35 235H308Q315 214 349.0 199.5Q383 185 440.5 177.5Q498 170 574 170Q649 170 692.5 174.5Q736 179 754.0 190.5Q772 202 772 222Q772 241 743.0 251.5Q714 262 640.0 266.0Q566 270 432 270Q332 270 259.5 279.5Q187 289 140.5 309.5Q94 330 72.0 361.5Q50 393 50 437Q50 513 101.5 562.5Q153 612 257.5 636.5Q362 661 519 661Q749 661 870.5 594.5Q992 528 992 403H733Q728 436 671.0 453.5Q614 471 509 471Q405 471 354.5 459.0Q304 447 304 418Q304 403 318.0 394.0Q332 385 366.5 379.5Q401 374 464.0 372.0Q527 370 624 370Q731 370 806.0 359.5Q881 349 927.5 328.0Q974 307 995.0 274.5Q1016 242 1016 198Q1016 122 968.0 74.0Q920 26 816.0 3.0Q712 -20 544 -20Q449 -20 369.5 -9.0Q290 2 228.0 23.5Q166 45 123.0 76.5Q80 108 57.5 147.5Q35 187 35 235Z"/><path transform="translate(1096 0)" d="M900 495V115H1064V-35H900V-145H660V-35H50V115L660 495ZM660 115V283L398 115Z"/><path transform="translate(2230 0)" d="M980 251V640H1230V0H980L320 382V0H70V640H320Z"/><path transform="translate(3570 0)" d="M30 640H1070V450H675V0H425V450H30Z"/><path transform="translate(4710 0)" d="M70 0V640H843Q934 640 1006.5 619.5Q1079 599 1121.5 551.0Q1164 503 1164 420Q1164 365 1144.0 329.0Q1124 293 1089.0 273.0Q1054 253 1009 244Q1000 242 992 241Q1010 239 1026 237Q1090 228 1115.5 204.5Q1141 181 1141 137V0H891V107Q891 137 879.5 152.5Q868 168 829.5 174.0Q791 180 711 180H320V0ZM320 347H843Q873 347 893.5 357.0Q914 367 914 395Q914 421 893.5 430.5Q873 440 843 440H320Z"/><path transform="translate(5982 0)" d="M780 640H1100L724 323L1110 0H790L569 191L350 0H30L415 323L40 640H360L570 455Z"/>'''


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"User-Agent": "hero-build"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def repo_summary():
    repos, page = [], 1
    while True:
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    pushes = [r["pushed_at"] for r in repos if r.get("pushed_at")]
    return {"stars": sum(r["stargazers_count"] for r in own), "forks": sum(r["forks_count"] for r in own),
            "last_push": max(pushes) if pushes else None}


def total_stars():
    return repo_summary()["stars"]


def ago(iso):
    t = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    s = int((datetime.now(timezone.utc) - t).total_seconds())
    return f"{max(s // 60, 1)} min ago" if s < 3600 else f"{s // 3600} h ago" if s < 86400 else f"{s // 86400} d ago"


def avatar_image(u):
    url = (u or {}).get("avatar_url")
    if url:
        try:
            req = urllib.request.Request(url + ("&" if "?" in url else "?") + "s=400", headers={"User-Agent": "hero-build"})
            img = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("L")
            side = min(img.size)
            left, top = (img.width - side) // 2, (img.height - side) // 2
            return img.crop((left, top, left + side, top + side))
        except Exception as err:
            print("avatar fetch failed, using assets/portrait.jpg:", err)
    return Image.open("assets/portrait.jpg").convert("L").crop((270, 130, 930, 790))


def portrait(u=None):
    img = ImageOps.equalize(ImageOps.autocontrast(avatar_image(u), cutoff=1)).resize((GRID, GRID), Image.LANCZOS)
    levels = {}
    for r in range(GRID):
        for c in range(GRID):
            lvl = min(7, int((img.getpixel((c, r)) / 255) ** 0.85 * 8))
            levels.setdefault(lvl, []).append(f"M{LEFT + c * PITCH:g} {TOP + r * PITCH:g}h{CELL}v{CELL}h-{CELL}z")
    return "".join(f'<path fill="{SHADES[l]}" d="{"".join(p)}"/>' for l, p in sorted(levels.items()))


def star(cx, cy, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.42
        pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return " ".join(pts)


def build():
    u = api(f"/users/{USER}")
    rs = repo_summary()
    joined = datetime.strptime(u["created_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %Y")
    rows = [("location", u.get("location")), ("joined", joined),
            ("x", "@" + u["twitter_username"] if u.get("twitter_username") else None),
            ("mail", u.get("blog") if u.get("blog") and "@" in u["blog"] else None)]
    info = "".join(f'<text x="28" y="{250 + i * 22}" font-size="12" fill="#737373">{k}</text><text x="110" y="{250 + i * 22}" font-size="14" fill="#e5e5e5">{v}</text>'
                   for i, (k, v) in enumerate([r for r in rows if r[1]]))
    tiles = [("repos", u["public_repos"]), ("forks received", rs["forks"]), ("followers", u["followers"]), ("following", u["following"])]
    strip = ""
    for i, (lab, val) in enumerate(tiles):
        x = 28 + i * 206
        if i:
            strip += f'<line x1="{x - 12}" y1="440" x2="{x - 12}" y2="486" stroke="#262626"/>'
        strip += f'<text x="{x}" y="450" font-size="11" fill="#737373">{lab}</text><text x="{x}" y="480" font-size="26" font-weight="700" fill="#fff">{val:,}</text>'
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    push = f"  |  last push {ago(rs['last_push'])}" if rs["last_push"] else ""
    k = 56 / NAME_UPM
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 500" width="880" height="500" role="img" aria-label="{u.get("name") or USER}, {rs["stars"]:,} total stars">
<rect x=".5" y=".5" width="879" height="499" rx="10" fill="#000" stroke="#262626"/>
{portrait(u)}
<g font-family="{MONO}">
<text x="28" y="44" font-size="13" fill="#737373">~/{USER} $ whoami</text>
<rect x="168" y="33" width="8" height="14" fill="#e5e5e5"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>
<circle cx="32" cy="62" r="3.5" fill="#fff"><animate attributeName="opacity" values="1;.25;1" dur="2.4s" repeatCount="indefinite"/></circle>
<text x="43" y="66" font-size="11" fill="#737373">synced {now} UTC{push}</text>
<g fill="#fff" transform="translate(26 134) scale({k:.5f} -{k:.5f})">{NAME_GLYPHS}</g>
<text x="28" y="170" font-size="16" fill="#d4d4d4">{u.get("bio") or ""}</text>
<text x="28" y="194" font-size="12" fill="#737373">Cybersecurity and Mythology.</text>
<text x="28" y="212" font-size="12" fill="#737373">Defend the gate. Study the myth.</text>
{info}
<line x1="28" y1="346" x2="436" y2="346" stroke="#262626"/>
<polygon points="{star(36, 363, 7)}" fill="#fff"/>
<text x="50" y="367" font-size="12" fill="#737373">total stars</text>
<text x="26" y="417" font-size="60" font-weight="700" fill="#fff">{rs["stars"]:,}</text>
<line x1="28" y1="426" x2="852" y2="426" stroke="#262626"/>{strip}
</g></svg>'''


if __name__ == "__main__":
    with open("assets/hero.svg", "w") as f:
        f.write(build())
