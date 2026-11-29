#!/usr/bin/env python3
"""News Image - 29 November 2026.

Draws one newspaper-style PNG (1024x1024) summing up the world's news of
Sunday 29 November 2026. Standard library only: the PNG encoder is written
by hand (zlib + struct) and the type is set with an in-code 5x7 bitmap font.

Deterministic: no clock, no randomness, no network. Two runs write
byte-identical files. Writes /output/entry.png (falls back to ./entry.png
when /output is not writable).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (24, 24, 28)
NAVY = (18, 38, 74)
RED = (178, 34, 34)
RULE = (120, 110, 92)
GREY = (88, 84, 76)
WHITE = (255, 255, 255)
TAG_TAIWAN = (18, 38, 74)
TAG_HORMUZ = (122, 28, 28)
TAG_SPAIN = (146, 90, 8)
TAG_AFGHAN = (74, 74, 74)
TAG_UKRAINE = (24, 92, 96)
TAG_SPORT = (34, 110, 52)
TAG_QUAKE = (96, 48, 110)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
_G = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)
for i in range(0, len(px), 3):
    px[i], px[i + 1], px[i + 2] = PAPER


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o], px[o + 1], px[o + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, c)


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill:
                if d <= r * r:
                    set_px(xx, yy, c)
            elif abs(d - r * r) <= r:
                set_px(xx, yy, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    # Filled triangle via scanline fill.
    xs = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = xs
    if ay == cy:
        return
    def edge(xa, ya, xb, yb, y):
        if yb == ya:
            return xa
        return xa + (xb - xa) * (y - ya) / (yb - ya)
    for y in range(ay, cy + 1):
        if y < by:
            xa = edge(ax, ay, bx, by, y)
            xb = edge(ax, ay, cx, cy, y)
        else:
            xa = edge(bx, by, cx, cy, y)
            xb = edge(ax, ay, cx, cy, y)
        for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
            set_px(x, y, c)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, bold=False):
    s = s.upper()
    cx = x
    for ch in s:
        g = _G.get(ch, _G[" "])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
                    if bold:
                        rect(cx + col * scale + 1, y + row * scale,
                             scale, scale, c)
        cx += 6 * scale
    return cx


def wrap(s, scale, max_w):
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        cand = w if not cur else cur + " " + w
        if text_w(cand, scale) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, c, max_w, leading, bold=False):
    for ln in wrap(s, scale, max_w):
        draw_text(x, y, ln, scale, c, bold=bold)
        y += leading
    return y


def center_text(y, s, scale, c, bold=False):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, c, bold=bold)


# ---------------------------------------------------------------- icons
def icon_ballot(x, y, s, c):
    # Ballot box with a check mark.
    rect(x, y + 10 * s, 30 * s, 18 * s, c)
    rect(x + 3 * s, y + 6 * s, 24 * s, 4 * s, c)
    rect(x + 12 * s, y + 4 * s, 6 * s, 6 * s, WHITE)
    # check
    for i in range(6 * s):
        set_px(x + 8 * s + i, y + 16 * s + i, WHITE)
        set_px(x + 8 * s + i, y + 17 * s + i, WHITE)
        set_px(x + 14 * s + i, y + 22 * s - i, WHITE)
        set_px(x + 14 * s + i, y + 23 * s - i, WHITE)


def icon_ship(x, y, s, c):
    # Tanker on waves.
    rect(x, y + 8 * s, 34 * s, 10 * s, c)
    rect(x + 6 * s, y + 2 * s, 6 * s, 6 * s, c)
    rect(x + 16 * s, y, 4 * s, 8 * s, c)
    for i in range(0, 36 * s, 4 * s):
        set_px(x + i, y + 22 * s, c)
        set_px(x + i + 1, y + 22 * s, c)
        set_px(x + i + 2, y + 23 * s, c)


def icon_school(x, y, s, c):
    # Schoolhouse: roof, walls, door, flag.
    tri(x, y + 12 * s, x + 16 * s, y, x + 32 * s, y + 12 * s, c)
    rect(x + 3 * s, y + 12 * s, 26 * s, 14 * s, c)
    rect(x + 13 * s, y + 18 * s, 6 * s, 8 * s, WHITE)
    vline(x + 16 * s, y - 8 * s, 8 * s, c, 2)
    tri(x + 16 * s, y - 8 * s, x + 16 * s, y - 3 * s, x + 23 * s, y - 5 * s, RED)


def icon_drone(x, y, s, c):
    # Sea drone: hull + antenna + wake.
    rect(x + 8 * s, y + 10 * s, 20 * s, 8 * s, c)
    tri(x + 28 * s, y + 10 * s, x + 28 * s, y + 18 * s, x + 36 * s, y + 14 * s, c)
    vline(x + 18 * s, y, 10 * s, c, 2)
    circle(x + 18 * s, y, 2 * s, RED)
    for i in range(0, 30 * s, 6 * s):
        set_px(x + i, y + 22 * s, c)
        set_px(x + i + 2, y + 23 * s, c)


def icon_ball(x, y, s, c):
    # Tennis ball with curved seam.
    circle(x + 16 * s, y + 16 * s, 15 * s, c)
    for i in range(-12, 13):
        yy = y + 16 * s + i * s
        xx = x + 16 * s + int((10 - abs(i) * 0.4) * s)
        set_px(xx, yy, WHITE)
        set_px(xx + 1, yy, WHITE)
    for i in range(-12, 13):
        yy = y + 16 * s + i * s
        xx = x + 16 * s - int((10 - abs(i) * 0.4) * s)
        set_px(xx, yy, WHITE)
        set_px(xx - 1, yy, WHITE)


def icon_quake(x, y, s, c):
    # Seismograph trace.
    pts = [(0, 12), (6, 12), (9, 4), (12, 20), (15, 12), (20, 12),
           (23, 2), (26, 22), (29, 12), (34, 12)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        steps = max(abs(xb - xa), abs(yb - ya)) * s
        for i in range(steps + 1):
            xx = x + int((xa + (xb - xa) * i / steps) * s)
            yy = y + int((ya + (yb - ya) * i / steps) * s)
            set_px(xx, yy, c)
            set_px(xx, yy + 1, c)
    rect(x, y + 26 * s, 36 * s, 2 * s, c)


ICONS = {
    "ballot": icon_ballot,
    "ship": icon_ship,
    "school": icon_school,
    "drone": icon_drone,
    "ball": icon_ball,
    "quake": icon_quake,
}

# ---------------------------------------------------------------- stories
# 7 real stories of Sunday 29 November 2026 (Reuters / BBC / NYT / Hindu).
STORIES = [
    dict(tag="TAIWAN", color=TAG_TAIWAN, icon="ballot",
         head="KMT WINS TAIWAN LOCALS AS NUCLEAR VOTE PASSES",
         body=("The opposition KMT takes 11 of 22 mayor and county posts "
               "against 10 for the DPP. Voters also back restarting nuclear "
               "power, 62 percent to 38 percent.")),
    dict(tag="STRAIT OF HORMUZ", color=TAG_HORMUZ, icon="ship",
         head="TWO MORE TANKERS HIT MINES NEAR HORMUZ",
         body=("Iran's IRGC Navy says two tankers exploded and caught fire "
               "after striking mines near Khasab port and on an offshore "
               "route. Shipping fears rise.")),
    dict(tag="SPAIN", color=TAG_SPAIN, icon="ballot",
         head="SPAIN VOTES IN SNAP GENERAL ELECTION",
         body=("Polls open 09:00-20:00 CET, 38.7 million eligible, 350 "
               "Congress seats at stake. A majority needs 176 seats; "
               "polls favour the conservative People's Party.")),
    dict(tag="AFGHANISTAN", color=TAG_AFGHAN, icon="school",
         head="SCHOOL BLAST IN KUNAR KILLS 10, WOUNDS 110",
         body=("An explosion at a mining-explosives depot beside a school "
               "in Asadabad kills 10 and wounds 110, most of them "
               "children. Funerals held in Gaza too, for two MSF staff.")),
    dict(tag="UKRAINE", color=TAG_UKRAINE, icon="drone",
         head="KYIV SANK RUSSIAN CORVETTE WITH SEA DRONE",
         body=("Zelensky confirms the 22 November strike that sank the "
               "corvette Merkury was carried out without prior "
               "coordination with European partners.")),
    dict(tag="SPORT", color=TAG_SPORT, icon="ball",
         head="SPAIN REACH DAVIS CUP FINAL",
         body=("Spain beat Great Britain 2-0 in Bologna: Jodar downed "
               "Norrie 6-2, 7-5, then Alcaraz swept Fery 6-2, 6-1. "
               "Spain play for the title on Sunday.")),
    dict(tag="CALIFORNIA", color=TAG_QUAKE, icon="quake",
         head="MAGNITUDE 5.0 QUAKE RATTLES LOS ANGELES",
         body=("A 5.0 earthquake struck off Manhattan Beach; tremors felt "
               "across Los Angeles. No major damage reported. Also today: "
               "the delayed 100th Macy's parade finally steps off.")),
]

# ---------------------------------------------------------------- layout
M = 28
# Masthead
rect(0, 0, W, 8, NAVY)
center_text(26, "THE WORLD DISPATCH", 6, NAVY, bold=True)
hline(M, 96, W - 2 * M, RULE, 2)
center_text(106, "SUNDAY, 29 NOVEMBER 2026  |  THE DAY IN SEVEN STORIES",
            2, GREY)
hline(M, 132, W - 2 * M, RULE, 2)

# Lead story: Taiwan, full width.
lead = STORIES[0]
ly = 148
rect(M, ly, W - 2 * M, 4, lead["color"])
tag_w = text_w(lead["tag"], 2) + 16
rect(M, ly + 14, tag_w, 22, lead["color"])
draw_text(M + 8, ly + 19, lead["tag"], 2, WHITE, bold=True)
para(M, ly + 46, lead["head"], 4, INK, W - 2 * M - 240, 34, bold=True)
para(M, ly + 128, lead["body"], 2, GREY, W - 2 * M - 240, 22)
ICONS[lead["icon"]](W - M - 170, ly + 60, 4, lead["color"])
hline(M, ly + 196, W - 2 * M, RULE, 2)

# Grid: 6 stories, 3 columns x 2 rows.
cols, rows = 3, 2
cw = (W - 2 * M - 2 * 16) // cols
ch = 268
gy = ly + 212
for i, st in enumerate(STORIES[1:]):
    cx = M + (i % cols) * (cw + 16)
    cy = gy + (i // cols) * (ch + 16)
    rect(cx, cy, cw, 3, st["color"])
    tw = text_w(st["tag"], 2) + 14
    rect(cx, cy + 10, tw, 20, st["color"])
    draw_text(cx + 7, cy + 14, st["tag"], 2, WHITE, bold=True)
    ICONS[st["icon"]](cx + cw - 62, cy + 12, 1, st["color"])
    y = para(cx, cy + 40, st["head"], 3, INK, cw - 8, 26, bold=True)
    para(cx, y + 6, st["body"], 2, GREY, cw - 8, 20)

# Footer
fy = gy + 2 * ch + 16 + 8
hline(M, fy, W - 2 * M, RULE, 2)
center_text(fy + 10,
            "SOURCES: REUTERS, BBC, THE HINDU, THE NEW YORK TIMES  |  "
            "29 NOVEMBER 2026", 2, GREY)

# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += px[y * W * 3:(y + 1) * W * 3]
ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", ihdr)
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

outdir = "/output" if os.path.isdir("/output") and os.access("/output", os.W_OK) else "."
path = os.path.join(outdir, "entry.png")
with open(path, "wb") as f:
    f.write(png)
print("wrote", path, len(png), "bytes")
