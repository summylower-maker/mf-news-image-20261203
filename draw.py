#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news summary image.

Produces entry.png (1024x1024): a newspaper-style front page. The masthead
names the day, the top half is the lead story (Russian strikes on Ukraine,
German embassy damaged), and four smaller panels below cover NATO, Nvidia,
Kim Jong Un's Beijing visit and the West Bank demolitions. Everything is
drawn with Pillow primitives; the picture is fully deterministic.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W, H = 1024, 1024
MARGIN = 30
GUTTER = 14

PAPER = (246, 241, 231)
INK = (24, 24, 26)
RED = (178, 34, 28)
NIGHT_TOP = (22, 35, 61)
NIGHT_BOTTOM = (10, 15, 28)
SKYLINE = (8, 12, 22)
WINDOW = (245, 197, 66)
SMOKE = (148, 152, 165)
EMBER = (255, 176, 32)
FLAME = (255, 110, 26)
WHITE = (250, 250, 248)
MUTED = (214, 210, 198)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REGULAR, size)


def wrap_text(draw, text, fnt, max_width):
    """Split text into lines that fit max_width, word by word."""
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(draw, lines, x, y, fnt, color, spacing=6):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        y += fnt.size + spacing
    return y


def night_sky(draw, box):
    """Vertical gradient for the lead panel's night sky."""
    x0, y0, x1, y1 = box
    steps = y1 - y0
    for i in range(steps):
        t = i / max(1, steps - 1)
        r = int(NIGHT_TOP[0] + (NIGHT_BOTTOM[0] - NIGHT_TOP[0]) * t)
        g = int(NIGHT_TOP[1] + (NIGHT_BOTTOM[1] - NIGHT_TOP[1]) * t)
        b = int(NIGHT_TOP[2] + (NIGHT_BOTTOM[2] - NIGHT_TOP[2]) * t)
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=(r, g, b))


def skyline(draw, base_y, x0, x1):
    """Dark city silhouette with a few lit windows, deterministic pattern."""
    widths = [70, 46, 88, 58, 96, 64, 78, 52, 84, 60, 72, 48]
    heights = [150, 210, 130, 190, 240, 160, 200, 140, 225, 170, 195, 145]
    x = x0
    i = 0
    while x < x1 and i < len(widths):
        w = widths[i]
        top = base_y - heights[i]
        draw.rectangle([x, top, min(x + w, x1), base_y], fill=SKYLINE)
        for row in range(3, heights[i] - 12, 26):
            for col in range(10, w - 10, 20):
                if (i * 7 + row + col) % 5 == 0:
                    draw.rectangle(
                        [x + col, top + row, x + col + 7, top + row + 9],
                        fill=WINDOW,
                    )
        x += w + 4
        i += 1


def burst(draw, cx, cy):
    """Explosion flash: rays, rings and a bright core."""
    for ring, color, width in [(86, FLAME, 10), (62, EMBER, 12), (38, WHITE, 14)]:
        draw.ellipse(
            [cx - ring, cy - ring, cx + ring, cy + ring],
            outline=color,
            width=width,
        )
    for k in range(12):
        import math

        angle = math.pi * k / 6
        x2 = cx + int(118 * math.cos(angle))
        y2 = cy + int(118 * math.sin(angle))
        draw.line([(cx, cy), (x2, y2)], fill=EMBER, width=7)
    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=WHITE)


def smoke(draw, x, top, height):
    """A rising smoke column made of overlapping soft discs."""
    for j, (dx, dy, r) in enumerate([(0, 0, 26), (18, -34, 32), (-14, -66, 38),
                                     (10, -98, 44), (-6, -128, 40)]):
        draw.ellipse(
            [x + dx - r, top + dy - r, x + dx + r, top + dy + r],
            fill=SMOKE if j % 2 == 0 else (120, 124, 138),
        )


def german_flag(draw, x, y, w=54, h=34):
    draw.rectangle([x, y, x + w, y + h // 3], fill=(0, 0, 0))
    draw.rectangle([x, y + h // 3, x + w, y + 2 * h // 3], fill=(221, 0, 0))
    draw.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(255, 206, 0))
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)


def compass_star(draw, x, y, s=92):
    """Eight-point star for the NATO panel."""
    import math

    cx, cy, r = x + s // 2, y + s // 2, 44

    outer, inner = [], []
    for k in range(8):
        a = math.pi * k / 4 - math.pi / 2
        outer.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        a2 = a + math.pi / 8
        inner.append((cx + r * 0.38 * math.cos(a2), cy + r * 0.38 * math.sin(a2)))
    points = []
    for k in range(8):
        points.append(outer[k])
        points.append(inner[k])
    draw.polygon(points, fill=WHITE)
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(31, 58, 95))


def chip_icon(draw, x, y, s=92):
    """A green microchip with pins, for the Nvidia panel."""
    draw.rectangle([x, y, x + s, y + s], fill=(20, 90, 50), outline=(118, 185, 0), width=4)
    draw.rectangle([x + 22, y + 22, x + s - 22, y + s - 22], fill=(118, 185, 0))
    for k in range(4):
        px = x + 14 + k * 22
        draw.line([(px, y - 12), (px, y)], fill=(118, 185, 0), width=4)
        draw.line([(px, y + s), (px, y + s + 12)], fill=(118, 185, 0), width=4)
        py = y + 14 + k * 22
        draw.line([(x - 12, py), (x, py)], fill=(118, 185, 0), width=4)
        draw.line([(x + s, py), (x + s + 12, py)], fill=(118, 185, 0), width=4)


def skyline_flag(draw, x, y, s=92):
    """City towers under a red flag, for the Beijing panel."""
    draw.rectangle([x + 8, y + 44, x + 30, y + s], fill=WHITE)
    draw.rectangle([x + 36, y + 22, x + 58, y + s], fill=WHITE)
    draw.rectangle([x + 64, y + 52, x + 86, y + s], fill=WHITE)
    draw.rectangle([x + 36, y + 8, x + 40, y + 22], fill=WHITE)
    draw.line([(x + 38, y + 8), (x + 38, y - 16)], fill=WHITE, width=4)
    draw.polygon([(x + 38, y - 16), (x + 66, y - 8), (x + 38, y)], fill=(255, 222, 0))


def bulldozer(draw, x, y, s=92):
    """A dark bulldozer silhouette, for the West Bank panel."""
    draw.rectangle([x + 6, y + 52, x + 62, y + 78], fill=INK)
    draw.rectangle([x + 30, y + 26, x + 58, y + 54], fill=INK)
    draw.rectangle([x + 62, y + 58, x + 88, y + 80], fill=INK)
    draw.ellipse([x + 14, y + 74, x + 34, y + 92], fill=INK)
    draw.ellipse([x + 40, y + 74, x + 58, y + 92], fill=INK)
    draw.line([(x + 62, y + 80), (x + 88, y + 80)], fill=INK, width=5)


def story_panel(draw, box, bg, icon, headline, label):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    draw.rectangle(box, outline=INK, width=2)
    icon(draw, x0 + 26, y0 + 52)
    tx = x0 + 150
    tw = x1 - tx - 18
    head = wrap_text(draw, headline, font(30, bold=True), tw)
    y = draw_lines(draw, head, tx, y0 + 22, font(30, bold=True), WHITE, spacing=2)
    lab = wrap_text(draw, label, font(21), tw)
    draw_lines(draw, lab, tx, y + 8, font(21), MUTED, spacing=3)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead: kicker, the day in big type, red rule.
    draw.text((MARGIN, 30), "THE WORLD IN ONE DAY",
              font=font(28, bold=True), fill=RED)
    draw.text((MARGIN, 62), "THURSDAY 3 DECEMBER 2026",
              font=font(56, bold=True), fill=INK)
    draw.line([(MARGIN, 136), (W - MARGIN, 136)], fill=RED, width=5)

    # Lead story: night skyline under attack.
    lead = (MARGIN, 152, W - MARGIN, 566)
    night_sky(draw, lead)
    draw.rectangle(lead, outline=INK, width=2)
    skyline(draw, lead[3], lead[0], lead[2])
    smoke(draw, 220, 430, 160)
    smoke(draw, 880, 420, 170)
    burst(draw, 690, 300)
    german_flag(draw, 120, 470)
    draw.text((120, 512), "GERMAN EMBASSY", font=font(20, bold=True), fill=WHITE)
    draw.rectangle([lead[0], 566 - 108, lead[2], 566], fill=(10, 14, 24))
    draw.text((MARGIN + 16, 566 - 100), "RUSSIAN STRIKES KILL AT LEAST 24",
              font=font(44, bold=True), fill=WHITE)
    draw.text((MARGIN + 16, 566 - 48),
              "German embassy in Kyiv damaged in overnight attacks",
              font=font(25), fill=MUTED)

    # Four smaller stories in a 2x2 grid.
    top = 582
    ph = 196
    left = (MARGIN, top, 499, top + ph)
    right = (525, top, W - MARGIN, top + ph)
    bottom = top + ph + GUTTER
    story_panel(draw, left, (31, 58, 95), compass_star,
                "NATO SPLIT OVER MISSILE DEFENCE",
                "Ministers divided on shooting down Russian missiles first")
    story_panel(draw, right, (16, 20, 24), chip_icon,
                "HUANG ON THE HILL",
                "Nvidia chief quizzed on diverted AI chips; lawyer's account differs")
    story_panel(draw, (MARGIN, bottom, 499, bottom + ph), (140, 29, 24),
                skyline_flag, "KIM WARMLY WELCOMED IN BEIJING",
                "Visit amid tensions over Russia and Trump")
    story_panel(draw, (525, bottom, W - MARGIN, bottom + ph), (150, 110, 38),
                bulldozer, "ISRAEL DEMOLISHES SIX OUTPOSTS",
                "Troops clear settler outposts in a rare crackdown")

    img.save(OUT, format="PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"wrote {path} ({path.stat().st_size} bytes)")
