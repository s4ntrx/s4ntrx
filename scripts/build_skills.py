"""Builds assets/languages.svg and assets/tools.svg from skills.json. Run: python scripts/build_skills.py"""
import json
from common import sticker

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
CHAR, ROW_W, PAD = 7.3, 824, 28
icons = json.load(open("assets/icons.json"))
cfg = json.load(open("skills.json"))


def pill(x, y, item):
    label, share = item["name"], item.get("share", "")
    icon = icons.get(item.get("icon", ""))
    text_x = 36 if icon else 14
    w = round(text_x + (len(label) + (len(share) + 1 if share else 0)) * CHAR + 14)
    out = f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="31" rx="6" fill="#0a0a0a" stroke="#333"/>'
    if icon:
        out += f'<svg x="{x + 12}" y="{y + 9}" width="14" height="14" viewBox="0 0 24 24"><path fill="#fff" d="{icon}"/></svg>'
    out += f'<text x="{x + text_x}" y="{y + 20.5}" font-size="12" fill="#e5e5e5">{label}'
    if share:
        out += f'<tspan fill="#737373" dx="7">{share}</tspan>'
    return out + "</text>", w


def panel(title, sub, items, name, stick=None):
    x = y = 0
    body, rows = "", 1
    for item in items:
        _, w = pill(0, 0, item)
        if x + w > ROW_W:
            x, y, rows = 0, y + 42, rows + 1
        svg, _ = pill(PAD + x, 70 + y, item)
        body += svg
        x += w + 10
    h = 70 + rows * 42 + 8
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {h}" width="880" height="{h}" role="img" aria-label="{title}: {", ".join(i["name"] for i in items)}">
<rect x=".5" y=".5" width="879" height="{h - 1}" rx="8" fill="#000" stroke="#262626"/>
<g font-family="{MONO}"><text x="28" y="38" font-size="15" font-weight="700" fill="#fff">{title}</text>
<text x="{28 + len(title) * 9 + 12}" y="38" font-size="12" fill="#737373">{sub}</text>
<line x1="28" y1="56" x2="852" y2="56" stroke="#262626"/>{body}</g>{sticker(*stick) if stick else ""}</svg>'''
    open(f"assets/{name}.svg", "w").write(svg)


panel("Languages", "top languages by share", cfg["languages"], "languages", ("laptop", 756, 12, 100, 6))
panel("Security tools", "toolkit", cfg["tools"], "tools", ("kali", 560, 8, 106, -5))
