"""Generated brand assets shared by matplotlib and plotly: terminal window
background (chrome, scanlines, vignette) and the K55 tile."""
import base64
import io
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import palette as P

FONTS = Path(__file__).parent / "fonts"

# window geometry as fractions of the canvas (shared with the renderers)
WIN = dict(x0=0.018, y0=0.03, x1=0.982, y1=0.97, bar=0.058)


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _font(size, bold=False):
    return ImageFont.truetype(str(FONTS / f"JetBrainsMono-{'Bold' if bold else 'Regular'}.ttf"), size)


@lru_cache(maxsize=8)
def window(w: int = 2400, h: int = 1350, title: str = "") -> Image.Image:
    """Terminal window on a dark page: soft green halo, rounded frame, title bar
    with three dots and `krot55@portfolio: ~/<title>`, scanlines, vignette."""
    page = np.zeros((h, w, 3)) + np.array(_rgb(P.PAGE), float)
    yy, xx = np.mgrid[0:1:h * 1j, 0:1:w * 1j]
    halo = np.exp(-(((xx - .5) / .55) ** 2 + ((yy - .5) / .55) ** 2))
    page += halo[..., None] * (np.array(_rgb("#0f3a1f")) - page) * 0.55
    img = Image.fromarray(page.clip(0, 255).astype(np.uint8))

    X0, Y0, X1, Y1 = (int(WIN["x0"] * w), int(WIN["y0"] * h), int(WIN["x1"] * w), int(WIN["y1"] * h))
    r = int(h * 0.022)
    # outer glow around the window
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).rounded_rectangle([X0, Y0, X1, Y1], radius=r, outline=255, width=int(h * .006))
    glow = glow.filter(ImageFilter.GaussianBlur(h * 0.018))
    img = Image.composite(Image.new("RGB", (w, h), _rgb("#1fbf5a")), img,
                          glow.point(lambda v: int(v * 0.35)))

    # window body: surface + scanlines + vignette
    body = np.zeros((Y1 - Y0, X1 - X0, 3)) + np.array(_rgb(P.SURFACE), float)
    bh, bw = body.shape[:2]
    lines = (np.arange(bh) % max(3, h // 450)) == 0
    body[lines] = body[lines] * 0.4 + np.array(_rgb(P.SCANLINE)) * 0.6 + 2
    vy, vx = np.mgrid[0:1:bh * 1j, 0:1:bw * 1j]
    vig = 1 - 0.35 * (((vx - .5) * 1.4) ** 2 + ((vy - .5) * 1.6) ** 2)
    body *= vig.clip(.6, 1)[..., None]
    body_img = Image.fromarray(body.clip(0, 255).astype(np.uint8))
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=r, fill=255)
    img.paste(body_img, (X0, Y0), mask)

    d = ImageDraw.Draw(img)
    bar = int(WIN["bar"] * h)
    d.rounded_rectangle([X0, Y0, X1, Y0 + bar], radius=r, fill=_rgb(P.TITLEBAR))
    d.rectangle([X0, Y0 + bar - r, X1, Y0 + bar], fill=_rgb(P.TITLEBAR))
    d.line([X0, Y0 + bar, X1, Y0 + bar], fill=_rgb(P.GRID), width=max(1, h // 700))
    d.rounded_rectangle([X0, Y0, X1, Y1], radius=r, outline=_rgb(P.BORDER), width=max(2, h // 600))
    dr = int(bar * 0.2)
    for i, c in enumerate(P.WINDOW_DOTS):
        cx, cy = X0 + int(bar * 0.62) + i * int(dr * 3.1), Y0 + bar // 2
        d.ellipse([cx - dr, cy - dr, cx + dr, cy + dr], fill=_rgb(c))
    label = f"{P.USER}@{P.HOST}: ~/{title}" if title else f"{P.USER}@{P.HOST}: ~"
    d.text(((X0 + X1) / 2, Y0 + bar / 2), label, font=_font(int(bar * 0.36)),
           fill=_rgb(P.INK2), anchor="mm")
    return img


@lru_cache(maxsize=4)
def logo(size: int = 160) -> Image.Image:
    """K55 tile: neon-green prompt glyph on a dark rounded square with a green rim."""
    s = size
    tile = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * .22), fill=_rgb(P.TITLEBAR) + (255,),
                        outline=_rgb(P.NEON) + (255,), width=max(2, s // 26))
    d.text((s / 2, s / 2), ">K55", font=_font(int(s * .3), True), fill=_rgb(P.NEON) + (255,), anchor="mm")
    return tile


def to_data_uri(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
