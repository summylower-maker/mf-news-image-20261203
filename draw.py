#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news summary image.

Produces entry.png (1024x1024): a newspaper-style front page. The masthead
names the day, the lead story is the Russian strikes on Ukraine (German
embassy damaged), and ten compact panels below cover NATO, Nvidia, Kim Jong
Un's Beijing visit, the West Bank demolitions, Warren Buffett's death, the
Riyadh missile debris, the 2 degree warming milestone, US aid for Syria,
the UK smart-glasses ban and the Assad aide's arrest, with Oxford's Word of
the Year in the footer. Everything is drawn with Pillow primitives; the
picture is fully deterministic.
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


def icon_thumb(icon, size=54):
    """Render a 92px pictogram onto a small transparent thumbnail."""
    tile = Image.new("RGBA", (124, 124), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    icon(td, 16, 16, s=92)
    return tile.resize((size, size), Image.LANCZOS)


def briefcase(draw, x, y, s=92):
    """A white briefcase, for the Buffett panel."""
    draw.line([(x + 34, y + 34), (x + 34, y + 18)], fill=WHITE, width=5)
    draw.line([(x + s - 34, y + 34), (x + s - 34, y + 18)], fill=WHITE, width=5)
    draw.line([(x + 34, y + 18), (x + s - 34, y + 18)], fill=WHITE, width=5)
    draw.rectangle([x + 8, y + 34, x + s - 8, y + s - 8], fill=WHITE)
    draw.rectangle([x + 40, y + 48, x + s - 40, y + 60], fill=INK)


def tower(draw, x, y, s=92):
    """A tower with falling debris, for the Riyadh panel."""
    draw.rectangle([x + 36, y + 10, x + 56, y + s - 6], fill=WHITE)
    draw.line([(x + 46, y + 10), (x + 46, y - 2)], fill=WHITE, width=4)
    for wy in range(20, 78, 14):
        draw.rectangle([x + 42, y + wy, x + 50, y + wy + 6], fill=(122, 63, 25))
    for dx, dy, r in [(14, 60, 5), (74, 44, 6), (70, 72, 4)]:
        draw.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=WHITE)


def thermometer(draw, x, y, s=92):
    """A thermometer, for the warming panel."""
    draw.rectangle([x + 38, y + 8, x + 54, y + 66], fill=WHITE)
    draw.ellipse([x + 28, y + 58, x + 64, y + 90], fill=WHITE)
    draw.rectangle([x + 43, y + 30, x + 49, y + 66], fill=(178, 74, 28))
    draw.ellipse([x + 36, y + 64, x + 56, y + 84], fill=(178, 74, 28))


def aid_box(draw, x, y, s=92):
    """An aid crate with a cross, for the Syria panel."""
    draw.rectangle([x + 10, y + 26, x + s - 10, y + s - 8], fill=WHITE)
    draw.rectangle([x + 10, y + 26, x + s - 10, y + 40], fill=(58, 90, 58))
    draw.rectangle([x + 40, y + 52, x + 52, y + 76], fill=(58, 90, 58))
    draw.rectangle([x + 34, y + 58, x + 58, y + 70], fill=(58, 90, 58))


def glasses(draw, x, y, s=92):
    """Smart glasses under a ban mark, for the UK panel."""
    draw.ellipse([x + 6, y + 34, x + 40, y + 62], outline=WHITE, width=5)
    draw.ellipse([x + 52, y + 34, x + 86, y + 62], outline=WHITE, width=5)
    draw.line([(x + 40, y + 46), (x + 52, y + 46)], fill=WHITE, width=5)
    draw.line([(x + 6, y + 42), (x - 2, y + 30)], fill=WHITE, width=5)
    draw.line([(x + 86, y + 42), (x + 94, y + 30)], fill=WHITE, width=5)
    draw.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=(220, 60, 50), width=6)
    draw.line([(x + 12, y + 80), (x + 80, y + 12)], fill=(220, 60, 50), width=6)


def handcuffs(draw, x, y, s=92):
    """Handcuffs, for the arrest panel."""
    draw.ellipse([x + 6, y + 30, x + 42, y + 66], outline=WHITE, width=7)
    draw.ellipse([x + 50, y + 30, x + 86, y + 66], outline=WHITE, width=7)
    draw.line([(x + 42, y + 48), (x + 50, y + 48)], fill=WHITE, width=6)
    draw.ellipse([x + 12, y + 36, x + 36, y + 60], outline=WHITE, width=3)
    draw.ellipse([x + 56, y + 36, x + 80, y + 60], outline=WHITE, width=3)


def compact_panel(img, draw, box, bg, icon, headline, label):
    """A 96px-tall story row: small pictogram, bold headline, one-line label."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    draw.rectangle(box, outline=INK, width=2)
    thumb = icon_thumb(icon)
    img.paste(thumb, (x0 + 14, y0 + 21), thumb)
    tx = x0 + 82
    tw = x1 - tx - 14
    head = wrap_text(draw, headline, font(23, bold=True), tw)
    y = draw_lines(draw, head, tx, y0 + 14, font(23, bold=True), WHITE, spacing=2)
    lab = wrap_text(draw, label, font(16), tw)
    draw_lines(draw, lab, tx, y + 6, font(16), MUTED, spacing=3)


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
    lead = (MARGIN, 152, W - MARGIN, 452)
    night_sky(draw, lead)
    draw.rectangle(lead, outline=INK, width=2)
    skyline(draw, lead[3], lead[0], lead[2])
    smoke(draw, 220, 320, 160)
    smoke(draw, 880, 320, 170)
    burst(draw, 690, 272)
    german_flag(draw, 120, 282)
    draw.text((120, 320), "GERMAN EMBASSY", font=font(20, bold=True), fill=WHITE)
    draw.rectangle([lead[0], 344, lead[2], 452], fill=(10, 14, 24))
    draw.text((MARGIN + 16, 352), "RUSSIAN STRIKES KILL AT LEAST 24",
              font=font(44, bold=True), fill=WHITE)
    draw.text((MARGIN + 16, 404),
              "German embassy in Kyiv damaged in overnight attacks",
              font=font(25), fill=MUTED)

    # Ten more stories in a 5x2 grid of compact panels.
    rows = [466, 572, 678, 784, 890]
    panels = [
        ((31, 58, 95), compass_star, "NATO SPLIT OVER MISSILE DEFENCE",
         "Divided over downing Russian missiles"),
        ((16, 20, 24), chip_icon, "HUANG ON THE HILL",
         "Nvidia chief quizzed on diverted chips"),
        ((140, 29, 24), skyline_flag, "KIM WARMLY WELCOMED IN BEIJING",
         "Visit amid Russia and Trump tensions"),
        ((150, 110, 38), bulldozer, "ISRAEL DEMOLISHES SIX OUTPOSTS",
         "Rare crackdown on settler outposts"),
        ((43, 72, 101), briefcase, "WARREN BUFFETT DIES AT 96",
         "Berkshire era ends after six decades"),
        ((122, 63, 25), tower, "HOUTHI MISSILE DEBRIS HITS RIYADH",
         "Tower hit by debris; four people hurt"),
        ((178, 74, 28), thermometer, "WORLD PASSES 2°C IN NOVEMBER",
         "First time above pre-industrial levels"),
        ((58, 90, 58), aid_box, "US CLEARS SYRIA FOR MILITARY AID",
         "Damascus welcomes the decision"),
        ((88, 62, 110), glasses, "UK BANS SMART GLASSES",
         "Parliament acts over privacy concerns"),
        ((74, 74, 78), handcuffs, "ASSAD AIDE HELD OVER GAS ATTACK",
         "Arrested in Lebanon over 2013 attack"),
    ]
    for i, (bg, icon, headline, label) in enumerate(panels):
        col = i % 2
        row = i // 2
        x0 = MARGIN if col == 0 else 525
        x1 = 499 if col == 0 else W - MARGIN
        compact_panel(img, draw, (x0, rows[row], x1, rows[row] + 96),
                      bg, icon, headline, label)

    # Footer: Oxford's Word of the Year.
    draw.text((MARGIN, 996), "Oxford's Word of the Year: 'Slopaganda'",
              font=font(18), fill=INK)

    img.save(OUT, format="PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"wrote {path} ({path.stat().st_size} bytes)")
