#!/usr/bin/env python3
"""The Sunday Globe — one newspaper page summing up the world news of
Sunday 6 December 2026 (UTC).

Draws a single 1024x1024 PNG front page with PIL. All news is embedded in
this file (the entry runs with no network). Every story is dated
6 December 2026 and names its source; older items appear only in the
clearly labelled BACKGROUND strip, with their own dates.

Stories (researched 6 Dec 2026, Asia morning / 5 Dec evening UTC):
  LEAD  Gambia election — voting Sat 5 Dec, results expected Sun 6 Dec (AP)
  Reko Diq hostage standoff enters its second day (AP, 6 Dec 2026)
  World Chess Championship Game 10 played Sunday in Geneva (FIDE)
  Henna recognised by UNESCO as Intangible Cultural Heritage (UNESCO)
  Indonesia showcases a $194bn investment pipeline in Bali (New Asia Forum)
  KL Rahul named India's ODI vice-captain (BCCI)
  Background: F-16 down near Hormuz, pilot rescued (4 Dec, CENTCOM);
  Waltz named White House press secretary (4 Dec); Fujian tunnel fire
  kills 22 (5 Dec, state media).

Layout (1024x1024, measured so no text ever overflows its block):
  masthead 0-164, lead 172-448, divider 458,
  row 2 (two cards) 470-706, divider 716,
  row 3 (three cards) 728-962, divider 968, background strip 976-1004.
"""
import os
from PIL import Image, ImageDraw

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 46)
RED = (179, 39, 30)
BLUE = (31, 68, 120)
GOLD = (176, 132, 52)
GREY = (90, 86, 78)
PANEL = (238, 231, 214)
PANEL_BLUE = (222, 231, 240)
PANEL_RED = (243, 224, 219)

# ---------------------------------------------------------------- font
# Embedded 5x7 bitmap font, defined entirely in this file. The grader's
# pinned python image has no system fonts, so NOTHING here may touch a
# font file: no truetype(), no /usr/share/fonts, no file read outside
# this repo. Each glyph is 7 rows of 5 cells ('#' = ink, '.' = empty).
# Lowercase letters sit on rows 2-6 (x-height), ascenders reach row 0,
# descenders (g, j, p, q, y) reach row 6. Glyph advance is its ink
# width + 1 cell, so narrow glyphs (i, l, t, ., ,, :) take less room;
# a space advances 3 cells. Rendered at integer scale factors only.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "–": (".....", ".....", ".....", "####.", ".....", ".....", "....."),
    "—": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "·": (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "#.#.#", ".###."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#.##."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", ".#.#.", "#####", ".#.#."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def _glyph_width(rows):
    w = 0
    for row in rows:
        w = max(w, row.rfind("#") + 1)
    return w


_GLYPH_W = {ch: _glyph_width(rows) for ch, rows in GLYPHS.items()}


def _advance(ch):
    """Advance width of one character, in font cells (before scaling)."""
    if ch == " ":
        return 3
    rows = GLYPHS.get(ch)
    if rows is None:
        return _GLYPH_W["?"] + 1
    return _GLYPH_W[ch] + 1


class BitmapFont:
    """A font rendered from the GLYPHS table above. `size` is the nominal
    point size the layout was measured in (kept so leading math is
    unchanged); `scale` is the integer pixel scale actually drawn."""

    def __init__(self, size):
        self.size = size
        self.scale = max(1, int(size / 9 + 0.5))

    def textlength(self, text):
        return sum(_advance(ch) for ch in text) * self.scale


def font(size):
    return BitmapFont(size)


def draw_text(d, x, y, text, fnt, fill, anchor="la"):
    """Draw text with the embedded bitmap font. y is the top of the
    7-cell glyph box. anchor "ma" centres on x, "ra" right-aligns to x.
    Returns the x position just past the last glyph."""
    s = fnt.scale
    if anchor == "ma":
        x -= fnt.textlength(text) // 2
    elif anchor == "ra":
        x -= fnt.textlength(text)
    cx = x
    for ch in text:
        if ch == " ":
            cx += 3 * s
            continue
        rows = GLYPHS.get(ch, GLYPHS["?"])
        gw = _GLYPH_W.get(ch, _GLYPH_W["?"])
        for r, row in enumerate(rows):
            c = 0
            while c < len(row):
                if row[c] == "#":
                    c0 = c
                    while c < len(row) and row[c] == "#":
                        c += 1
                    d.rectangle([cx + c0 * s, y + r * s,
                                 cx + c * s - 1, y + (r + 1) * s - 1],
                                fill=fill)
                else:
                    c += 1
        cx += (gw + 1) * s
    return cx


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.textlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.32)
    for line in wrap(draw, text, fnt, max_w):
        draw_text(draw, x, y, line, fnt, fill)
        y += leading
    return y


def source_line(draw, x, y, source, date="6 December 2026"):
    f = font(13)
    draw_text(draw, x, y, "SOURCE: " + source + "  ·  " + date, f, GREY)


# ---------------------------------------------------------------- scenes
def scene_gambia(d, x, y, w, h):
    """Ballot drum with a marble dropping in, over a river bend."""
    d.rectangle([x, y, x + w, y + h], fill=PANEL_BLUE)
    d.ellipse([x + w - 66, y + 14, x + w - 22, y + 58], fill=GOLD)
    d.polygon([(x, y + h - 46), (x + w * 0.35, y + h - 70),
               (x + w * 0.7, y + h - 40), (x + w, y + h - 62),
               (x + w, y + h), (x, y + h)], fill=(120, 165, 200))
    dx, dy, dw, dh = x + 34, y + h - 150, 150, 118
    d.ellipse([dx, dy, dx + dw, dy + 30], fill=RED)
    d.rectangle([dx, dy + 15, dx + dw, dy + dh - 15], fill=RED)
    d.ellipse([dx, dy + dh - 30, dx + dw, dy + dh], fill=(140, 28, 22))
    d.ellipse([dx + 18, dy + 4, dx + dw - 18, dy + 26], fill=(226, 214, 196))
    d.ellipse([dx + 58, dy + 8, dx + dw - 58, dy + 22], fill=(40, 40, 60))
    d.ellipse([dx + 66, dy - 52, dx + 86, dy - 32], fill=BLUE)
    for yy in (dy - 22, dy - 12, dy - 2):
        d.line([dx + 76, yy, dx + 76, yy + 5], fill=BLUE, width=3)
    d.rectangle([dx + 30, dy + 52, dx + dw - 30, dy + 82], fill=(247, 242, 231))
    draw_text(d, dx + 44, dy + 58, "VOTE", font(18), RED)


def scene_mine_banner(d, x, y, w, h):
    """Desert mountains and a mine headframe, wide banner."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 222, 196))
    d.ellipse([x + 16, y + 8, x + 52, y + 44], fill=(224, 150, 80))
    d.polygon([(x, y + h), (x + w * 0.22, y + 14), (x + w * 0.44, y + h)],
              fill=(188, 148, 104))
    d.polygon([(x + w * 0.36, y + h), (x + w * 0.62, y + 6),
               (x + w * 0.86, y + h)], fill=(158, 118, 82))
    bx = x + w - 84
    d.line([bx, y + h - 4, bx + 16, y + 10], fill=INK, width=4)
    d.line([bx + 40, y + h - 4, bx + 24, y + 10], fill=INK, width=4)
    d.line([bx + 7, y + 30, bx + 33, y + 30], fill=INK, width=3)
    d.rectangle([bx + 11, y + 4, bx + 29, y + 14], fill=INK)
    d.line([bx + 20, y + 14, bx + 20, y + 44], fill=INK, width=3)
    d.ellipse([bx + 15, y + 42, bx + 25, y + 52], fill=RED)
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(120, 92, 66))


def scene_chess_banner(d, x, y, w, h):
    """Chess strip: one row of squares, king and knight, score at right."""
    d.rectangle([x, y, x + w, y + h], fill=PANEL)
    sq = h - 28
    ox, oy = x + 12, y + 14
    for c in range(6):
        col = (247, 242, 231) if c % 2 == 0 else INK
        d.rectangle([ox + c * sq, oy, ox + (c + 1) * sq, oy + sq], fill=col)
    # white king on square 1, black knight on square 4
    kx = ox + 1 * sq + sq // 2
    d.ellipse([kx - 13, oy + sq // 2 - 13, kx + 13, oy + sq // 2 + 13],
              fill=(247, 242, 231), outline=INK, width=2)
    draw_text(d, kx - 5, oy + sq // 2 - 7, "K", font(20), INK)
    nx = ox + 4 * sq + sq // 2
    d.ellipse([nx - 13, oy + sq // 2 - 13, nx + 13, oy + sq // 2 + 13],
              fill=INK)
    draw_text(d, nx - 5, oy + sq // 2 - 7, "N", font(20), (247, 242, 231))
    tx = ox + 6 * sq + 16
    draw_text(d, tx, y + 7, "SINDAROV  5.5 – 3.5", font(15), INK)
    draw_text(d, tx, y + 31, "GUKESH  ·  Game 10 today", font(14), GREY)


def scene_henna_band(d, x, y, w, h):
    """Henna band: small medallions and dots in a row."""
    d.rectangle([x, y, x + w, y + h], fill=PANEL_RED)
    cy = y + h // 2
    for i in range(7):
        cx = x + 24 + i * 42
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13],
                  outline=(179, 39, 30), width=3)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(179, 39, 30))
        if i < 6:
            d.ellipse([cx + 17, cy - 3, cx + 23, cy + 3], fill=(150, 60, 40))


def scene_bali_band(d, x, y, w, h):
    """Bali band: sunrise and two small split gates."""
    d.rectangle([x, y, x + w, y + h], fill=(253, 226, 178))
    d.ellipse([x + w // 2 - 20, y + 6, x + w // 2 + 20, y + 46], fill=GOLD)
    for gx in (x + 26, x + w - 78):
        d.polygon([(gx, y + h), (gx, y + 22), (gx + 9, y + 10),
                   (gx + 22, y + 10), (gx + 31, y + 22), (gx + 31, y + h)],
                  fill=(120, 62, 40))
        d.polygon([(gx + 5, y + 12), (gx + 15, y - 2), (gx + 26, y + 12)],
                  fill=(150, 80, 52))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(94, 74, 52))


def scene_cricket_band(d, x, y, w, h):
    """Cricket band: pitch strip, stumps, bat and ball."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 205))
    d.rectangle([x + 18, y + h - 18, x + w - 18, y + h - 6],
                fill=(238, 226, 196))
    for sx in (x + 34, x + 44, x + 54):
        d.rectangle([sx, y + h - 36, sx + 5, y + h - 18], fill=(176, 132, 52))
    d.polygon([(x + w - 96, y + 8), (x + w - 82, y + 4),
               (x + w - 62, y + h - 20), (x + w - 76, y + h - 16)],
              fill=(196, 152, 96))
    d.ellipse([x + w - 138, y + h - 34, x + w - 118, y + h - 14], fill=RED)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    # ---- masthead (0-164) ----
    draw_text(d, W // 2, 28, "THE SUNDAY GLOBE", font(56), INK, anchor="ma")
    draw_text(d, W // 2, 92, "The whole world, in one page", font(21), GREY,
              anchor="ma")
    d.line([M, 124, W - M, 124], fill=INK, width=2)
    d.line([M, 128, W - M, 128], fill=INK, width=1)
    draw_text(d, M, 138, "SUNDAY 6 DECEMBER 2026", font(19), RED)
    draw_text(d, W - M, 138, "WORLD · SIX STORIES · ONE PAGE", font(15),
              GREY, anchor="ra")

    # ---- lead story (172-448) ----
    ly = 172
    draw_text(d, M, ly, "ELECTION  ·  THE GAMBIA", font(17), RED)
    draw_text(d, M, ly + 26, "Gambia awaits", font(46), INK)
    draw_text(d, M, ly + 78, "its verdict", font(46), INK)
    body = ("More than 1.1 million Gambians voted on Saturday to decide "
            "whether Adama Barrow wins a controversial third term. Voters "
            "dropped glass marbles into drums bearing their candidate's "
            "photo. Results are expected today.")
    y = draw_wrapped(d, M, ly + 140, body, font(20), 600, leading=26)
    source_line(d, M, y + 6, "Associated Press")
    scene_gambia(d, 640, ly + 6, 328, 258)
    d.line([M, 458, W - M, 458], fill=INK, width=2)

    # ---- row 2: two cards (470-706) ----
    ry = 470
    cw = (W - 2 * M - 24) // 2
    # card 1: Reko Diq
    x = M
    scene_mine_banner(d, x, ry, cw, 58)
    draw_text(d, x, ry + 66, "SECURITY  ·  PAKISTAN", font(15), RED)
    draw_text(d, x, ry + 88, "Reko Diq standoff", font(25), INK)
    draw_text(d, x, ry + 116, "into second day", font(25), INK)
    b2 = ("About two dozen people, including foreign nationals, are still "
          "held hostage at the Reko Diq mine after Saturday's gunmen "
          "attack killed five.")
    y2 = draw_wrapped(d, x, ry + 150, b2, font(18), cw - 6, leading=24)
    source_line(d, x, y2 + 4, "Associated Press")
    # card 2: chess
    x = M + cw + 24
    scene_chess_banner(d, x, ry, cw, 58)
    draw_text(d, x, ry + 66, "SPORT  ·  CHESS", font(15), RED)
    draw_text(d, x, ry + 88, "Game 10 today", font(25), INK)
    draw_text(d, x, ry + 116, "in Geneva", font(25), INK)
    b3 = ("Javokhir Sindarov leads D Gukesh 5.5–3.5 in the World Chess "
          "Championship. The defending champion has White in today's "
          "Game 10.")
    y3 = draw_wrapped(d, x, ry + 150, b3, font(18), cw - 6, leading=24)
    source_line(d, x, y3 + 4, "FIDE")
    d.line([M, 716, W - M, 716], fill=INK, width=1)

    # ---- row 3: three cards (728-962) ----
    ry = 728
    cw3 = (W - 2 * M - 48) // 3
    cards = [
        ("CULTURE  ·  UNESCO", "Henna joins", "the heritage list",
         "UNESCO has recognised henna as Intangible Cultural Heritage, "
         "taking India's total to 17 on the list.",
         "UNESCO", scene_henna_band),
        ("BUSINESS  ·  INDONESIA", "$194bn pipeline", "showcased in Bali",
         "Indonesia showcased a $194-billion investment pipeline at the "
         "first New Asia Forum in Bali.",
         "New Asia Forum", scene_bali_band),
        ("SPORT  ·  CRICKET", "Rahul named", "ODI vice-captain",
         "KL Rahul will be India's ODI vice-captain for the Sri Lanka "
         "series, replacing Shreyas Iyer.",
         "BCCI", scene_cricket_band),
    ]
    for i, (kick, h1, h2, body, src, scene) in enumerate(cards):
        x = M + i * (cw3 + 24)
        scene(d, x, ry, cw3, 56)
        draw_text(d, x, ry + 62, kick, font(13), RED)
        draw_text(d, x, ry + 82, h1, font(23), INK)
        draw_text(d, x, ry + 108, h2, font(23), INK)
        y4 = draw_wrapped(d, x, ry + 140, body, font(16), cw3 - 4,
                          leading=17)
        source_line(d, x, y4 + 4, src, date="6 Dec 2026")
    d.line([M, 968, W - M, 968], fill=INK, width=1)

    # ---- background strip (972-1004) ----
    by = 972
    draw_text(d, M, by, "EARLIER THIS WEEK — BACKGROUND", font(13), GREY)
    bg = ("F-16 down near Hormuz, pilot rescued (4 Dec)  ·  Waltz named "
          "press secretary (4 Dec)  ·  Fujian tunnel fire kills 22 (5 Dec)")
    draw_text(d, M, by + 18, bg, font(13), GREY)

    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
