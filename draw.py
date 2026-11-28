#!/usr/bin/env python3
"""Draw news-image-20261127 entry.png (LOCAL build tool only, PIL allowed here).

Reads stories.json (list of {tag, headline, summary}); stories[0] is the
TOP STORY, the rest are the ranked list. Writes a 1024x1024 newsprint PNG.
Run: python3 draw.py [--stories stories.json] [--out entry.png]
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)   # off-white newsprint
INK = (20, 20, 20)        # near-black
GREY = (90, 86, 76)       # secondary text
RED = (192, 57, 43)       # single red accent
RULE = (216, 208, 188)    # hairline
PANEL = (252, 250, 243)   # lead panel

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a list of lines fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(draw, text, fnt, max_w):
    """Truncate with ellipsis to a single line."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "\u2026", font=fnt) > max_w:
        text = text[:-1]
    return text + "\u2026"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", default="stories.json")
    ap.add_argument("--out", default="entry.png")
    args = ap.parse_args()

    with open(args.stories, encoding="utf-8") as fh:
        stories = json.load(fh)
    assert 12 <= len(stories) <= 18, f"need 12-18 stories, got {len(stories)}"
    lead, rest = stories[0], stories[1:]

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 36                      # side margin
    CW = W - 2 * MX              # content width = 952

    # ---- top red bar ----
    d.rectangle([0, 0, W, 12], fill=RED)

    # ---- masthead ----
    y = 24
    title = "THE WORLD IN ONE DAY"
    tf = SERIF_B(56)
    d.text(((W - d.textlength(title, font=tf)) / 2, y), title, font=tf, fill=INK)
    y += 68
    d.line([MX, y, W - MX, y], fill=INK, width=3)
    y += 8
    date = "FRIDAY  27  NOVEMBER  2026"
    df = SANS_B(29)
    d.text(((W - d.textlength(date, font=df)) / 2, y), date, font=df, fill=RED)
    y += 36
    d.line([MX, y, W - MX, y], fill=INK, width=1)
    y += 6
    sub = f"{len(stories)} STORIES  \u00b7  ONE DAY  \u00b7  AROUND THE WORLD"
    sf = SANS(19)
    d.text(((W - d.textlength(sub, font=sf)) / 2, y), sub, font=sf, fill=GREY)
    y += 26

    # ---- lead story (panel with red left bar) ----
    lead_top = y
    d.rectangle([MX, y, W - MX, y + 158], fill=PANEL)
    d.rectangle([MX, y, MX + 8, y + 158], fill=RED)
    lx = MX + 26
    lw = CW - 26 - 16
    ly = y + 10
    tag = "TOP STORY  \u00b7  " + lead["tag"].upper()
    tagf = SANS_B(19)
    d.text((lx, ly), tag, font=tagf, fill=RED)
    ly += 26
    hf = SANS_B(38)
    for line in wrap(d, lead["headline"], hf, lw)[:2]:
        d.text((lx, ly), line, font=hf, fill=INK)
        ly += 44
    sumf = SANS(23)
    for line in wrap(d, lead["summary"], sumf, lw)[:2]:
        d.text((lx, ly), line, font=sumf, fill=INK)
        ly += 28
    y = lead_top + 158 + 10
    d.line([MX, y, W - MX, y], fill=INK, width=2)
    y += 8

    # ---- ranked list: one row per story ----
    # Available: from y to 992 (footer at 996). Rows share space evenly.
    footer_y = 994
    rows = len(rest)
    row_h = (footer_y - y - 6) // rows
    assert row_h >= 48, f"row height {row_h}px too small for {rows} rows"
    rankf = SANS_B(26)
    hf2 = SANS_B(26)
    sumf2 = SANS(20)
    for i, s in enumerate(rest):
        ry = y + i * row_h
        # rank number
        num = f"{i + 2:02d}"
        d.text((MX, ry + 2), num, font=rankf, fill=RED)
        tx = MX + 52
        tw = CW - 52
        head = f"{s['tag'].upper()}  \u2014  {s['headline']}"
        d.text((tx, ry), fit_one_line(d, head, hf2, tw), font=hf2, fill=INK)
        d.text((tx, ry + 29), fit_one_line(d, s["summary"], sumf2, tw),
               font=sumf2, fill=GREY)
        if i < rows - 1:
            d.line([tx, ry + row_h - 5, W - MX, ry + row_h - 5], fill=RULE, width=1)

    # ---- footer ----
    fy = footer_y
    d.line([MX, fy - 8, W - MX, fy - 8], fill=INK, width=1)
    foot = ("Sources: Reuters \u00b7 Associated Press \u00b7 BBC \u00b7 MotoGP \u00b7 ESPN"
            "  \u2014  All events of Friday 27 November 2026.")
    ff = SANS(16)
    d.text(((W - d.textlength(foot, font=ff)) / 2, fy + 2), foot, font=ff, fill=GREY)

    img.save(args.out, format="PNG", optimize=True)
    print(f"wrote {args.out}: {W}x{H}, {os.path.getsize(args.out)} bytes, "
          f"{len(stories)} stories, row_h={row_h}px")


if __name__ == "__main__":
    main()
