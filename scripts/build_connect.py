"""Builds assets/connect.svg, one card holding the title and all link badges. Run: python scripts/build_connect.py"""
import json
from common import sticker

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
ICONS = json.load(open("assets/icons.json"))
GLOBE = ('<g fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.2" ry="9.5"/>'
         '<line x1="2.5" y1="12" x2="21.5" y2="12"/><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="17" x2="20" y2="17"/></g>')
ROWS = [[("LINKEDIN", "linkedin"), ("INSTAGRAM", "instagram"), ("EMAIL", "protonmail"), ("GITHUB", "github")],
        [("PORTFOLIO", None), ("X", "x"), ("TRYHACKME", "tryhackme"), ("MEDIUM", "medium")]]


def badge(label, icon, x, y):
    w, h, c = 60 + len(label) * 9, 40, 9
    glyph = f'<path fill="#fff" d="{ICONS[icon]}"/>' if icon else GLOBE
    return (f'<g transform="translate({x} {y})"><polygon points="{c},.5 {w - .5},.5 {w - .5},{h - c} {w - c},{h - .5} .5,{h - .5} .5,{c}" fill="#0a0a0a" stroke="#3a3a3a"/>'
            f'<svg x="18" y="13" width="14" height="14" viewBox="0 0 24 24">{glyph}</svg>'
            f'<text x="42" y="25" font-size="12" font-weight="700" letter-spacing="1.5" fill="#fff">{label}</text></g>'), w


def card():
    body = ""
    for r, row in enumerate(ROWS):
        x = 200
        for label, icon in row:
            svg, w = badge(label, icon, x, 124 + r * 50)
            body += svg
            x += w + 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 232" width="880" height="232" role="img" aria-label="Let’s connect: LinkedIn, Instagram, Email, GitHub, Portfolio, X, TryHackMe, Medium">
<rect x=".5" y=".5" width="879" height="231" rx="8" fill="#000" stroke="#262626"/>
<g font-family="{MONO}"><text x="200" y="52" font-size="24" font-weight="700" fill="#fff">Let’s connect</text>
<text x="200" y="78" font-size="13" fill="#a3a3a3">Ready to build and defend the future together?</text>
<text x="200" y="96" font-size="13" fill="#a3a3a3">Let’s connect and create something amazing.</text>{body}</g>
{sticker("tux", 28, 30, 172, -4)}</svg>'''


if __name__ == "__main__":
    open("assets/connect.svg", "w").write(card())
