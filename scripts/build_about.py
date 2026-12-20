"""Builds assets/about.svg and assets/badges/*.svg from GitHub profile data. Run: python scripts/build_about.py [username]"""
import hashlib, os, sys
from build_hero import api, total_stars, USER
from common import sticker

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
ICONS = {
    "x": "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z",
    "mail": "m15.24 8.998 3.656-3.073v15.81H2.482C1.11 21.735 0 20.609 0 19.223V6.944l7.58 6.38a2.186 2.186 0 0 0 2.871-.042l4.792-4.284h-.003zm-5.456 3.538 1.809-1.616a2.438 2.438 0 0 1-1.178-.533L.905 2.395A.552.552 0 0 0 0 2.826v2.811l8.226 6.923a1.186 1.186 0 0 0 1.558-.024zM23.871 2.463a.551.551 0 0 0-.776-.068l-3.199 2.688v16.653h1.623c1.371 0 2.481-1.127 2.481-2.513V2.824a.551.551 0 0 0-.129-.36z",
    "pin": "M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z",
    "clock": "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 5v4.6l3.2 1.9-.8 1.3L11 12.4V7z",
}


def about(u, stars):
    rows = [
        ("(HEAD -> main)", f"Based in {u['location']}, working in UTC+3", "now"),
        ("", f"{u['public_repos']} public repositories and {stars:,} stars on GitHub", "github"),
        ("", "Reach me by email or on X, links below", "contact"),
    ]
    out = ""
    for i, (ref, msg, tag) in enumerate(rows):
        y = 98 + i * 34
        out += f'<circle cx="40" cy="{y - 5}" r="4" fill="#fff"/>'
        if i < len(rows) - 1:
            out += f'<line x1="40" y1="{y - 1}" x2="40" y2="{y + 25}" stroke="#333"/>'
        out += f'<text x="62" y="{y}" font-size="13" fill="#737373">{hashlib.sha1(msg.encode()).hexdigest()[:7]}</text>'
        x = 132
        if ref:
            out += f'<text x="{x}" y="{y}" font-size="13" font-weight="700" fill="#fff">{ref}</text>'
            x += 122
        out += f'<text x="{x}" y="{y}" font-size="13" fill="#e5e5e5">{msg}</text>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 190" width="880" height="190" role="img" aria-label="About {USER}">
<rect x=".5" y=".5" width="879" height="189" rx="8" fill="#000" stroke="#262626"/>
<g font-family="{MONO}"><text x="28" y="38" font-size="15" font-weight="700" fill="#fff">About</text>
<text x="80" y="38" font-size="12" fill="#737373">git log --graph --oneline --decorate</text>
<line x1="28" y1="56" x2="852" y2="56" stroke="#262626"/>{out}</g>{sticker("brain", 690, 40, 136, -5)}</svg>'''


def badge(icon, label):
    w = round(46 + len(label) * 7.3)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 32" width="{w}" height="32" role="img" aria-label="{label}">
<rect x=".5" y=".5" width="{w - 1}" height="31" rx="6" fill="#0a0a0a" stroke="#333"/>
<svg x="12" y="9" width="14" height="14" viewBox="0 0 24 24"><path fill="#fff" d="{ICONS[icon]}"/></svg>
<text x="36" y="20.5" font-family="{MONO}" font-size="12" fill="#e5e5e5">{label}</text></svg>'''


def build(u, stars):
    os.makedirs("assets/badges", exist_ok=True)
    open("assets/about.svg", "w").write(about(u, stars))
    items = {"location": ("pin", u["location"]), "timezone": ("clock", "EAT, UTC+3")}
    for name, (icon, label) in items.items():
        open(f"assets/badges/{name}.svg", "w").write(badge(icon, label))


if __name__ == "__main__":
    build(api(f"/users/{USER}"), total_stars())
