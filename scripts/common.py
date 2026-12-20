import base64, io
from PIL import Image

_cache = {}


def sticker(name, x, y, h, rot=0):
    """Returns an <image> tag with the sticker PNG embedded, h px tall, rotated about its centre."""
    if (name, h) not in _cache:
        im = Image.open(f"assets/stickers/{name}.png").convert("RGBA")
        ratio = im.width / im.height
        buf = io.BytesIO()
        im.resize((round(h * 2 * ratio), h * 2), Image.LANCZOS).save(buf, "PNG", optimize=True)
        _cache[(name, h)] = (base64.b64encode(buf.getvalue()).decode(), ratio)
    b64, ratio = _cache[(name, h)]
    w = h * ratio
    return (f'<image href="data:image/png;base64,{b64}" x="{x}" y="{y}" width="{w:.0f}" height="{h}" '
            f'transform="rotate({rot} {x + w / 2:.0f} {y + h / 2:.0f})"/>')
