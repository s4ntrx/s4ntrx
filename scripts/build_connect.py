"""Builds the Let's connect card as seamless slices (assets/connect/*.svg): a title slice and ten badge cells,
so every badge can be its own working link. Run: python scripts/build_connect.py"""
import json, os
from common import sticker

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
ICONS = json.load(open("assets/icons.json"))
GLOBE = ('<g fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.2" ry="9.5"/>'
         '<line x1="2.5" y1="12" x2="21.5" y2="12"/><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="17" x2="20" y2="17"/></g>')
BARS = '<path fill="#fff" d="M5 4h15l-1.3 4H3.7zM3.7 10h15l-1.3 4H2.4zM2.4 16h15l-1.3 4H1.1z"/>'
# (file name, label, icon key, link)
GRID = [
    [("linkedin", "LINKEDIN", "linkedin", "https://www.linkedin.com/in/peter-kariuki-150546432"),
     ("instagram", "INSTAGRAM", "instagram", "https://www.instagram.com/_s4ntrx/"),
     ("email", "EMAIL", "protonmail", "mailto:sntxsec@proton.me"),
     ("github", "GITHUB", "github", "https://github.com/s4ntrx"),
     ("x", "X", "x", "https://x.com/_s4ntrx")],
    [("portfolio", "PORTFOLIO", None, "https://s4ntrx.github.io/Portifolio/"),
     ("tryhackme", "TRYHACKME", "tryhackme", "https://tryhackme.com/p/peterkariukiwanj"),
     ("medium", "MEDIUM", "medium", "https://s4ntrx.medium.com/"),
     ("spotify", "SPOTIFY", "spotify", "https://open.spotify.com/user/31g5xor2iamxxtxrhkrjfhkeenzi"),
     ("support", "SUPPORT", "bars", "https://paystack.shop/pay/bxg5kd2ghg")],
]
CW, RH, TOP_H, R = 176, 60, 124, 8


def frame(kind, w, h):
    """Border path for one slice of the card. kind: top, left, mid, right; last row also closes the bottom."""
    return {
        "top": f"M.5,{h} V{R + .5} A{R} {R} 0 0 1 {R + .5},.5 H{w - R - .5} A{R} {R} 0 0 1 {w - .5},{R + .5} V{h}",
        "left": f"M.5,0 V{h}", "right": f"M{w - .5},0 V{h}",
        "left_end": f"M.5,0 V{h - R - .5} A{R} {R} 0 0 0 {R + .5},{h - .5} H{w}",
        "right_end": f"M0,{h - .5} H{w - R - .5} A{R} {R} 0 0 0 {w - .5},{h - R - .5} V0",
        "mid": "", "mid_end": f"M0,{h - .5} H{w}",
    }[kind]


def wrap(w, h, label, body, path):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f'<rect width="{w}" height="{h}" fill="#000"/>{body}<path d="{path}" fill="none" stroke="#262626"/></svg>')


def top():
    body = (f'<g font-family="{MONO}"><text x="150" y="54" font-size="24" font-weight="700" fill="#fff">Let’s connect</text>'
            f'<text x="150" y="80" font-size="13" fill="#a3a3a3">Ready to build and defend the future together?</text>'
            f'<text x="150" y="98" font-size="13" fill="#a3a3a3">Let’s connect and create something amazing.</text></g>'
            f'{sticker("tux", 30, 10, 104, -4)}')
    return wrap(880, TOP_H, "Let’s connect", body, frame("top", 880, TOP_H))


def cell(row, col, label, icon, name):
    bw, bh, c = 60 + len(label) * 9, 40, 9
    x, y = (CW - bw) / 2, (RH - bh) / 2
    glyph = BARS if icon == "bars" else GLOBE if icon is None else f'<path fill="#fff" d="{ICONS[icon]}"/>'
    body = (f'<g transform="translate({x:g} {y:g})"><polygon points="{c},.5 {bw - .5},.5 {bw - .5},{bh - c} {bw - c},{bh - .5} .5,{bh - .5} .5,{c}" fill="#0a0a0a" stroke="#3a3a3a"/>'
            f'<svg x="18" y="13" width="14" height="14" viewBox="0 0 24 24">{glyph}</svg>'
            f'<text x="42" y="25" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.5" fill="#fff">{label}</text></g>')
    last = row == len(GRID) - 1
    kind = ("left" if col == 0 else "right" if col == len(GRID[0]) - 1 else "mid") + ("_end" if last else "")
    return wrap(CW, RH, label.title(), body, frame(kind, CW, RH))


if __name__ == "__main__":
    os.makedirs("assets/connect", exist_ok=True)
    open("assets/connect/top.svg", "w").write(top())
    for r, row in enumerate(GRID):
        for c, (name, label, icon, _) in enumerate(row):
            open(f"assets/connect/{name}.svg", "w").write(cell(r, c, label, icon, name))
