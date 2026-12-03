#!/usr/bin/env python3
"""Draw the front page for Thursday 3 December 2026.

Renders a 1024x1024 newspaper-style image with Pillow only. No network,
no randomness, no timestamps: the same run always writes the same bytes.
Usage: python3 render.py [output-path]  (default: entry.png)
"""

import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 242, 231)
NAVY = (20, 38, 74)
NAVY_DARK = (14, 28, 56)
GOLD = (232, 182, 76)
RED = (176, 30, 40)
INK = (24, 24, 24)
MUTED = (96, 89, 78)
PANEL_BG = (255, 253, 246)
PANEL_BORDER = (216, 207, 192)
NIGHT = (16, 24, 48)
NIGHT_LOW = (28, 40, 74)
SMOKE = (196, 196, 198)
FLARE = (255, 214, 120)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if draw.textlength(trial, font=fnt) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def fit_lines(draw, text, path, size, max_width, max_lines):
    """Largest font size (stepping down by 2) whose wrap fits max_lines."""
    s = size
    while s >= 12:
        fnt = font(path, s)
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
        s -= 2
    fnt = font(path, 12)
    return fnt, wrap(draw, text, fnt, max_width)


def draw_panel(draw, x, y, w, h, kicker, headline, deck):
    draw.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=PANEL_BORDER, width=1)
    draw.rectangle([x, y, x + 6, y + h], fill=RED)
    inner = x + 18
    iw = w - 30
    kf = font(SANS_BOLD, 18)
    draw.text((inner, y + 10), kicker, font=kf, fill=RED)
    hf, hlines = fit_lines(draw, headline, SERIF_BOLD, 28, iw, 2)
    hy = y + 36
    for ln in hlines:
        draw.text((inner, hy), ln, font=hf, fill=INK)
        hy += 33
    df, dlines = fit_lines(draw, deck, SANS, 18, iw, 2)
    dy = y + 36 + 2 * 33 + 4
    for ln in dlines:
        draw.text((inner, dy), ln, font=df, fill=(52, 50, 46))
        dy += 22


def draw_riyadh(draw, ix, iy, iw, ih):
    """Night skyline over Riyadh: a tower with a smoke plume and an
    interceptor streak crossing the sky, inside (ix, iy, iw, ih)."""
    draw.rectangle([ix, iy, ix + iw, iy + ih], fill=NIGHT)
    # stars
    stars = [(24, 26), (70, 14), (120, 34), (170, 18), (220, 40), (268, 16),
             (310, 30), (340, 12), (48, 58), (150, 56), (250, 62), (300, 52)]
    for sx, sy in stars:
        draw.ellipse([ix + sx - 2, iy + sy - 2, ix + sx + 2, iy + sy + 2],
                     fill=(255, 255, 255))
    # crescent moon
    draw.ellipse([ix + iw - 66, iy + 14, ix + iw - 26, iy + 54], fill=GOLD)
    draw.ellipse([ix + iw - 56, iy + 10, ix + iw - 20, iy + 46], fill=NIGHT)
    # interceptor streak with burst
    draw.line([(ix + 26, iy + 96), (ix + 196, iy + 34)], fill=FLARE, width=4)
    draw.line([(ix + 26, iy + 96), (ix + 196, iy + 34)], fill=(255, 255, 255), width=1)
    bx, by = ix + 196, iy + 34
    for dx, dy, r in [(-12, -8, 5), (10, -10, 4), (14, 8, 5), (-8, 12, 4), (0, 0, 7)]:
        draw.ellipse([bx + dx - r, by + dy - r, bx + dx + r, by + dy + r],
                     fill=FLARE)
    # skyline: low blocks, then the tall tower
    base = iy + ih - 34
    draw.rectangle([ix, base - 52, ix + 70, base], fill=NIGHT_LOW)
    draw.rectangle([ix + 82, base - 84, ix + 138, base], fill=NIGHT_LOW)
    draw.rectangle([ix + 150, base - 46, ix + 210, base], fill=NIGHT_LOW)
    draw.rectangle([ix + 300, base - 66, ix + 364, base], fill=NIGHT_LOW)
    # lit windows on the blocks
    for wx in (ix + 12, ix + 34, ix + 56):
        draw.rectangle([wx, base - 40, wx + 8, base - 30], fill=GOLD)
    for wx in (ix + 96, ix + 118):
        draw.rectangle([wx, base - 70, wx + 8, base - 60], fill=GOLD)
    draw.rectangle([ix + 322, base - 52, ix + 330, base - 42], fill=GOLD)
    # tall tower with lit crown, right of centre
    tx0, tx1 = ix + 222, ix + 282
    draw.rectangle([tx0, base - 168, tx1, base], fill=(52, 66, 108))
    draw.rectangle([tx0 + 8, base - 196, tx1 - 8, base - 168], fill=(52, 66, 108))
    draw.rectangle([tx0 + 26, base - 214, tx1 - 26, base - 196], fill=GOLD)
    for wy in range(base - 160, base - 8, 18):
        draw.rectangle([tx0 + 10, wy, tx0 + 18, wy + 8], fill=GOLD)
        draw.rectangle([tx1 - 18, wy, tx1 - 10, wy + 8], fill=GOLD)
    # smoke plume rising from the tower crown (kept inside the frame)
    cx = (tx0 + tx1) // 2
    for r, ox, oy in [(20, -6, -206), (16, 8, -220), (12, -2, -230)]:
        draw.ellipse([cx + ox - r, base + oy - r, cx + ox + r, base + oy + r],
                     fill=SMOKE)
    # ground strip + caption
    draw.rectangle([ix, iy + ih - 34, ix + iw, iy + ih], fill=NAVY_DARK)
    cap = font(SANS_BOLD, 17)
    text = "INTERCEPTED OVER RIYADH · 02:00 LOCAL"
    while draw.textlength(text, font=cap) > iw - 12 and cap.size > 10:
        cap = font(SANS_BOLD, cap.size - 1)
    tw = draw.textlength(text, font=cap)
    draw.text((ix + (iw - tw) / 2, iy + ih - 28), text, font=cap,
              fill=(255, 255, 255))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- masthead ---
    draw.rectangle([0, 0, W, 116], fill=NAVY)
    title = font(SERIF_BOLD, 62)
    t = "THE WORLD IN ONE PAGE"
    tw = draw.textlength(t, font=title)
    draw.text(((W - tw) / 2, 14), t, font=title, fill=(255, 255, 255))
    date_f = font(SANS_BOLD, 28)
    d = "THURSDAY 3 DECEMBER 2026"
    dw = draw.textlength(d, font=date_f)
    draw.text(((W - dw) / 2, 78), d, font=date_f, fill=GOLD)
    draw.rectangle([0, 116, W, 122], fill=RED)

    # --- lead story ---
    lead_x, lead_w = 36, 572
    kf = font(SANS_BOLD, 23)
    draw.text((lead_x, 134), "MISSILE WAR · RIYADH", font=kf, fill=RED)
    hf, hlines = fit_lines(draw, "Houthi missile shot down over Riyadh; debris hits office tower",
                           SERIF_BOLD, 48, lead_w, 3)
    hy = 164
    for ln in hlines:
        draw.text((lead_x, hy), ln, font=hf, fill=INK)
        hy += 54
    deck = ("A loud boom woke the capital just before 2 a.m.; the Saudi-led "
            "coalition says it destroyed a Houthi cruise missile.")
    df, dlines = fit_lines(draw, deck, SANS, 22, lead_w, 3)
    dy = hy + 6
    for ln in dlines:
        draw.text((lead_x, dy), ln, font=df, fill=(52, 50, 46))
        dy += 27

    # --- lead illustration ---
    draw_riyadh(draw, 624, 130, 364, 282)

    # --- five panels ---
    panels = [
        ("DIPLOMACY · MOSCOW",
         "US envoys fly to Moscow today to see Putin",
         "Witkoff and Kushner meet Putin, then fly to Dublin for Zelenskyy."),
        ("DIPLOMACY · ABU DHABI",
         "Russia and Ukraine agree biggest prisoner swap",
         "Two days of US-mediated talks end with a deal; final numbers due today."),
        ("LATIN AMERICA · LIMA",
         "Peru to give candidates bulletproof vests",
         "After shots were fired at candidate Belaunde on Tuesday; he survived."),
        ("ASIA · NEW DELHI",
         "Rajya Sabha takes up delimitation bills today",
         "Lok Sabha passed the package Tuesday, 363–166; 850 seats, a third for women."),
    ]
    pw, ph, gap = 464, 150, 24
    for i, (kicker, headline, deck) in enumerate(panels):
        x = 36 + (i % 2) * (pw + gap)
        y = 424 + (i // 2) * (ph + 10)
        draw_panel(draw, x, y, pw, ph, kicker, headline, deck)
    # wide fifth panel: chess
    draw_panel(draw, 36, 744, 952, 150, "CHESS · GENEVA",
               "World title Game 8 today: Gukesh, White, must fight back",
               "Game 7 was a 48-move draw; challenger Sindarov leads 4.5–2.5 at the halfway mark of the 14-game match.")

    # --- ticker ---
    ty0, ty1 = 906, 990
    draw.rectangle([0, ty0, W, ty1], fill=NAVY)
    tf = font(SANS_BOLD, 19)
    draw.text((36, ty0 + 4), "ALSO TODAY", font=tf, fill=GOLD)
    ticker_left = [
        "Prisoner-swap numbers due today after Abu Dhabi deal",
        "Houthis and Saudis trade near-daily strikes",
        "Rajya Sabha sits today on the delimitation bills",
    ]
    ticker_right = [
        "Chess Game 8: Gukesh has White, 14:00 GMT",
        "Nobel Peace Prize ceremony a week away, 10 Dec",
        "Riyadh boom heard just before 2 a.m. local time",
    ]
    itf = font(SANS, 16)
    for r, item in enumerate(ticker_left):
        draw.text((52, ty0 + 28 + r * 19), "•  " + item, font=itf, fill=(255, 255, 255))
    for r, item in enumerate(ticker_right):
        draw.text((540, ty0 + 28 + r * 19), "•  " + item, font=itf, fill=(255, 255, 255))

    # --- footer ---
    ff = font(SANS, 15)
    foot = "Sources: Reuters · NBC News · ChessDada · FirstReport — All events of Thursday 3 December 2026"
    fw = draw.textlength(foot, font=ff)
    draw.text(((W - fw) / 2, 998), foot, font=ff, fill=MUTED)

    img.save(out, format="PNG")
    print(f"wrote {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
