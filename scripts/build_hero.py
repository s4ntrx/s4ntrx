"""Builds assets/hero.svg from GitHub profile data. Run: python scripts/build_hero.py [username]"""
import io, json, math, os, sys, urllib.request
from datetime import datetime
from PIL import Image, ImageOps

USER = sys.argv[1] if len(sys.argv) > 1 else "s4ntrx"
GRID, PITCH, CELL, LEFT, TOP = 56, 3.5, 3, 28, 7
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


def total_stars():
    stars, page = 0, 1
    while True:
        repos = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        stars += sum(r["stargazers_count"] for r in repos if not r["fork"])
        if len(repos) < 100:
            return stars
        page += 1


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
    stars = total_stars()
    joined = datetime.strptime(u["created_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %Y")
    rows = [("location", u.get("location")), ("joined", joined),
            ("x", "@" + u["twitter_username"] if u.get("twitter_username") else None),
            ("mail", u.get("blog") if u.get("blog") and "@" in u["blog"] else None)]
    rows = [(k, v) for k, v in rows if v]
    info = "".join(f'<text x="260" y="{146 + i * 16}" font-size="12" fill="#737373">{k}</text><text x="326" y="{146 + i * 16}" font-size="12" fill="#e5e5e5">{v}</text>' for i, (k, v) in enumerate(rows))
    side = "".join(f'<text x="738" y="{150 + i * 18}" font-size="12" fill="#737373">{k}</text><text x="852" y="{150 + i * 18}" font-size="12" fill="#e5e5e5" text-anchor="end">{v:,}</text>' for i, (k, v) in enumerate([("repos", u["public_repos"]), ("followers", u["followers"]), ("following", u["following"])]))
    k = 56 / NAME_UPM
    tagline = u.get("bio") or ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 210" width="880" height="210" role="img" aria-label="{u.get("name") or USER}, {stars:,} total stars">
<rect x=".5" y=".5" width="879" height="209" rx="8" fill="#000" stroke="#262626"/>
{portrait(u)}
<g font-family="{MONO}">
<text x="260" y="34" font-size="12" fill="#737373">~/{USER} $ whoami</text>
<rect x="382" y="25" width="7" height="12" fill="#e5e5e5"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>
<g fill="#fff" transform="translate(258 100) scale({k:.5f} -{k:.5f})">{NAME_GLYPHS}</g>
<text x="260" y="124" font-size="14" fill="#a3a3a3">{tagline}</text>
{info}
<line x1="700" y1="30" x2="700" y2="180" stroke="#262626"/>
<polygon points="{star(844, 44, 8)}" fill="#fff"/>
<text x="828" y="48" font-size="12" fill="#737373" text-anchor="end">total stars</text>
<text x="852" y="102" font-size="46" font-weight="700" fill="#fff" text-anchor="end">{stars:,}</text>
{side}
</g></svg>'''


if __name__ == "__main__":
    with open("assets/hero.svg", "w") as f:
        f.write(build())
