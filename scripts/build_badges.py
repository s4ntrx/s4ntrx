"""Builds assets/rank.svg (committers.top rank, read live) and assets/support.svg. Run: python scripts/build_badges.py [username]"""
import re, urllib.request
from build_hero import USER

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
GITHUB = "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"
SEED_RANK = 63


def live_rank():
    try:
        svg = urllib.request.urlopen(urllib.request.Request(f"https://user-badge.committers.top/kenya/{USER}.svg", headers={"User-Agent": "badge-build"}), timeout=20).read().decode()
        return int(re.search(r"#(\d{1,6})\s*\(", svg).group(1))
    except Exception as err:
        print("committers.top fetch failed, using last known rank:", err)
        return SEED_RANK


def rank_badge(rank):
    left, right = "committers.top rank", f"Kenya #{rank} (public commits)"
    lw, rw = round(40 + len(left) * 7.4), round(26 + len(right) * 7.4)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lw + rw} 32" width="{lw + rw}" height="32" role="img" aria-label="{left}: {right}">
<clipPath id="r"><rect width="{lw + rw}" height="32" rx="6"/></clipPath>
<g clip-path="url(#r)"><rect width="{lw}" height="32" fill="#0a0a0a"/><rect x="{lw}" width="{rw}" height="32" fill="#e5e5e5"/></g>
<rect x=".5" y=".5" width="{lw + rw - 1}" height="31" rx="6" fill="none" stroke="#3a3a3a"/>
<svg x="12" y="9" width="14" height="14" viewBox="0 0 24 24"><path fill="#fff" d="{GITHUB}"/></svg>
<g font-family="{MONO}" font-size="12"><text x="34" y="20.5" fill="#e5e5e5">{left}</text>
<text x="{lw + 13}" y="20.5" fill="#000" font-weight="700">{right}</text></g></svg>'''


def support_badge():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 248 44" width="248" height="44" role="img" aria-label="Support my work via Paystack">
<polygon points="9,.5 247.5,.5 247.5,35 238,43.5 .5,43.5 .5,9" fill="#fff" stroke="#fff"/>
<g fill="#000"><polygon points="16,13 36,13 34,17.5 14,17.5"/><polygon points="14,20 34,20 32,24.5 12,24.5"/><polygon points="12,27 32,27 30,31.5 10,31.5"/></g>
<g font-family="{MONO}"><text x="50" y="21" font-size="14" font-weight="700" letter-spacing="1" fill="#000">SUPPORT MY WORK</text>
<text x="50" y="35" font-size="10" letter-spacing="2" fill="#525252">VIA PAYSTACK</text></g></svg>'''


if __name__ == "__main__":
    open("assets/rank.svg", "w").write(rank_badge(live_rank()))
    open("assets/support.svg", "w").write(support_badge())
