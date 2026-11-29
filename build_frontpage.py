#!/usr/bin/env python3
"""Build the front page for the 28 November 2026 world-news image.

Reads the AI poster (a 2x3 grid of illustration panels) from the sibling
poster directory, crops its six panels, and lays out a newspaper front
page: masthead, lead story, panel strip, UTC-order timeline, and a
three-column grid of twelve more stories, each with its sources.

Run:  python3 build_frontpage.py
Writes: entry.png  (1024x1024, <= 1 MiB)
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
POSTER = os.path.join(HERE, "..", "news-image-20261128-poster", "poster.png")
OUT = os.path.join(HERE, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 30
COL_W = 316
GUTTER = 8

INK = (20, 20, 20)
GREY = (90, 90, 90)
RED = (185, 28, 28)
PALE_RED = (253, 240, 239)
RULE = (40, 40, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def fit(draw, text, fnt, width, max_lines):
    """Wrap text and clip to max_lines, adding an ellipsis if cut."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] += " …"
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def find_separators(img, axis):
    """Find the white gutter runs of the poster's grid.

    Returns the list of (start, end) pixel ranges that are almost entirely
    white along the given axis, i.e. the gutters and the outer border.
    """
    px = img.convert("L")
    w, h = px.size
    data = px.load()
    runs = []
    if axis == "x":
        for x in range(w):
            white = sum(1 for y in range(h) if data[x, y] >= 240)
            if white / h > 0.98:
                runs.append(x)
    else:
        for y in range(h):
            white = sum(1 for x in range(w) if data[x, y] >= 240)
            if white / w > 0.98:
                runs.append(y)
    # collapse consecutive indices into runs
    out = []
    for v in runs:
        if out and v == out[-1][1] + 1:
            out[-1] = (out[-1][0], v)
        else:
            out.append((v, v))
    return out


def split_cells(img):
    """Split the poster into its six panels, in reading order."""
    xs = find_separators(img, "x")
    ys = find_separators(img, "y")
    # cell edges run through the middle of each *interior* gutter; the
    # outer border runs are the image edges themselves, not separators.
    x_edges = [0] + [(a[0] + a[1]) // 2 for a in xs[1:-1]] + [img.width]
    y_edges = [0] + [(a[0] + a[1]) // 2 for a in ys[1:-1]] + [img.height]
    cells = []
    for r in range(len(y_edges) - 1):
        for c in range(len(x_edges) - 1):
            cells.append(img.crop((x_edges[c], y_edges[r],
                                   x_edges[c + 1], y_edges[r + 1])))
    return cells


def crop_to(cell, tw, th):
    """Centre-crop a cell to the target aspect ratio, then resize."""
    target = tw / th
    w, h = cell.size
    if w / h > target:  # too wide: trim sides
        nw = int(h * target)
        x0 = (w - nw) // 2
        cell = cell.crop((x0, 0, x0 + nw, h))
    else:  # too tall: trim top/bottom
        nh = int(w / target)
        y0 = (h - nh) // 2
        cell = cell.crop((0, y0, w, y0 + nh))
    return cell.resize((tw, th), Image.LANCZOS)


PANEL_CAPTIONS = ["QUAKE", "SCHOOL BLAST", "SEA LION OIL",
                  "TAIWAN VOTES", "CYBERATTACK", "PARADE"]

# (region, headline, deck, sources, status) for the twelve grid stories.
STORIES = [
    ("ASIA · KUNAR",
     "Blast beside school kills 10 pupils",
     "Mining explosives at a depot beside Shagai Middle School detonate; 110 hurt, mostly children.",
     "AFP · BBC", "CONFIRMED"),
    ("SOUTH ATLANTIC",
     "Court lets Falklands oil go ahead",
     "Tribunal rejects Argentina's bid 18–3 to halt the Sea Lion project; drilling from March 2027.",
     "UN News · Reuters", "CONFIRMED"),
    ("ASIA-PACIFIC",
     "Taiwan votes: DPP gains, KMT keeps Taipei",
     "Ruling DPP doubles its haul to 10 of 22 seats; KMT holds the capital as Chiang wins again.",
     "Reuters · Focus Taiwan", "CONFIRMED"),
    ("EUROPE · LONDON",
     "UK welfare hit by cyberattack",
     "DWP takes pension and benefit services offline after an unauthorised-access attempt; payments continue.",
     "Reuters · Computer Weekly", "CONFIRMED"),
    ("MIDDLE EAST",
     "Netanyahu offers rival first turn",
     "PM offers Eisenkot the first rotation in a unity government as his coalition frays.",
     "Reuters · The Hear", "REPORTED"),
    ("MIDDLE EAST",
     "US disables tanker off Iran blockade",
     "US forces stop a Palau-flagged ship accused of running the Iran blockade in the Gulf of Oman.",
     "The Hear · Reuters", "REPORTED"),
    ("EUROPE · KYIV",
     "Ukraine: 162 drones in one night",
     "Air defences report a near-record drone wave; strikes hit Dnipro and Kremenchuk; nine dead.",
     "The Hear · Daily Digest", "REPORTED"),
    ("AMERICAS · NEW YORK",
     "Macy's parade, take two",
     "The 100th Thanksgiving parade stages its first weather-delayed do-over, two days late.",
     "The Hear · Open Chronicle", "CONFIRMED"),
    ("EUROPE · TIRANA",
     "Tirana erupts on Independence Day",
     "Thousands demand PM Rama resign; clashes with police injure dozens in Skanderbeg Square.",
     "AP · Reuters", "CONFIRMED"),
    ("MIDDLE EAST · GAZA",
     "Strike kills two MSF staff in Gaza",
     "Drone strike hits a Gaza City clinic; MSF says its watchmen were unarmed. IDF calls them Hamas.",
     "MSF · CNN", "CONFIRMED"),
    ("AMERICAS · ECONOMY",
     "Black Friday: $13.1bn online",
     "US online sales hit a record, up 11%, as AI tools help shoppers hunt deals.",
     "Reuters · Adobe", "CONFIRMED"),
    ("EUROPE · MADRID",
     "Spain votes tomorrow",
     "Polls put the right ahead as Spain enters its reflection day before Sunday's snap election.",
     "Portside · EuroDaily", "REPORTED"),
]

LEAD_TAG = "LEAD · AMERICAS · CONFIRMED"
LEAD_HEAD = "MAGNITUDE 5.0 QUAKE RATTLES LOS ANGELES"
LEAD_DECK = ("Offshore tremor off Manhattan Beach shatters glass at LAX; "
             "a M4.5 aftershock follows. No major damage. — USGS · CNN · USA TODAY")

TIMELINE = ("THE DAY IN ORDER (UTC)   ·   05:30  Kunar blast   ·   "
            "ITLOS Falklands ruling   ·   Taiwan count   ·   "
            "DWP cyberattack   ·   Macy's parade   ·   "
            "17:30  LA quake")


def draw_masthead(d):
    d.text((MARGIN, 18), "THE DAILY WORLD", font=SERIF_B(52), fill=INK)
    # red date block, top right
    bx0, by0, bx1, by1 = PAGE_W - MARGIN - 196, 22, PAGE_W - MARGIN, 76
    d.rectangle([bx0, by0, bx1, by1], fill=RED)
    label = "28 NOV 2026"
    f = SANS_B(23)
    tw = d.textlength(label, font=f)
    d.text(((bx0 + bx1 - tw) / 2, by0 + 14), label, font=f, fill=(255, 255, 255))
    d.rectangle([MARGIN, 88, PAGE_W - MARGIN, 91], fill=RULE)
    d.text((MARGIN, 96),
           "SATURDAY, 28 NOVEMBER 2026   •   WORLD NEWS IN ONE IMAGE   •   "
           "13 STORIES, 5 REGIONS",
           font=SANS_B(12), fill=INK)
    d.rectangle([MARGIN, 114, PAGE_W - MARGIN, 115], fill=RULE)


def draw_lead(d):
    y0, y1 = 122, 208
    d.rectangle([MARGIN, y0, PAGE_W - MARGIN, y1], fill=PALE_RED)
    d.rectangle([MARGIN, y0, MARGIN + 6, y1], fill=RED)
    x = MARGIN + 16
    d.text((x, y0 + 8), LEAD_TAG, font=SANS_B(11), fill=RED)
    d.text((x, y0 + 26), LEAD_HEAD, font=SANS_B(25), fill=INK)
    d.text((x, y0 + 62), LEAD_DECK, font=SANS(12), fill=(60, 60, 60))


def draw_panels(page, d):
    poster = Image.open(POSTER).convert("RGB")
    cells = split_cells(poster)
    assert len(cells) == 6, f"expected 6 panels, found {len(cells)}"
    pw, ph = COL_W, 148
    y_top = 216
    for i, cell in enumerate(cells):
        row, col = divmod(i, 3)
        x = MARGIN + col * (pw + GUTTER)
        y = y_top + row * (ph + GUTTER)
        thumb = crop_to(cell, pw, ph)
        page.paste(thumb, (x, y))
        d.rectangle([x, y, x + pw - 1, y + ph - 1], outline=(120, 120, 120))
        # caption chip, bottom-left of the panel
        cap = PANEL_CAPTIONS[i]
        f = SANS_B(10)
        tw = d.textlength(cap, font=f)
        d.rectangle([x, y + ph - 20, x + tw + 12, y + ph], fill=(0, 0, 0))
        d.text((x + 6, y + ph - 18), cap, font=f, fill=(255, 255, 255))


def draw_timeline(d):
    y0, y1 = 528, 556
    d.rectangle([MARGIN, y0, PAGE_W - MARGIN, y1], fill=(26, 26, 26))
    # shrink the font until the whole line fits the strip, never clipped
    size = 11
    while size > 8:
        f = SANS(size)
        if d.textlength(TIMELINE, font=f) <= PAGE_W - 2 * MARGIN - 16:
            break
        size -= 1
    tw = d.textlength(TIMELINE, font=f)
    d.text(((PAGE_W - tw) / 2, y0 + (y1 - y0 - size) / 2 - 1),
           TIMELINE, font=f, fill=(255, 255, 255))


def draw_stories(d):
    d.text((MARGIN, 566), "13 STORIES — EVERY ONE SOURCED",
           font=SANS_B(13), fill=INK)
    note = "Full source list: sources.txt"
    f = SANS(11)
    d.text((PAGE_W - MARGIN - d.textlength(note, font=f), 568),
           note, font=f, fill=GREY)
    d.rectangle([MARGIN, 586, PAGE_W - MARGIN, 587], fill=RULE)
    row_h, col_gap = 99, GUTTER
    y_start = 594
    for idx, (region, head, deck, src, status) in enumerate(STORIES):
        row, col = divmod(idx, 3)
        x = MARGIN + col * (COL_W + col_gap)
        y = y_start + row * row_h
        d.text((x, y), region, font=SANS_B(10), fill=RED)
        lines = fit(d, head, SANS_B(15), COL_W, 2)
        draw_lines(d, lines, x, y + 15, SANS_B(15), INK, 18)
        lines = fit(d, deck, SANS(11), COL_W, 2)
        draw_lines(d, lines, x, y + 53, SANS(11), (50, 50, 50), 14)
        d.text((x, y + 83), f"Sources: {src}  —  {status}",
               font=SANS(9), fill=GREY)


def draw_footer(d):
    f = SANS(10)
    msg = "AI illustration — no real photos  ·  All times UTC  ·  See sources.txt for every story"
    tw = d.textlength(msg, font=f)
    d.text(((PAGE_W - tw) / 2, 998), msg, font=f, fill=GREY)


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    draw_masthead(d)
    draw_lead(d)
    draw_panels(page, d)
    draw_timeline(d)
    draw_stories(d)
    draw_footer(d)
    page.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {PAGE_W}x{PAGE_H}, {size} bytes")
    assert size <= 1048576, "entry.png exceeds 1 MiB"


if __name__ == "__main__":
    main()
