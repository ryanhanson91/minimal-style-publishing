#!/usr/bin/env python3
"""Draws the PNG/ICO favicons (same shape as favicon.svg). Needs Pillow."""
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def icon(px):
    s = px * 8
    im = Image.new("RGB", (s, s), (17, 17, 17))
    d = ImageDraw.Draw(im)
    k = s / 64
    pts = [(14, 48), (14, 16), (20, 16), (32, 33), (44, 16), (50, 16), (50, 48), (44, 48), (44, 27), (32, 44), (20, 27), (20, 48)]
    d.polygon([(x * k, y * k) for x, y in pts], fill=(255, 255, 255))
    d.rectangle([14 * k, 52 * k, 50 * k, 55 * k], fill=(10, 92, 70))
    return im.resize((px, px), Image.LANCZOS)

icon(180).save(os.path.join(ROOT, "apple-touch-icon.png"))
icon(48).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
