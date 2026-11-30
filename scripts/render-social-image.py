#!/usr/bin/env python3
"""Refresh og.png, icons, and site.webmanifest from the brand in index.html.

Dev-only. The published site is static and does not run this script.
Requires Pillow: python3 -m pip install pillow
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"

PAPER = (243, 238, 228)
INK = (20, 48, 40)
MUTED = (78, 73, 63)
CARD = (228, 223, 212)

SANS = "/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
LATIN_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_TH = "/usr/share/fonts/truetype/noto/NotoSerifThai-Bold.ttf"


def brand_from_html() -> str:
    text = HTML.read_text(encoding="utf-8")
    match = re.search(r'<meta\s+name="brand"\s+content="([^"]+)"', text)
    if not match:
        sys.exit("Could not find <meta name=\"brand\"> in index.html")
    name = match.group(1).strip()
    if not name:
        sys.exit("Brand name is empty")
    return name


def load_font(path: str, size: int):
    from PIL import ImageFont

    return ImageFont.truetype(path, size)


def rounded(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def is_thai(char: str) -> bool:
    return "\u0e00" <= char <= "\u0e7f"


def split_runs(text: str):
    runs = []
    current = ""
    thai = None
    for char in text:
        flag = is_thai(char)
        if thai is None or flag == thai:
            current += char
            thai = flag
        else:
            runs.append((current, thai))
            current = char
            thai = flag
    if current:
        runs.append((current, bool(thai)))
    return runs


def run_width(text: str, latin_font, thai_font) -> float:
    width = 0
    for run, thai in split_runs(text):
        font = thai_font if thai else latin_font
        width += font.getlength(run)
    return width


def draw_mixed(draw, xy, text, latin_font, thai_font, fill, align="left"):
    """Noto Thai builds on this machine have no Latin or digits, so runs are split."""
    x, y = xy
    if align == "center":
        x -= run_width(text, latin_font, thai_font) / 2
    for run, thai in split_runs(text):
        font = thai_font if thai else latin_font
        draw.text((x, y), run, font=font, fill=fill)
        x += font.getlength(run)


def draw_tracked(draw, xy, text, font, fill, tracking=3):
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=font, fill=fill)
        x += font.getlength(char) + tracking


def draw_gum(draw, cx, cy, scale=1.0):
    w, h = 210 * scale, 96 * scale
    x0, y0 = cx - w / 2, cy - h / 2
    rounded(draw, (x0, y0, x0 + w, y0 + h), 22 * scale, PAPER)
    draw.line((cx, y0 + 16 * scale, cx, y0 + h - 16 * scale), fill=INK + (90,), width=max(1, int(2 * scale)))


def render_og(brand: str) -> None:
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (1200, 630), PAPER)
    draw = ImageDraw.Draw(image, "RGBA")
    rounded(draw, (760, 56, 1144, 574), 36, INK)

    draw_tracked(draw, (72, 78), "COMING SOON", load_font(LATIN_BOLD, 20), INK, tracking=3)
    draw.text((72, 148), brand, font=load_font(SERIF, 108), fill=INK)
    draw.text((72, 278), "หมากฝรั่งฟังก์ชันที่พกได้", font=load_font(SERIF_TH, 40), fill=INK)
    draw.line((72, 352, 520, 352), fill=(224, 214, 198), width=2)

    latin_bold = load_font(LATIN_BOLD, 32)
    latin = load_font(LATIN, 22)
    thai_bold = load_font(SANS_BOLD, 32)
    thai = load_font(SANS, 22)
    facts = [("40 มก.", "คาเฟอีน"), ("60 มก.", "แอล-ธีอะนีน"), ("บี 6 / บี 12", "วิตามิน")]
    x = 72
    for amount, caption in facts:
        draw_mixed(draw, (x, 384), amount, latin_bold, thai_bold, INK)
        draw_mixed(draw, (x, 432), caption, latin, thai, MUTED)
        x += 200

    draw_mixed(draw, (72, 530), "อยู่ระหว่างพัฒนา   ยังไม่เปิดจำหน่าย", latin, thai, MUTED)

    draw_gum(draw, 952, 220, 1.15)
    brand_font = load_font(SERIF, 42)
    brand_w = brand_font.getlength(brand)
    draw.text((952 - brand_w / 2, 330), brand, font=brand_font, fill=PAPER)
    card_latin = load_font(LATIN, 22)
    for offset, line in ((400, "40 mg caffeine"), (436, "60 mg L-theanine")):
        line_w = card_latin.getlength(line)
        draw.text((952 - line_w / 2, offset), line, font=card_latin, fill=CARD)

    image.save(ROOT / "og.png", optimize=True)


def render_icon(size: int, path: Path) -> None:
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (size, size), INK)
    draw = ImageDraw.Draw(image, "RGBA")
    radius = size * 0.08
    # Gum piece centered. No wordmark, so a rename does not require new icons.
    w, h = size * 0.56, size * 0.28
    x0 = (size - w) / 2
    y0 = (size - h) / 2
    rounded(draw, (x0, y0, x0 + w, y0 + h), radius, PAPER)
    draw.line((size / 2, y0 + h * 0.18, size / 2, y0 + h * 0.82), fill=INK + (110,), width=max(1, size // 32))
    image.save(path, optimize=True)


def write_manifest(brand: str) -> None:
    # Generated so the installed name matches <meta name="brand">.
    data = {
        "name": brand,
        "short_name": brand,
        "lang": "th",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#F3EEE4",
        "theme_color": "#F3EEE4",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        ],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    brand = brand_from_html()
    render_og(brand)
    render_icon(32, ROOT / "favicon-32.png")
    render_icon(180, ROOT / "apple-touch-icon.png")
    render_icon(192, ROOT / "icon-192.png")
    render_icon(512, ROOT / "icon-512.png")
    write_manifest(brand)
    print(f"Rendered assets for {brand}")


if __name__ == "__main__":
    main()
