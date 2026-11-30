#!/usr/bin/env python3
"""THE WORLD -- front page for Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page summing up the day's world news
and writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Pure Python 3 standard library: no network, no randomness, no clock, no
third-party packages, so two runs write byte-identical files. All text is
drawn with a small bitmap font defined below, and the PNG is encoded by
hand (zlib + the PNG chunk layout) so the program needs nothing but the
interpreter.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- colours
PAPER = (247, 242, 231)   # newsprint cream
INK = (24, 24, 24)        # headline black
RED = (172, 30, 30)       # masthead / section red
BLUE = (28, 62, 108)      # deep sea blue
SKY1 = (246, 205, 140)    # sunset sky, top band
SKY2 = (232, 150, 96)     # sunset sky, middle band
SKY3 = (205, 104, 72)     # sunset sky, bottom band
SUN = (252, 236, 180)     # low sun
SEA = (24, 64, 104)       # sea
WAVE = (120, 170, 205)    # wave crests
SAND = (214, 190, 150)    # quayside
GREY = (105, 105, 100)    # smoke / muted lines
LIGHT = (233, 226, 210)   # card background
DARK = (52, 52, 48)       # ship hull / silhouettes
GREEN = (46, 108, 66)     # small accent
ORANGE = (214, 110, 44)   # containers

# ------------------------------------------------------------------ font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "1" = ink.
# Uppercase, lowercase, digits and common punctuation.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00100", "00100", "11110", "00100", "00100", "00100", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "{": ("00110", "01000", "01000", "11110", "01000", "01000", "00110"),
    "}": ("01100", "00010", "00010", "01111", "00010", "00010", "01100"),
}


def text_width(text, scale):
    """Pixel width of `text` rendered at `scale` (advance 6 px per glyph)."""
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting `max_width` px."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


# ----------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.rect(x, y, thick, h, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        """Bresenham line, with a square brush of `thick` pixels."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - thick // 2, y - thick // 2, thick, thick, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, colour)

    def ring(self, cx, cy, r, colour, thick=2):
        for t in range(thick):
            rr = r - t
            for a in range(360):
                rad = math.radians(a)
                self.set(cx + int(rr * math.cos(rad)),
                         cy + int(rr * math.sin(rad)), colour)

    def poly(self, points, colour):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if not points:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), colour)

    def glyph(self, x, y, ch, colour, scale):
        rows = FONT.get(ch, FONT["?"])
        for r, bits in enumerate(rows):
            for c, bit in enumerate(bits):
                if bit == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, colour)

    def text(self, x, y, s, colour, scale=1):
        for ch in s:
            self.glyph(x, y, ch, colour, scale)
            x += 6 * scale
        return x

    def text_centred(self, cx, y, s, colour, scale=1):
        self.text(cx - text_width(s, scale) // 2, y, s, colour, scale)

    def paragraph(self, x, y, s, colour, scale, max_width, line_gap=3):
        """Wrapped text; returns the y just below the last line."""
        for line in wrap_text(s, max_width, scale):
            self.text(x, y, line, colour, scale)
            y += 7 * scale + line_gap
        return y


# ------------------------------------------------------- lead illustration
def draw_gulf_scene(cv, x, y, w, h):
    """Sunset over Jeddah port: sky, low sun, sea, a tanker and cranes."""
    # Sunset sky in three horizontal bands.
    cv.rect(x, y, w, h // 3, SKY1)
    cv.rect(x, y + h // 3, w, h // 3, SKY2)
    cv.rect(x, y + 2 * h // 3, w, h - 2 * h // 3, SKY3)
    # Low sun, half-dipped to the horizon.
    cv.circle(x + w // 4, y + h // 2 + 8, 34, SUN)
    # Distant skyline on the horizon.
    horizon = y + h // 2 + 8
    for bx, bw, bh in ((w - 250, 34, 26), (w - 205, 22, 40), (w - 172, 40, 18),
                       (w - 120, 26, 34), (w - 82, 30, 22)):
        cv.rect(x + bx, horizon - bh, bw, bh, DARK)
    # Sea.
    cv.rect(x, horizon, w, y + h - horizon, SEA)
    # Sun's reflection on the water.
    for i, rw in enumerate((120, 90, 130, 70, 100)):
        cv.hline(x + w // 4 - rw // 2, horizon + 14 + i * 12, rw, SUN, thick=2)
    # Wave crests.
    for wy in (horizon + 34, horizon + 62, horizon + 90):
        px = x + 8
        while px < x + w - 8:
            cv.hline(px, wy, 26, WAVE, thick=2)
            px += 44
    # Quayside strip at the bottom.
    cv.rect(x, y + h - 26, w, 26, SAND)
    # Tanker: hull, deck containers, funnel, smoke.
    hx, hy = x + 30, y + h - 78
    cv.poly([(hx, hy), (hx + 250, hy), (hx + 228, hy + 34),
             (hx + 22, hy + 34)], DARK)
    cv.rect(hx + 40, hy - 22, 34, 22, ORANGE)
    cv.rect(hx + 80, hy - 22, 34, 22, (58, 120, 90))
    cv.rect(hx + 120, hy - 22, 34, 22, (150, 60, 60))
    cv.rect(hx + 160, hy - 22, 34, 22, GREEN)
    cv.rect(hx + 205, hy - 44, 16, 44, INK)  # funnel
    for i, (sx, sy, sr) in enumerate(((hx + 213, hy - 56, 9),
                                      (hx + 222, hy - 72, 12),
                                      (hx + 234, hy - 90, 15))):
        cv.circle(sx, sy, sr, GREY)
    # Two harbour cranes on the right.
    for cx0 in (x + w - 190, x + w - 110):
        cv.vline(cx0, horizon - 58, 58, DARK, thick=4)
        cv.line(cx0, horizon - 58, cx0 + 52, horizon - 30, DARK, thick=3)
        cv.line(cx0 + 52, horizon - 30, cx0 + 52, horizon - 6, DARK, thick=2)
        cv.rect(cx0 + 44, horizon - 6, 16, 8, DARK)


# ------------------------------------------------------------------- icons
def icon_satellite(cv, x, y, s, colour):
    cv.rect(x + 8, y + 10, 14, 10, colour)
    cv.line(x + 2, y + 4, x + 8, y + 10, colour, thick=2)
    cv.line(x + 22, y + 10, x + 28, y + 4, colour, thick=2)
    cv.rect(x, y + 12, 6, 6, colour)
    cv.rect(x + 24, y + 12, 6, 6, colour)
    for r in (12, 17):
        cv.ring(x + 15, y + 15, r, colour, thick=1)


def icon_columns(cv, x, y, s, colour):
    cv.rect(x + 2, y + 2, 26, 4, colour)
    for cx0 in (4, 11, 18, 25):
        cv.vline(x + cx0, y + 8, 14, colour, thick=2)
    cv.rect(x + 2, y + 24, 26, 4, colour)


def icon_ballot(cv, x, y, s, colour):
    cv.rect(x + 4, y + 12, 22, 14, colour)
    cv.rect(x + 8, y + 6, 14, 6, colour)
    cv.line(x + 8, y + 6, x + 16, y - 2, colour, thick=2)
    cv.line(x + 16, y - 2, x + 26, y + 10, colour, thick=2)


def icon_bank(cv, x, y, s, colour):
    cv.poly([(x + 2, y + 10), (x + 15, y + 2), (x + 28, y + 10)], colour)
    for cx0 in (5, 12, 19, 25):
        cv.vline(x + cx0, y + 12, 12, colour, thick=2)
    cv.rect(x + 2, y + 26, 26, 3, colour)
    cv.text(x + 11, y + 13, "$", colour, scale=1)


def icon_quake(cv, x, y, s, colour):
    cv.line(x + 2, y + 8, x + 10, y + 8, colour, thick=2)
    cv.line(x + 10, y + 8, x + 13, y + 2, colour, thick=2)
    cv.line(x + 13, y + 2, x + 17, y + 14, colour, thick=2)
    cv.line(x + 17, y + 14, x + 21, y + 6, colour, thick=2)
    cv.line(x + 21, y + 6, x + 28, y + 6, colour, thick=2)
    cv.line(x + 6, y + 18, x + 12, y + 26, colour, thick=2)
    cv.line(x + 12, y + 26, x + 18, y + 20, colour, thick=2)
    cv.line(x + 18, y + 20, x + 24, y + 28, colour, thick=2)


def icon_boat(cv, x, y, s, colour):
    cv.poly([(x + 2, y + 14), (x + 28, y + 14), (x + 24, y + 24),
             (x + 6, y + 24)], colour)
    cv.vline(x + 15, y + 2, 12, colour, thick=2)
    cv.poly([(x + 17, y + 3), (x + 17, y + 12), (x + 27, y + 12)], colour)
    cv.hline(x + 2, y + 28, 26, WAVE, thick=2)


# -------------------------------------------------------------- story data
# Every story below happened, or was first reported, on 29 November 2026,
# as carried by the day's wire reports.
LEAD_HEADLINE = "HOUTHIS STRIKE JEDDAH PORT"
LEAD_SUBHEAD = ("Pakistan sends troops to aid Saudi Arabia "
                "as Gulf tensions flare")
LEAD_BODY = ("Yemen's Houthis said they struck Jeddah port and Saudi gas "
             "and military targets. Pakistan said it would send troops to "
             "help defend the kingdom, days after the United States "
             "tightened its blockade of Iran. The strikes mark a sharp "
             "escalation across the Gulf.")

STORIES = [
    ("MIDDLE EAST", "Iran 'used Starlink' in US attacks",
     "A report said Iran used Musk's Starlink in attacks on US forces. "
     "SpaceX rejected the claim.",
     icon_satellite),
    ("ISRAEL", "Netanyahu offers to rotate PM job",
     "The prime minister said he would let rival Gadi Eisenkot go first "
     "in a unity government. Talks ended with no deal.",
     icon_columns),
    ("SPAIN", "Spain votes as right seeks power",
     "Spaniards voted in a snap election, with conservatives and the far "
     "right seeking to end Sanchez's rule.",
     icon_ballot),
    ("UNITED STATES", "Biggest US bank failure since 2024",
     "United Fidelity Bank was seized and its 22 branches shut. First "
     "Citizens Bank takes them over.",
     icon_bank),
    ("RUSSIA", "6.2 quake hits Kamchatka",
     "A magnitude 6.2 earthquake struck Russia's far-eastern Kamchatka "
     "Peninsula on Sunday.",
     icon_quake),
    ("GREECE", "Crete rescues 1,700 migrants",
     "Greece's Crete faced its 'most difficult' boat migration as the "
     "coastguard rescued 1,700 people.",
     icon_boat),
]

BRIEFS = [
    "Beach Boys co-founder Mike Love dies at 85",
    "Ukraine reports 9 killed as Russia downs 1,200 drones",
    "Eurostar services hit by disruption on Sunday",
    "WHO warns the fight against measles is faltering",
]


# ------------------------------------------------------------------- page
def build_page():
    cv = Canvas(W, H, PAPER)
    m = 28  # page margin

    # --- masthead ---------------------------------------------------
    cv.text_centred(W // 2, 30, "THE WORLD", INK, scale=9)
    cv.hline(m, 128, W - 2 * m, INK, thick=3)
    cv.hline(m, 134, W - 2 * m, RED, thick=2)
    cv.text(m, 146, "ONE DAY - ONE PAGE", INK, scale=2)
    cv.text_centred(W // 2, 146, "SUNDAY 29 NOVEMBER 2026", RED, scale=2)
    date_right = "WORLD EDITION"
    cv.text(W - m - text_width(date_right, 2), 146,
            date_right, INK, scale=2)

    # --- lead headline ----------------------------------------------
    y = 182
    cv.text_centred(W // 2, y, LEAD_HEADLINE, INK, scale=4)
    y += 7 * 4 + 10
    cv.text_centred(W // 2, y, LEAD_SUBHEAD, RED, scale=2)
    y += 7 * 2 + 14
    cv.hline(m, y, W - 2 * m, INK, thick=2)
    y += 10

    # --- lead: illustration left, story right ------------------------
    pic_x, pic_y, pic_w, pic_h = m, y, 600, 232
    draw_gulf_scene(cv, pic_x, pic_y, pic_w, pic_h)
    cv.rect(pic_x, pic_y, pic_w, 3, INK)
    cv.rect(pic_x, pic_y + pic_h - 3, pic_w, 3, INK)
    cv.rect(pic_x, pic_y, 3, pic_h, INK)
    cv.rect(pic_x + pic_w - 3, pic_y, 3, pic_h, INK)
    cap_y = pic_y + pic_h + 8
    cv.paragraph(pic_x, cap_y,
                 "Smoke over Jeddah port, Saudi Arabia's Red Sea gateway, "
                 "after the Houthi strikes.",
                 GREY, 1, pic_w, line_gap=2)
    tx = pic_x + pic_w + 24
    tw = W - m - tx
    cv.text(tx, pic_y, "GULF IN FLAMES", RED, scale=2)
    end_y = cv.paragraph(tx, pic_y + 30, LEAD_BODY, INK, 2, tw, line_gap=4)
    cv.hline(tx, end_y + 8, tw, RED, thick=2)
    cv.paragraph(tx, end_y + 18,
                 "Also: the US blockade of Iran, and a report that "
                 "Starlink was used in attacks on American forces.",
                 INK, 1, tw, line_gap=2)

    # --- story grid ---------------------------------------------------
    grid_y = pic_y + pic_h + 46
    cv.hline(m, grid_y - 10, W - 2 * m, INK, thick=2)
    cols = 3
    rows = 2
    gap = 16
    cw = (W - 2 * m - (cols - 1) * gap) // cols
    ch = 140
    for idx, (kicker, headline, body, icon) in enumerate(STORIES):
        col = idx % cols
        row = idx // cols
        cx = m + col * (cw + gap)
        cy = grid_y + row * (ch + gap)
        cv.rect(cx, cy, cw, ch, LIGHT)
        cv.rect(cx, cy, cw, 2, RED)
        cv.text(cx + 12, cy + 10, kicker, RED, scale=1)
        icon(cv, cx + 12, cy + 30, 30, INK)
        hx = cx + 58
        hw = cw - 52 - 12
        hy = cv.paragraph(hx, cy + 30, headline, INK, 2, hw, line_gap=2)
        cv.paragraph(cx + 12, hy + 4, body, INK, 1, cw - 24, line_gap=2)

    # --- in brief ------------------------------------------------------
    brief_y = grid_y + rows * ch + (rows - 1) * gap + 16
    cv.hline(m, brief_y, W - 2 * m, INK, thick=2)
    cv.text(m, brief_y + 10, "IN BRIEF", RED, scale=2)
    by = brief_y + 34
    for item in BRIEFS:
        cv.text(m, by, "-", INK, scale=2)
        by = cv.paragraph(m + 18, by, item, INK, 2,
                          W - 2 * m - 18, line_gap=2) + 2

    # --- footer ---------------------------------------------------------
    fy = H - 34
    cv.hline(m, fy - 10, W - 2 * m, INK, thick=2)
    cv.text_centred(W // 2, fy,
                    "THE WORLD  -  SUNDAY 29 NOVEMBER 2026  -  COMPILED "
                    "FROM WIRE REPORTS PUBLISHED ON THE DAY",
                    GREY, scale=1)
    return cv


# -------------------------------------------------------------- PNG write
def png_bytes(cv):
    """Encode the canvas as a deterministic 8-bit RGB PNG."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = png_bytes(build_page())
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
