#!/usr/bin/env python3
"""Genera una radiografía de tórax ficticia para las demos. No es un estudio real."""
from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent / "fixtures" / "rx_torax_demo.png"


def main() -> None:
    random.seed(11)
    w, h = 900, 1080
    img = Image.new("L", (w, h), 8)
    draw = ImageDraw.Draw(img)
    draw.ellipse((90, 70, 810, 1020), fill=36)
    draw.ellipse((150, 180, 430, 860), fill=22)
    draw.ellipse((470, 180, 750, 860), fill=22)
    for i, y in enumerate(range(230, 820, 38)):
        shade = 48 + (i % 2) * 8
        draw.arc((145, y - 18, 435, y + 28), 200, 340, fill=shade, width=3)
        draw.arc((465, y - 18, 755, y + 28), 200, 340, fill=shade, width=3)
    draw.arc((170, 150, 430, 230), 200, 350, fill=92, width=7)
    draw.arc((470, 150, 730, 230), 190, 340, fill=92, width=7)
    draw.polygon([(410, 200), (490, 200), (510, 860), (390, 860)], fill=58)
    draw.ellipse((400, 470, 620, 820), fill=86)
    draw.ellipse((430, 500, 600, 790), fill=96)
    draw.pieslice((150, 760, 430, 980), 200, 340, fill=70)
    draw.pieslice((470, 760, 750, 980), 200, 340, fill=70)
    overlay = Image.new("L", (w, h), 0)
    ImageDraw.Draw(overlay).ellipse((190, 680, 400, 860), fill=55)
    overlay = overlay.filter(ImageFilter.GaussianBlur(18))
    img = Image.blend(img, Image.composite(Image.new("L", (w, h), 70), img, overlay), 0.35)
    px = img.load()
    for y in range(h):
        for x in range(w):
            v = px[x, y]
            if v > 10:
                px[x, y] = max(0, min(255, v + random.randint(-7, 7)))
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    img = ImageEnhance.Contrast(img).enhance(1.18)
    rgb = Image.merge("RGB", (img, img, img))
    canvas = ImageDraw.Draw(rgb)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    canvas.text((24, 18), "DEMO  PACIENTE FICTICIO", fill=(210, 210, 210), font=font)
    canvas.text((820, 18), "R", fill=(230, 230, 230), font=font)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rgb.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
