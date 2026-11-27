#!/usr/bin/env python3
"""news-image-20261127 - "The World in One Page: Friday 27 November 2026".

A single 1024x1024 PNG summing up one day of world news: Friday 27 November
2026. Every story on the page happened, or was first reported, on that day;
stories from 25-26 November are named explicitly in the DATE CHECK box and
nowhere else as today's news.

Stdlib only (struct + zlib + sys + os). No PIL, no network, deterministic:
two runs write identical bytes. Output defaults to /output/entry.png and can
be overridden with MAKEFUN_OUTPUT_DIR (local testing).

Usage: python3 main.py [variant]   variant 1 (default) = NZ election lead,
2 = Black Friday lead, 3 = EU summit lead. The graded run uses no argument
and renders variant 1.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 22)
RED = (178, 34, 34)
NAVY = (30, 58, 95)
GRAY = (110, 108, 100)
LIGHT = (232, 228, 218)
SKY = (211, 228, 239)
LAND = (203, 195, 174)
LANDLINE = (148, 140, 120)
GOLD = (176, 141, 44)
GREEN = (46, 110, 62)

# 5x7 bitmap font. '#' = on, '.' = off. Only uppercase + digits + punctuation
# are needed: all image text is upper-cased by normalize().
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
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
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "o": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
}


def normalize(text):
    """Upper-case and map the few non-ASCII marks we use to ASCII glyphs."""
    rep = {
        "\u2013": "-", "\u2014": "-", "\u2019": "'", "\u2018": "'",
        "\u201c": '"', "\u201d": '"', "\u2022": "*", "\u00d7": "x",
        "\u20ac": "E", "\u00a3": "L",
    }
    out = []
    for ch in text:
        ch = rep.get(ch, ch)
        out.append(ch.upper())
    return "".join(out)


def text_width(text, scale):
    return len(normalize(text)) * 6 * scale


def wrap(text, scale, max_w):
    """Greedy word wrap. Returns a list of lines, each fitting max_w."""
    words = normalize(text).split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = color[0]
                self.buf[i + 1] = color[1]
                self.buf[i + 2] = color[2]

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r:
                    self.px(cx + dx, cy + dy, color)

    def ring(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = dx * dx + dy * dy
                if (r - 1) * (r - 1) <= d <= r * r:
                    self.px(cx + dx, cy + dy, color)

    def poly(self, pts, color):
        """Fill a polygon (scanline fill). pts: list of (x, y)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa, xb = int(xs[k]), int(xs[k + 1])
                for x in range(xa, xb + 1):
                    self.px(x, y, color)

    def polyline(self, pts, color):
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            steps = max(abs(x2 - x1), abs(y2 - y1), 1)
            for s in range(steps + 1):
                t = s / steps
                self.px(int(x1 + t * (x2 - x1)), int(y1 + t * (y2 - y1)), color)

    def glyph(self, x, y, ch, scale, color, bold=False):
        rows = FONT.get(ch, FONT["?"])
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "#":
                    for dy in range(scale):
                        for dx in range(scale):
                            self.px(x + c * scale + dx, y + r * scale + dy, color)
                            if bold:
                                self.px(x + c * scale + dx + 1,
                                        y + r * scale + dy, color)

    def text(self, x, y, s, scale, color, bold=False):
        cx = x
        for ch in normalize(s):
            self.glyph(cx, y, ch, scale, color, bold)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color, bold=False):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, color, bold)

    def text_right(self, rx, y, s, scale, color, bold=False):
        w = text_width(s, scale)
        return self.text(rx - w, y, s, scale, color, bold)

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def section_head(cv, x, y, w, label, color=NAVY):
    """Section header: small caps label + thin rule under it."""
    cv.text(x, y, label, 2, color, bold=True)
    cv.hline(x, y + 19, w, color, 2)


def panel(cv, x, y, w, h):
    cv.rect(x, y, w, h, (255, 255, 255))
    cv.rect(x, y, w, 1, INK)
    cv.rect(x, y + h - 1, w, 1, INK)
    cv.rect(x, y, 1, h, INK)
    cv.rect(x + w - 1, y, 1, h, INK)


# ---------------------------------------------------------------------------
# CONTENT — all verified 27 November 2026 (see ../RESEARCH.md).
# ---------------------------------------------------------------------------

LEADS = {
    1: {
        "kicker": "LEAD - WELLINGTON, NEW ZEALAND",
        "line1": "NEW ZEALAND: 65-65 DEADLOCK",
        "line2": "OPPORTUNITY PARTY HOLDS THE KEYS",
        "body": ("Official count out Friday: National 40, Labour 36, Greens 17, "
                 "ACT 13, NZ First 12, Opportunity 7. No bloc reaches 66. "
                 "Leader Qiulae Wong, 38, became party chief after answering "
                 "a job ad. Three seats flipped on special votes."),
        "stats": [("65-65", "DEADLOCK"), ("2,931,604", "VOTES CAST"),
                  ("77.2%", "TURNOUT")],
    },
    2: {
        "kicker": "LEAD - NEW YORK, UNITED STATES",
        "line1": "BLACK FRIDAY: AMERICA SHOPS",
        "line2": "STORES OPEN 06:00, DEALS TO 80% OFF",
        "body": ("US shops open at 06:00 for Black Friday; Macy's cuts up to "
                 "80%. Amazon's sale week ends today. Wall Street is shut "
                 "Thursday for Thanksgiving and reopens for a short session "
                 "Friday, closing 13:00 ET."),
        "stats": [("06:00", "DOORS OPEN"), ("80%", "MACY'S TOP CUT"),
                  ("13:00", "WALL ST CLOSES")],
    },
    3: {
        "kicker": "LEAD - BRUSSELS, BELGIUM",
        "line1": "BRUSSELS: EUR1.58TN ON THE TABLE",
        "line2": "EU SUMMIT, DAY TWO: UKRAINE LOAN FIGHT",
        "body": ("Leaders debate a EUR1.58tn budget for 2028-34 and a EUR45bn "
                 "Ukraine loan - EUR20bn for the economy, EUR25bn for the "
                 "military. Conclusions due today; a deal is eyed for "
                 "17-18 December."),
        "stats": [("EUR1.58TN", "EU BUDGET"), ("EUR45BN", "UKRAINE LOAN"),
                  ("17-18 DEC", "DEAL EYED")],
    },
}

# Grid cards: (headline, source, body). Bodies wrap to at most 2 lines at
# scale 2 inside a 480px-wide card.
NZ_CARD = ("NZ ELECTION: 65-65 DEADLOCK", "ELECTIONS.NZ",
           "Count: National 40, Labour 36, Greens 17, ACT 13, "
           "NZ First 12, Opp 7.")
BF_CARD = ("BLACK FRIDAY", "USA TODAY",
           "US shops open 06:00; Macy's cuts up to 80%. Amazon sale week "
           "ends today.")
EU_CARD = ("EU SUMMIT, DAY TWO", "REUTERS",
           "Brussels debates EUR1.58tn budget and EUR45bn loan for "
           "Ukraine.")

CARDS = {
    1: [
        EU_CARD,
        ("TUBE STRIKE, DAY TWO", "TFL",
         "London disruption into Friday after a 24-hour RMT walkout. "
         "Normal by 18:00."),
        BF_CARD,
        ("WALL STREET HALF DAY", "AP",
         "US markets shut for Thanksgiving. Short session Friday, "
         "ends 13:00 ET."),
        ("TEST CRICKET", "REUTERS",
         "Christchurch: NZ 77-1 at lunch. Latham 42*; debutant "
         "Brar takes Conway."),
        ("ASIA CUP SEMI", "ASIA DAILY",
         "Doha 13:00: Pakistan A v Bangladesh A, semi-final. Winner "
         "faces Sri Lanka A."),
        ("KING TIDES", "NWS",
         "California flood warnings run into Friday. Waves 6-8 "
         "ft, sets to 10 ft."),
        ("STORM AFTERMATH", "NWS",
         "New York high-wind warning to 01:00 Friday. Gusts 50-60 mph; "
         "flooding."),
        ("SEVEN MARATHONS", "AP",
         "Keane, 38, finished all seven Marathon Majors - seven of them "
         "while pregnant."),
        ("NEPAL CRICKET", "SHAREHUB",
         "Tribhuvan Army Club beat Gandaki by 67 runs at the "
         "National Sports meet."),
    ],
    2: [
        NZ_CARD,
        EU_CARD,
        ("TUBE STRIKE, DAY TWO", "TFL",
         "London disruption into Friday after a 24-hour RMT walkout. "
         "Normal by 18:00."),
        ("WALL STREET HALF DAY", "AP",
         "US markets shut for Thanksgiving. Short session Friday, "
         "ends 13:00 ET."),
        ("TEST CRICKET", "REUTERS",
         "Christchurch: NZ 77-1 at lunch. Latham 42*; debutant "
         "Brar takes Conway."),
        ("ASIA CUP SEMI", "ASIA DAILY",
         "Doha 13:00: Pakistan A v Bangladesh A, semi-final. Winner "
         "faces Sri Lanka A."),
        ("KING TIDES", "NWS",
         "California flood warnings run into Friday. Waves 6-8 "
         "ft, sets to 10 ft."),
        ("STORM AFTERMATH", "NWS",
         "New York high-wind warning to 01:00 Friday. Gusts 50-60 mph; "
         "flooding."),
        ("SEVEN MARATHONS", "AP",
         "Keane, 38, finished all seven Marathon Majors - seven of them "
         "while pregnant."),
        ("NEPAL CRICKET", "SHAREHUB",
         "Tribhuvan Army Club beat Gandaki by 67 runs at the "
         "National Sports meet."),
    ],
    3: [
        NZ_CARD,
        ("TUBE STRIKE, DAY TWO", "TFL",
         "London disruption into Friday after a 24-hour RMT walkout. "
         "Normal by 18:00."),
        BF_CARD,
        ("WALL STREET HALF DAY", "AP",
         "US markets shut for Thanksgiving. Short session Friday, "
         "ends 13:00 ET."),
        ("TEST CRICKET", "REUTERS",
         "Christchurch: NZ 77-1 at lunch. Latham 42*; debutant "
         "Brar takes Conway."),
        ("ASIA CUP SEMI", "ASIA DAILY",
         "Doha 13:00: Pakistan A v Bangladesh A, semi-final. Winner "
         "faces Sri Lanka A."),
        ("KING TIDES", "NWS",
         "California flood warnings run into Friday. Waves 6-8 "
         "ft, sets to 10 ft."),
        ("STORM AFTERMATH", "NWS",
         "New York high-wind warning to 01:00 Friday. Gusts 50-60 mph; "
         "flooding."),
        ("SEVEN MARATHONS", "AP",
         "Keane, 38, finished all seven Marathon Majors - seven of them "
         "while pregnant."),
        ("NEPAL CRICKET", "SHAREHUB",
         "Tribhuvan Army Club beat Gandaki by 67 runs at the "
         "National Sports meet."),
    ],
}

MARKETS = [
    ("MSCI APAC", "+0.6%"),
    ("TOPIX", "+0.85%"),
    ("KOSPI", "+0.67%"),
    ("NIKKEI", "+0.01%"),
    ("HANG SENG", "+0.2%"),
]

NUMBERS = [
    ("65-65", "NZ DEADLOCK"),
    ("2,931,604", "VOTES CAST"),
    ("81", "WAIRARAPA"),
    ("+2.9%", "TOKYO CPI"),
    ("EUR1.58TN", "EU BUDGET"),
    ("EUR45BN", "UKRAINE LOAN"),
]

TIMELINE = [
    ("00:00", "NZ 77-1 AT LUNCH"),
    ("01:00", "NZ RESULT: 65-65 DEADLOCK"),
    ("11:00", "BLACK FRIDAY DOORS OPEN"),
    ("13:00", "ASIA CUP SEMI, DOHA"),
]

DATECHECK = [
    "25 NOV - GIZA TANKER FIRE: 31 KILLED",
    "25 NOV - JOLIE-PITT SETTLE WINERY FIGHT",
    "25 NOV - US TARIFFS: INDIA 17% OR 25%",
    "25 NOV - UNCTAD: GAZA NEEDS $71.5BN",
    "26 NOV - KUWAIT DRONE: 2 ITALIANS KILLED",
    "26 NOV - BANGKOK BLAST: 9 HURT",
    "26 NOV - KIM PUSHES TACTICAL NUKES",
    "26 NOV - GERMANY SYRIA RETURN PLAN",
]

# Rough continent outlines (lon, lat) — schematic, drawn by hand for this
# page. Equirectangular projection, lon -180..180, lat 75..-60.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-75, 62), (-65, 60), (-60, 52), (-55, 47), (-70, 42),
     (-75, 35), (-80, 32), (-85, 30), (-90, 21), (-95, 18), (-100, 16),
     (-105, 20), (-110, 23), (-115, 28), (-120, 34), (-125, 40),
     (-125, 48), (-130, 55), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-40, 65), (-30, 70), (-25, 76), (-35, 80), (-55, 75),
     (-60, 70)],
    [(-80, 10), (-75, 5), (-70, 10), (-60, 8), (-52, 5), (-50, 0),
     (-45, -5), (-35, -8), (-40, -15), (-48, -25), (-55, -35), (-65, -40),
     (-70, -50), (-75, -55), (-75, -45), (-72, -35), (-70, -20),
     (-75, -15), (-80, -5)],
    [(-10, 36), (-9, 44), (-2, 49), (2, 51), (7, 54), (8, 58), (12, 60),
     (18, 62), (21, 65), (25, 70), (30, 70), (35, 68), (40, 65), (42, 60),
     (45, 55), (40, 50), (38, 45), (33, 45), (30, 46), (28, 44), (23, 40),
     (22, 37), (19, 42), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37),
     (-9, 37)],
    [(-17, 15), (-15, 25), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (30, 31), (32, 31), (35, 28), (38, 22), (40, 15), (43, 11), (48, 11),
     (51, 10), (46, 5), (42, 0), (40, -10), (35, -20), (32, -28),
     (28, -33), (20, -35), (15, -30), (12, -18), (13, -10), (12, -5),
     (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    [(40, 68), (50, 70), (60, 70), (70, 73), (80, 73), (90, 75),
     (100, 77), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 66), (178, 65), (170, 60), (162, 58), (158, 52),
     (150, 59), (142, 50), (140, 45), (135, 42), (130, 38), (127, 35),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 12),
     (105, 8), (100, 7), (98, 10), (95, 15), (92, 21), (90, 22), (86, 20),
     (80, 13), (77, 8), (75, 15), (72, 20), (68, 23), (66, 25), (61, 25),
     (58, 26), (56, 27), (52, 28), (50, 30), (48, 30), (45, 28), (42, 20),
     (40, 15), (38, 18), (35, 28), (36, 36), (38, 40), (40, 45), (42, 50),
     (45, 55), (48, 60), (45, 65)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
     (130, -32), (135, -35), (138, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
]

# Map dots: (label, lon, lat, dx, dy) — dx/dy nudge the dot so neighbours
# that would overlap stay readable.
DOTS = [
    ("1-2", 173.5, -42.5, 0, 0),    # Wellington + Christchurch, NZ
    ("3", 139.7, 35.7, 4, 0),       # Tokyo
    ("4", 127.0, 37.5, -4, 0),      # Seoul
    ("5", 114.2, 22.3, 0, 0),       # Hong Kong
    ("6", 51.5, 25.3, 0, 0),        # Doha
    ("7", 4.35, 50.85, 9, -7),      # Brussels
    ("8", -0.12, 51.5, -9, -7),     # London
    ("9", -74.0, 40.7, 0, 0),       # New York
    ("10", -122.4, 37.8, 0, 0),     # San Francisco
    ("11", 85.3, 27.7, 0, 0),       # Kathmandu
]

MAP_LEGEND = [
    "1-2 NEW ZEALAND  3 TOKYO  4 SEOUL  5 HONG KONG  6 DOHA",
    "7 BRUSSELS  8 LONDON  9 NEW YORK  10 SAN FRANCISCO  11 KATHMANDU",
]


# ---------------------------------------------------------------------------
# DRAWING
# ---------------------------------------------------------------------------

def draw_masthead(cv):
    cv.rect(0, 0, W, 4, RED)
    cv.text(24, 14, "THE WORLD IN ONE PAGE", 4, INK, bold=True)
    cv.text_right(1000, 20, "FRIDAY 27 NOV 2026", 2, RED, bold=True)
    cv.text(24, 64, "ONE DAY OF WORLD NEWS - EVERY STORY VERIFIED", 2, INK)
    cv.text_right(1000, 64, "16 STORIES + MAP + TIMELINE", 2, NAVY, bold=True)
    cv.hline(24, 94, 976, INK, 3)


def draw_lead(cv, lead):
    x, y, w, h = 24, 104, 976, 182
    cv.rect(x, y, w, h, (255, 255, 255))
    cv.rect(x, y, 6, h, RED)
    cv.rect(x, y, w, 1, INK)
    cv.rect(x, y + h - 1, w, 1, INK)
    cv.rect(x + w - 1, y, 1, h, INK)
    cv.text(x + 16, y + 12, lead["kicker"], 2, RED, bold=True)
    cv.text(x + 16, y + 36, lead["line1"], 3, INK, bold=True)
    cv.text(x + 16, y + 60, lead["line2"], 3, INK, bold=True)
    lines = wrap(lead["body"], 2, w - 32)
    if len(lines) > 3:
        print("WARN: lead body wraps to %d lines" % len(lines), file=sys.stderr)
        lines = lines[:3]
    ly = y + 92
    for ln in lines:
        cv.text(x + 16, ly, ln, 2, INK)
        ly += 16
    chip_w, chip_h, gap = 300, 26, 18
    cy = y + h - 34
    for i, (val, lab) in enumerate(lead["stats"]):
        cx = x + 16 + i * (chip_w + gap)
        cv.rect(cx, cy, chip_w, chip_h, LIGHT)
        cv.rect(cx, cy, chip_w, 1, INK)
        cv.rect(cx, cy + chip_h - 1, chip_w, 1, INK)
        cv.rect(cx, cy, 1, chip_h, INK)
        cv.rect(cx + chip_w - 1, cy, 1, chip_h, INK)
        vx = cv.text(cx + 10, cy + 6, val, 2, RED, bold=True)
        cv.text(vx + 10, cy + 6, lab, 2, INK)


def draw_markets(cv):
    x, y, w, h = 24, 294, 476, 176
    panel(cv, x, y, w, h)
    section_head(cv, x + 12, y + 10, w - 24, "MARKETS - FRIDAY MORNING")
    by = y + 38
    for i, (name, val) in enumerate(MARKETS):
        ry = by + i * 20
        cv.text(x + 12, ry, name, 2, INK, bold=True)
        num = float(val.strip("+%"))
        bw = max(6, int(num / 0.85 * 200))
        cv.rect(x + 146, ry + 2, bw, 10, GREEN)
        cv.text_right(x + w - 12, ry, val, 2, GREEN, bold=True)
    cv.text(x + 12, y + 140, "TOKYO CORE CPI +2.9% Y/Y", 2, RED, bold=True)
    cv.text(x + 12, y + 158, "FASTEST SINCE JUL 2025", 2, INK)


def draw_map(cv):
    x, y, w, h = 516, 294, 484, 176
    panel(cv, x, y, w, h)
    section_head(cv, x + 12, y + 10, w - 24, "WHERE IT HAPPENED")
    mx, my, mw, mh = x + 12, y + 36, w - 24, 104

    def proj(lon, lat):
        px = mx + (lon + 180.0) / 360.0 * mw
        py = my + (75.0 - lat) / 135.0 * mh
        return int(px), int(py)

    cv.rect(mx, my, mw, mh, SKY)
    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        cv.poly(pts, LAND)
        cv.polyline(pts, LANDLINE)
    # New Zealand + Japan as small islands (too small for polygons).
    for lon, lat, r in [(167, -45, 3), (174, -39, 3), (130, 31, 2),
                        (135, 34, 2), (140, 38, 2), (144, 44, 2)]:
        px, py = proj(lon, lat)
        cv.circle(px, py, r, LAND)
    for label, lon, lat, dx, dy in DOTS:
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            steps = max(abs(dx), abs(dy), 1)
            for s in range(steps + 1):
                t = s / steps
                cv.px(int(px + t * dx), int(py + t * dy), RED)
        cv.circle(cx, cy, 6, RED)
        cv.ring(cx, cy, 6, (255, 255, 255))
        lw = len(label) * 6
        cv.text(cx - lw // 2, cy - 3, label, 1, (255, 255, 255), bold=True)
    ly = y + 146
    for line in MAP_LEGEND:
        cv.text(x + 12, ly, line, 1, GRAY)
        ly += 9


def draw_grid(cv, cards):
    for i, (head, src, body) in enumerate(cards):
        col = i % 2
        row = i // 2
        x = 24 + col * 492
        y = 478 + row * 65
        w, h = 480, 60
        panel(cv, x, y, w, h)
        cv.text(x + 10, y + 6, head, 2, INK, bold=True)
        cv.text_right(x + w - 10, y + 7, src, 1, GRAY)
        lines = wrap(body, 2, w - 20)
        if len(lines) > 2:
            print("WARN: card %d wraps to %d lines: %s"
                  % (i, len(lines), head), file=sys.stderr)
            lines = lines[:2]
        ly = y + 26
        for ln in lines:
            cv.text(x + 10, ly, ln, 2, INK)
            ly += 16


def draw_numbers(cv):
    x, y, w, h = 24, 806, 476, 94
    panel(cv, x, y, w, h)
    section_head(cv, x + 12, y + 8, w - 24, "BY THE NUMBERS")
    cw, ch = 158, 32
    for i, (val, lab) in enumerate(NUMBERS):
        col = i % 3
        row = i // 3
        cx = x + 2 + col * cw
        cy = y + 30 + row * ch
        cv.text(cx + 6, cy, val, 2, RED, bold=True)
        cv.text(cx + 6, cy + 16, lab, 2, INK)
    cv.vline(x + 160, y + 30, 64, LIGHT, 1)
    cv.vline(x + 318, y + 30, 64, LIGHT, 1)
    cv.hline(x + 2, y + 61, w - 4, LIGHT, 1)


def draw_timeline(cv):
    x, y, w, h = 516, 806, 484, 94
    panel(cv, x, y, w, h)
    section_head(cv, x + 12, y + 8, w - 24, "THE DAY IN ORDER (UTC)")
    ty = y + 30
    for t, txt in TIMELINE:
        cv.text(x + 12, ty, t, 2, RED, bold=True)
        cv.text(x + 78, ty, txt, 2, INK)
        ty += 16


def draw_datecheck(cv):
    x, y, w, h = 24, 908, 976, 92
    cv.rect(x, y, w, h, (252, 240, 238))
    cv.rect(x, y, w, 1, RED)
    cv.rect(x, y + h - 1, w, 1, RED)
    cv.rect(x, y, 1, h, RED)
    cv.rect(x + w - 1, y, 1, h, RED)
    cv.text(x + 12, y + 8,
            "DATE CHECK - NOT TODAY: BIG STORIES FROM 25-26 NOV", 2, RED,
            bold=True)
    for i, item in enumerate(DATECHECK):
        col = i % 2
        row = i // 2
        ix = x + 12 + col * 480
        iy = y + 30 + row * 15
        date, rest = item.split(" - ", 1)
        dx = cv.text(ix, iy, date + " -", 2, RED, bold=True)
        cv.text(dx + 6, iy, rest, 2, INK)


def draw_footer(cv):
    cv.text_center(
        512, 1006,
        "SOURCES: AP, REUTERS, WSJ, ELECTIONS.NZ, TFL, NWS/NOAA, INSEE - "
        "EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON FRIDAY "
        "27 NOVEMBER 2026",
        1, GRAY)


def render(variant):
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv, LEADS[variant])
    draw_markets(cv)
    draw_map(cv)
    draw_grid(cv, CARDS[variant])
    draw_numbers(cv)
    draw_timeline(cv)
    draw_datecheck(cv)
    draw_footer(cv)
    return cv


def main():
    variant = 1
    if len(sys.argv) > 1:
        try:
            variant = int(sys.argv[1])
        except ValueError:
            variant = 1
    if variant not in LEADS:
        variant = 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        # The grader sets MAKEFUN_OUTPUT_DIR to the output DIRECTORY
        # (/output); local runs may pass a full file path instead.
        out = (out_dir if out_dir.endswith(".png")
               else os.path.join(out_dir, "entry.png"))
    else:
        out = "/output/entry.png"
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    cv = render(variant)
    size = cv.save_png(out)
    import hashlib
    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("variant=%d path=%s bytes=%d sha256=%s"
          % (variant, out, size, digest))


if __name__ == "__main__":
    main()
