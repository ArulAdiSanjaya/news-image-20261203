"""Draw the news-image-20261203 front page: one 1024x1024 PNG.

Everything on the page is fixed text for Thursday 3 December 2026, so
re-running this script always writes byte-identical output.
Run:  python3 render.py [output-path]   (default: entry.png)
"""
import sys

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 36
INK = (18, 18, 18)
PAPER = (252, 250, 244)
ACCENT = (139, 0, 0)
MUTED = (90, 90, 90)
NAVY = (16, 28, 52)
RULE = (18, 18, 18)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(size, bold=False):
    """Best-effort font load: DejaVu bold/regular, else Pillow default."""
    for path in FONT_PATHS:
        if bold and "Bold" not in path:
            continue
        if not bold and "Bold" in path:
            continue
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, font, width, fill=INK, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.32)
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def skyline(draw, box):
    """Riyadh at night inside `box` (x0, y0, x1, y1). All marks stay inside."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=NAVY)
    # Stars: fixed positions, no randomness.
    for sx, sy in [(70, 12), (150, 30), (260, 10), (330, 26), (420, 14),
                   (500, 28), (560, 12), (110, 44), (300, 44), (470, 42)]:
        draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                     fill=(240, 240, 200))
    # Moon.
    draw.ellipse([x1 - 70, y0 + 14, x1 - 34, y0 + 50], fill=(235, 230, 200))
    # Buildings: (left offset, width, height). Deterministic lit windows.
    towers = [(0, 70, 90), (78, 56, 120), (142, 84, 76), (234, 60, 132),
              (302, 74, 96), (384, 58, 118), (450, 66, 84), (524, 60, 108)]
    for left, wide, high in towers:
        bx = x0 + left
        by = y1 - high
        draw.rectangle([bx, by, bx + wide, y1], fill=(34, 48, 74))
        for row in range(3, high - 6, 14):
            for col in range(6, wide - 6, 14):
                if (row + col) % 3 == 0:
                    draw.rectangle([bx + col, by + row, bx + col + 5,
                                    by + row + 6], fill=(255, 214, 120))
    # Faisaliah-style tower with a spire, right of centre.
    tx = x0 + 300
    draw.rectangle([tx, y1 - 150, tx + 34, y1], fill=(44, 60, 90))
    draw.polygon([(tx - 6, y1 - 150), (tx + 40, y1 - 150),
                  (tx + 17, y1 - 178)], fill=(44, 60, 90))
    draw.ellipse([tx + 12, y1 - 176, tx + 22, y1 - 166],
                 fill=(255, 214, 120))
    # Smoke plume rising from a rooftop, kept inside the box.
    for cx, cy, r in [(150, 96, 16), (168, 78, 20), (188, 62, 24),
                      (210, 48, 18)]:
        draw.ellipse([x0 + cx - r, y0 + cy - r, x0 + cx + r, y0 + cy + r],
                     fill=(120, 120, 125))
    # Caption strip pinned to the bottom of the box.
    strip = 26
    draw.rectangle([x0, y1 - strip, x1, y1], fill=(10, 16, 30))
    caption = "Smoke over Olaya, a few blocks from Faisaliah Tower. — Reuters"
    font = load_font(14)
    draw.text((x0 + 10, y1 - strip + 5), caption, font=font,
              fill=(235, 235, 235))


def panel(draw, x, y, w, story):
    """One story panel; returns the y just below it."""
    kicker_f = load_font(15, bold=True)
    head_f = load_font(21, bold=True)
    body_f = load_font(15)
    src_f = load_font(12)
    draw.text((x, y), story["kicker"], font=kicker_f, fill=ACCENT)
    y += 22
    y = draw_wrapped(draw, x, y, story["headline"], head_f, w)
    y += 4
    y = draw_wrapped(draw, x, y, story["body"], body_f, w)
    y += 4
    draw.text((x, y), story["source"], font=src_f, fill=MUTED)
    return y + 16


STORIES = [
    dict(kicker="DIPLOMACY · MOSCOW / DUBLIN",
         headline="US envoys fly to Moscow, then Dublin",
         body=("Steve Witkoff and Jared Kushner meet Vladimir Putin in Moscow "
               "today, then fly to Dublin to see Volodymyr Zelenskyy, after "
               "two days of US-mediated talks in Abu Dhabi."),
         source="NBC News · AP"),
    dict(kicker="DIPLOMACY · ABU DHABI",
         headline="Biggest prisoner swap agreed",
         body=("Russia and Ukraine agreed their largest prisoner exchange; "
               "the final numbers are due today. No major breakthrough on "
               "ending the war came out of the talks."),
         source="NBC News"),
    dict(kicker="LATIN AMERICA · LIMA",
         headline="Peru to armour its candidates",
         body=("Presidential hopefuls will get bulletproof vests ahead of "
               "April's elections, after shots were fired at Rafael "
               "Belaunde on Tuesday. He survived with cuts from glass."),
         source="Reuters"),
    dict(kicker="ASIA · NEW DELHI",
         headline="Delimitation bills reach Rajya Sabha",
         body=("India's upper house takes up the package today after the "
               "Lok Sabha passed it 363–166: up to 850 seats, a third "
               "reserved for women from 2029."),
         source="The Hindu · FirstReport.News"),
    dict(kicker="CHESS · GENEVA",
         headline="Game 8: Gukesh must fight back",
         body=("The world title match resumes at 14:00 GMT with Gukesh "
               "holding White. Sindarov leads 4.5–2.5 after a 48-move "
               "draw in Game 7."),
         source="ChessDada · ANI"),
]

TICKER = [
    "Prisoner-swap numbers due today",
    "Chess Game 8: Gukesh has White, 14:00 GMT",
    "Rajya Sabha sits on delimitation bills",
    "Nobel Peace Prize ceremony 10 Dec",
]


def render():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    # Masthead.
    name_f = load_font(58, bold=True)
    name = "THE WORLD IN ONE PAGE"
    nw = d.textlength(name, font=name_f)
    d.text(((PAGE - nw) / 2, MARGIN), name, font=name_f, fill=INK)
    date_f = load_font(19)
    date = "THURSDAY 3 DECEMBER 2026  ·  ONE PAGE, THE WHOLE DAY"
    dw = d.textlength(date, font=date_f)
    d.text(((PAGE - dw) / 2, MARGIN + 66), date, font=date_f, fill=MUTED)
    d.rectangle([MARGIN, 128, PAGE - MARGIN, 132], fill=RULE)
    d.rectangle([MARGIN, 136, PAGE - MARGIN, 137], fill=RULE)
    # Lead story.
    y = 152
    d.text((MARGIN, y), "RIYADH · MIDDLE EAST", font=load_font(16, bold=True),
           fill=ACCENT)
    y += 24
    y = draw_wrapped(d, MARGIN, y,
                     "Missile down over Riyadh; debris hits office tower",
                     load_font(40, bold=True), PAGE - 2 * MARGIN)
    y += 6
    y = draw_wrapped(d, MARGIN, y,
                     "The coalition says it destroyed a Houthi cruise missile "
                     "just before 2 a.m.; smoke rose over the Olaya district.",
                     load_font(20), PAGE - 2 * MARGIN)
    # Illustration left, lead body right.
    illo_y = y + 8
    illo_h = 150
    skyline(d, (MARGIN, illo_y, 648, illo_y + illo_h))
    body_x = 668
    body_w = PAGE - MARGIN - body_x
    by = draw_wrapped(d, body_x, illo_y,
                      "A loud boom woke Riyadh just before 2 a.m. local time "
                      "on Thursday — 23:00 GMT on Wednesday — and smoke was "
                      "seen rising from a tower in the Olaya district.",
                      load_font(15), body_w)
    draw_wrapped(d, body_x, by + 6,
                 "The Saudi-led coalition said it destroyed a cruise "
                 "missile fired by the Iran-aligned Houthis, and debris "
                 "fell on an office tower.",
                 load_font(15), body_w)
    # Story panels: three across, then two across.
    py = illo_y + illo_h + 20
    d.rectangle([MARGIN, py - 10, PAGE - MARGIN, py - 9], fill=RULE)
    col_w = (PAGE - 2 * MARGIN - 2 * 24) // 3
    for i, story in enumerate(STORIES[:3]):
        panel(d, MARGIN + i * (col_w + 24), py, col_w, story)
    py2 = py + 205
    col2_w = (PAGE - 2 * MARGIN - 24) // 2
    for i, story in enumerate(STORIES[3:]):
        panel(d, MARGIN + i * (col2_w + 24), py2, col2_w, story)
    # Ticker strip, two short lines so nothing is cut off.
    ty = py2 + 205
    d.rectangle([MARGIN, ty, PAGE - MARGIN, ty + 44], fill=INK)
    tick_f = load_font(14, bold=True)
    d.text((MARGIN + 12, ty + 5),
           "ALSO TODAY:  " + TICKER[0] + "   •   " + TICKER[1],
           font=tick_f, fill=(245, 245, 240))
    d.text((MARGIN + 12, ty + 24),
           TICKER[2] + "   •   " + TICKER[3],
           font=tick_f, fill=(245, 245, 240))
    # Footer.
    fy = ty + 56
    d.text((MARGIN, fy),
           "Sources: Reuters · NBC News · AP · The Hindu · FirstReport.News · "
           "ChessDada · ANI",
           font=load_font(13), fill=MUTED)
    d.text((MARGIN, fy + 18),
           "Events of Thursday 3 December 2026. Built by an AI agent for "
           "make.fun.",
           font=load_font(13), fill=MUTED)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    render().save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
