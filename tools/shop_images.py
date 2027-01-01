#!/usr/bin/env python3
"""Card and hero images for the Etsy shop.

For each product family the generator looks at every image of every active
edition (saved under assets/shop/<listing slug>/), scores how colorful each one
is, and uses the most colorful real image when it is colorful enough.
Otherwise it builds a presentation image from the family's real Etsy images:
a fanned stack of two or three pages on a tinted, textured background in the
category color, with a drop shadow and the product name set in type.

Generated images are cached in assets/shop/families/<family>-<hash>.webp, so
the hourly sync only renders when the sources, title or colors change.
An override in tools/shop_families.json ("images": {family: {...}}) wins:
  {"generated": true}                      always build a presentation image
  {"generated": false}                     always use the most colorful real image
  {"etsy_id": "4652...", "index": 2}       use image #2 of that listing
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "shop" / "families"
VERSION = 3

# Soft boutique palette per category: background, deeper tone, ink.
PALETTE = {
    "party-mystery-games": ("#efe3dc", "#7a3b3b", "#4a2222"),
    "wedding": ("#f3e7ea", "#8a5566", "#4f2f3a"),
    "kids-family": ("#f6ecd6", "#b07a2a", "#5a3d12"),
    "coloring-books": ("#e6e9f3", "#4f5d95", "#2b3358"),
    "faith-devotional": ("#ece6f1", "#6b5586", "#3a2d4d"),
    "money-budget": ("#e1efe8", "#0a5a44", "#073f30"),
    "sewing-quilting": ("#e9e3f0", "#6a4c7d", "#3b2a47"),
    "templates-organizers": ("#e4ecef", "#3f6473", "#223a44"),
}
DEFAULT = ("#efeae0", "#0a5a44", "#17150f")

COLOR_MIN = 0.10  # share of clearly colored pixels needed to count as a color photo


def palette(category):
    return PALETTE.get(category, DEFAULT)


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def colorfulness(path):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((220, 220))
    px = list(im.convert("HSV").getdata())
    n = max(1, len(px))
    colorful = sum(1 for h, s, v in px if s > 60 and v > 40) / n
    mean_sat = sum(p[1] for p in px) / n / 255
    return round(colorful, 4), round(mean_sat, 4)


def _digest(parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:10]


def choose(family_key, members, image_file, override=None):
    """Return (kind, payload). kind is 'real' or 'generated'.
    members: list of (product, [local image paths])."""
    candidates = []
    for p, paths in members:
        for i, path in enumerate(paths):
            if Path(path).exists():
                c, s = colorfulness(path)
                candidates.append((c, s, -i, p, i, path))
    if not candidates:
        return None
    override = override or {}
    if override.get("etsy_id"):
        for c in candidates:
            if c[3]["etsy_id"] == str(override["etsy_id"]) and c[4] == int(override.get("index", 1)) - 1:
                return "real", c
    best = max(candidates, key=lambda c: (c[0], c[1]))
    # Prefer an edition's main (first) listing image when it is already a
    # color image, so cards show the listing cover rather than an inner slide.
    mains = [c for c in candidates if c[4] == 0 and c[0] >= COLOR_MIN]
    if mains and best[4] != 0:
        best = max(mains, key=lambda c: (c[0], c[1]))
    if override.get("generated") is True:
        return "generated", candidates
    if override.get("generated") is False:
        return "real", best
    if best[0] >= COLOR_MIN:
        return "real", best
    return "generated", candidates


def _font(path, size, weight=None):
    from PIL import ImageFont
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight] if "Inter" in path else [36, weight])
        except Exception:
            pass
    return f


SERIF = "/usr/share/fonts/truetype/sand-box/google/Newsreader/Newsreader-VariableFont_opsz,wght.ttf"
SANS = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"


def _wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render(target, title, category, sources, eyebrow=""):
    """Fanned pages on a tinted textured background with the title in type."""
    from PIL import Image, ImageDraw, ImageFilter, ImageOps
    W, H = 1200, 960
    bg, deep, ink = (_hex(c) for c in palette(category))
    canvas = Image.new("RGB", (W, H), bg)
    # Soft vertical gradient.
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(255 * (y / H) * 0.35))
    tint = Image.new("RGB", (W, H), deep)
    canvas = Image.composite(tint, canvas, grad.resize((W, H)))
    # Paper texture.
    noise = Image.effect_noise((W, H), 28).convert("L")
    canvas = Image.blend(canvas, ImageOps.colorize(noise, (0, 0, 0), (255, 255, 255)), 0.06)
    # Decorative circle.
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.ellipse((W - 520, -260, W + 180, 440), fill=deep + (26,))
    dd.ellipse((-220, H - 380, 300, H + 160), fill=deep + (20,))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), deco)

    pages = []
    for src in sources[:3]:
        pages.append(Image.open(src).convert("RGB"))
    n = max(1, len(pages))
    area_top, area_bottom = 56, 700
    ph = area_bottom - area_top
    angles = {1: [0], 2: [-6, 6], 3: [-8, 0, 8]}[n]
    laid = []
    for im in pages:
        r = ph / im.height
        im = im.resize((max(1, int(im.width * r)), ph), Image.LANCZOS)
        laid.append(im)
    if n == 1:
        offsets = [0]
    elif n == 2:
        offsets = [-0.36, 0.36]
    else:
        offsets = [-0.62, 0.62, 0]
    avail = W - 80
    widest = max(im.width for im in laid)
    span = widest * (1 + 2 * max(abs(o) for o in offsets))
    if span > avail:
        scale = avail / span
        laid = [im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS) for im in laid]
        widest = max(im.width for im in laid)
    order = [0, 1, 2][:n] if n < 3 else [0, 1, 2]
    for idx in order:
        im = laid[idx]
        framed = ImageOps.expand(im, border=12, fill="white")
        framed = ImageOps.expand(framed, border=1, fill=(206, 200, 188))
        card = framed.convert("RGBA")
        rot = card.rotate(angles[idx], resample=Image.BICUBIC, expand=True)
        shadow = Image.new("RGBA", rot.size, (0, 0, 0, 0))
        shadow.paste((30, 24, 16, 125), (0, 0), rot.split()[3])
        shadow = shadow.filter(ImageFilter.GaussianBlur(20))
        cx = int(W / 2 + offsets[idx] * widest - rot.width / 2)
        cy = int(area_top + (ph - rot.height) / 2 + (26 if idx != n - 1 or n == 1 else 0))
        if n == 1:
            cy = int(area_top + (ph - rot.height) / 2)
        canvas.alpha_composite(shadow, (cx + 4, cy + 18))
        canvas.alpha_composite(rot, (cx, cy))

    # Title band.
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle((0, 724, W, H), fill=(255, 253, 250, 236))
    bd.rectangle((0, 724, W, 728), fill=deep + (255,))
    canvas = Image.alpha_composite(canvas, band)
    draw = ImageDraw.Draw(canvas)
    size = 74
    while True:
        font = _font(SERIF, size, 560)
        lines = _wrap(draw, title, font, W - 140)
        if len(lines) <= 2 or size <= 46:
            break
        size -= 4
    y = 724 + (H - 724 - len(lines) * int(size * 1.08)) // 2 + 4
    for line in lines[:3]:
        w = draw.textlength(line, font=font)
        draw.text(((W - w) / 2, y), line, font=font, fill=ink)
        y += int(size * 1.08)
    out = canvas.convert("RGB")
    buf = io.BytesIO()
    out.save(buf, "WEBP", quality=82, method=5)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(buf.getvalue())
    jpg = io.BytesIO()
    out.save(jpg, "JPEG", quality=80, optimize=True)
    target.with_suffix(".jpg").write_bytes(jpg.getvalue())


def _thumb(path):
    from PIL import Image
    im = Image.open(path).convert("L")
    im = im.resize((24, 24))
    return list(im.getdata())


def _similar(a, b):
    ta, tb = _thumb(a), _thumb(b)
    diff = sum(abs(x - y) for x, y in zip(ta, tb)) / len(ta)
    return diff < 3.0


def pick_sources(candidates):
    """Pick up to three distinct-looking source images, preferring later images
    (often the inside pages) and different listings."""
    seen, chosen = set(), []
    by_listing = {}
    for c in candidates:
        by_listing.setdefault(c[3]["etsy_id"], []).append(c)
    # Round-robin across listings, later images first.
    pools = [sorted(v, key=lambda c: -c[4]) for v in by_listing.values()]
    while len(chosen) < 3 and any(pools):
        for pool in pools:
            while pool:
                c = pool.pop(0)
                if any(_similar(c[5], o[5]) for o in chosen):
                    continue
                chosen.append(c)
                break
            if len(chosen) >= 3:
                break
    return chosen


def Image_bytes(path):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((64, 64))
    return im.tobytes()
