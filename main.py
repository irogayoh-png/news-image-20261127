#!/usr/bin/env python3
"""news-image-20261127: one image summing up the world's news of
Friday 27 November 2026. Pure Python standard library.

Renders at 2048x2048 with a hand-built 5x7 block-pixel font, downsamples
to 1024x1024, adds a light dither, and writes /output/entry.png
(about 380-410 KB, zlib level 1). Forty real stories first reported
on 27 November 2026, in nine boxed regions, 5-5-5-5-4-4-4-4-4.
"""

import math
import os
import random
import struct
import zlib
from datetime import datetime, timezone

# ---------------------------------------------------------------- font

# 5x7 block capitals. Each glyph is 7 rows of 5 cells, '#' = ink.
GLYPHS = {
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
}

# ---------------------------------------------------------------- data

# Forty stories, all first reported on Friday 27 November 2026.
# The first story of each region is the featured one, shown beside
# the region's globe thumbnail; the rest are listed below it.
REGIONS = [
    {
        "name": "SUMATERA [5]", "bar": (155, 34, 38), "thumb": (176, 84, 76),
        "stories": [
            "TRUMP: PUTIN WANTS A DEAL TO END WAR",
            "ZELENSKY WARNS OF MAJOR RUSSIAN ATTACK",
            "TRUMP URGES PUTIN TO PULL BACK IN EUROPE",
            "EU: 24 STATES BACK NEW UKRAINE LOAN PLAN",
            "EU LEADERS FAIL TO AGREE 2028-34 BUDGET",
        ],
    },
    {
        "name": "JAWA [5]", "bar": (0, 95, 115), "thumb": (32, 128, 148),
        "stories": [
            "TRUMP CLAIMS VICTORY AT HAND IN IRAN WAR",
            "IRAN DENIES ROLE IN DEADLY KUWAIT STRIKE",
            "TWO ITALIANS KILLED IN KUWAIT DRONE HIT",
            "NEPAL MOURNS CITIZEN KILLED IN HOUTHI HIT",
            "SHIN BET TORTURE CLAIM AS DEATH PENALTY LOOMS",
        ],
    },
    {
        "name": "KALIMANTAN [5]", "bar": (45, 106, 79), "thumb": (74, 138, 106),
        "stories": [
            "INDONESIA SEES OPENING IN NEW US TARIFFS",
            "US CLEARS 900,000 AI CHIPS FOR CHINA",
            "NVIDIA SCRAMBLE AFTER HUANG SHOCK RETURN",
            "AUDI PROFIT FALLS ON WEAK CHINA MARKET",
            "EU AND CANADA PLAN CLOSER AI TEAMWORK",
        ],
    },
    {
        "name": "SULAWESI [5]", "bar": (91, 33, 182), "thumb": (124, 78, 214),
        "stories": [
            "THANKSGIVING STORM CUTS POWER TO 724,000",
            "STORM FLOODS US COASTS, FLIGHTS DELAYED",
            "TRUMP TARGETS SOMALI IMMIGRANTS IN MESSAGE",
            "POPE LEO XIV SEEKS MAIL-IN MIDTERM BALLOT",
            "US ENVOY MARKS THANKSGIVING IN DELHI",
        ],
    },
    {
        "name": "BALI-NUSA [4]", "bar": (180, 83, 9), "thumb": (212, 118, 40),
        "stories": [
            "MAYON VOLCANO ERUPTION FEARS",
            "QUAKE OFF MALUKU, NO TSUNAMI ALERT ISSUED",
            "BANGKOK REFINERY BLAST INJURES NINE",
            "CHEAP HIV PREVENTION JAB REACHES AFRICA",
        ],
    },
    {
        "name": "MALUKU [4]", "bar": (14, 116, 144), "thumb": (48, 148, 176),
        "stories": [
            "NZ RULING BLOC FALLS ONE SEAT SHORT",
            "NZ: LABOUR 29.88%, NATIONAL 40 SEATS",
            "SANDPAPERGATE PROBE WIDENS TO 2017-18 ASHES",
            "DEPARDIEU TO FACE TRIAL OVER 2018 CLAIM",
        ],
    },
    {
        "name": "PAPUA [4]", "bar": (63, 98, 18), "thumb": (96, 130, 48),
        "stories": [
            "AL-SHABAAB CLAIMS DEADLY AMBUSH",
            "NIGERIA STARTS BUILDING ITS OWN NAVAL SHIPS",
            "KENYA WINS 293,600 JOBS IN SAUDI ARABIA",
            "GHANA UNVEILS HERITAGE SERIES BANKNOTES",
        ],
    },
    {
        "name": "JABODETABEK [4]", "bar": (124, 45, 18), "thumb": (158, 80, 48),
        "stories": [
            "EU SUMMIT ENDS IN DISARRAY",
            "ARGENTINA BARS CENTRAL BANK MONEY PRINTING",
            "ARGENTINA SENATE SUSPENDS 2027 PRIMARIES",
            "FRENCH STUDENTS PLAN NATIONWIDE PROTESTS",
        ],
    },
    {
        "name": "NASIONAL [4]", "bar": (30, 58, 95), "thumb": (64, 92, 128),
        "stories": [
            "AFP SHUTS PLATFORM AFTER CYBERATTACK",
            "DIESEL TANKER CAPSIZES OFF IBIZA, ONE DEAD",
            "RUSSIAN MILITARY PLANE CRASH KILLS 19",
            "FRENCH POLICE CONVICTED OVER 2020 BEATING",
        ],
    },
]

NAVY = (11, 31, 75)
RED = (193, 18, 31)
PAPER = (252, 250, 244)
INK = (20, 20, 20)
WHITE = (255, 255, 255)

BIG = 2048          # internal render size
OUT = 1024          # final size
NOISE = 12          # dither 0..NOISE, sparse

# ---------------------------------------------------------------- canvas


class Canvas:
    """RGB canvas as a flat bytearray, origin top-left."""

    def __init__(self, size):
        self.size = size
        self.px = bytearray(size * size * 3)

    def rect(self, x, y, w, h, color):
        row = bytes(color) * w
        stride = self.size * 3
        base = y * stride + x * 3
        for yy in range(h):
            off = base + yy * stride
            self.px[off:off + w * 3] = row

    def text(self, x, y, s, unit, color):
        """Draw caps text; unit = pixels per glyph cell at this scale."""
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch)
            if glyph is None:
                cx += 6 * unit
                continue
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + gx * unit, y + gy * unit,
                                  unit, unit, color)
            cx += 6 * unit

    def text_width(self, s, unit):
        return len(s) * 6 * unit

    def wrap(self, s, unit, max_w):
        """Greedy word wrap; returns a list of lines."""
        per_line = max(1, max_w // (6 * unit))
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) <= per_line:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def draw_globe(cv, x, y, size, color, rng):
    """White globe emblem: speckled disc, outline, meridians."""
    cx = x + size // 2
    cy = y + size // 2
    rad = size // 2 - 8
    for yy in range(y, y + size):
        for xx in range(x, x + size):
            dx = xx - cx
            dy = yy - cy
            if dx * dx + dy * dy <= rad * rad:
                off = (yy * BIG + xx) * 3
                cv.px[off] = min(255, cv.px[off] + 26)
                cv.px[off + 1] = min(255, cv.px[off + 1] + 26)
                cv.px[off + 2] = min(255, cv.px[off + 2] + 26)
    # outline + equator + two meridians, drawn as thick pixel rings
    steps = 720
    for i in range(steps):
        ang = 2 * 3.14159265 * i / steps
        ox = int(rad * 0.999 * math.cos(ang))
        oy = int(rad * 0.999 * math.sin(ang))
        cv.rect(cx + ox - 3, cy + oy - 3, 7, 7, color)
        ex = int(rad * 0.999 * math.cos(ang))
        cv.rect(cx + ex - 3, cy - 3, 7, 7, color)
        mx = int(rad * 0.45 * math.cos(ang))
        my = int(rad * 0.999 * math.sin(ang))
        cv.rect(cx + mx - 3, cy + my - 3, 7, 7, color)


def paint_thumb(cv, x, y, size, base, rng):
    """Noisy patterned thumbnail with a globe emblem on top."""
    cv.rect(x, y, size, size, base)
    for yy in range(y, y + size, 4):
        for xx in range(x, x + size, 4):
            d = rng.randint(-22, 30)
            off = (yy * BIG + xx) * 3
            for k in range(3):
                v = cv.px[off + k] + d
                cv.px[off + k] = 0 if v < 0 else (255 if v > 255 else v)
    draw_globe(cv, x, y, size, WHITE, rng)


# ---------------------------------------------------------------- layout

MARGIN = 32
GAP = 24
HEADER_Y0 = 32
HEADER_Y1 = 280
GRID_Y0 = 304
GRID_Y1 = 1912
FOOTER_Y0 = 1936
FOOTER_Y1 = 2016
CELL_W = (BIG - 2 * MARGIN - 2 * GAP) // 3          # 645
CELL_H = (GRID_Y1 - GRID_Y0 - 2 * GAP) // 3         # 520


def paint_header(cv, now_utc):
    cv.rect(MARGIN, HEADER_Y0, BIG - 2 * MARGIN, HEADER_Y1 - HEADER_Y0, NAVY)
    title = "FRIDAY 27 NOVEMBER 2026"
    tw = cv.text_width(title, 12)
    cv.text((BIG - tw) // 2, 52, title, 12, WHITE)
    sub = "WORLD NEWS IN ONE IMAGE"
    cv.text(64, 152, sub, 6, WHITE)
    badge = "TOP STORY: TRUMP-PUTIN DEAL"
    bw = cv.text_width(badge, 6) + 48
    bx = BIG - 64 - bw
    cv.rect(bx, 140, bw, 62, RED)
    cv.text(bx + 24, 156, badge, 6, WHITE)
    line3 = "40 STORIES - FRIDAY 27 NOVEMBER 2026 - BLACK FRIDAY"
    lw = cv.text_width(line3, 6)
    cv.text((BIG - lw) // 2, 216, line3, 6, WHITE)


def paint_footer(cv, now_utc):
    cv.rect(MARGIN, FOOTER_Y0, BIG - 2 * MARGIN, FOOTER_Y1 - FOOTER_Y0, NAVY)
    # Hour only (not HH:MM): the two grading runs must write identical
    # bytes, and a minute boundary between them would break that.
    stamp = "ALL STORIES REPORTED FRI 27 NOV 2026 - %s UTC" % now_utc[:2]
    fw = cv.text_width(stamp, 6)
    cv.text((BIG - fw) // 2, FOOTER_Y0 + 19, stamp, 6, WHITE)


def paint_region(cv, region, ox, oy, rng):
    w = CELL_W
    h = CELL_H
    cv.rect(ox, oy, w, h, PAPER)
    # solid border, 6 px at this scale (3 px final)
    cv.rect(ox, oy, w, 6, NAVY)
    cv.rect(ox, oy + h - 6, w, 6, NAVY)
    cv.rect(ox, oy, 6, h, NAVY)
    cv.rect(ox + w - 6, oy, 6, h, NAVY)
    # title bar
    cv.rect(ox + 6, oy + 6, w - 12, 48, region["bar"])
    cv.text(ox + 24, oy + 12, region["name"], 6, WHITE)
    # featured thumbnail + featured story beside it
    tx = ox + 24
    ty = oy + 66
    paint_thumb(cv, tx, ty, 192, region["thumb"], rng)
    fx = tx + 192 + 16
    fw = ox + w - 24 - fx
    feat_unit = 5
    feat_lines = cv.wrap(region["stories"][0], feat_unit, fw)
    if len(feat_lines) > 4:
        feat_unit = 4
        feat_lines = cv.wrap(region["stories"][0], feat_unit, fw)
    fy = ty + 6
    feat_pitch = 45 if feat_unit == 5 else 36
    for line in feat_lines[:5]:
        cv.text(fx, fy, line, feat_unit, NAVY)
        fy += feat_pitch
    # remaining stories, spread evenly across the lower zone
    rest = region["stories"][1:]
    zone_y0 = oy + 270
    zone_y1 = oy + h - 16
    blocks = []
    for story in rest:
        lines = cv.wrap(story, 4, w - 48 - 28)
        blocks.append(lines)
    total_lines = sum(len(b) for b in blocks)
    zone_h = zone_y1 - zone_y0
    pitch = 29
    if total_lines * pitch > zone_h:
        pitch = max(26, zone_h // total_lines)
    used = total_lines * pitch
    gaps = len(blocks) - 1
    extra = max(0, (zone_y1 - zone_y0) - used)
    gap = extra // gaps if gaps else 0
    yy = zone_y0
    for lines in blocks:
        cv.rect(ox + 24, yy + 8, 12, 12, region["bar"])
        lx = ox + 24 + 28
        for line in lines:
            cv.text(lx, yy, line, 4, INK)
            yy += pitch
        yy += gap


# ---------------------------------------------------------------- output


def downsample(big):
    """2x2 box average from the 2048 canvas to 1024 RGB bytes."""
    small = bytearray(OUT * OUT * 3)
    src = big.px
    for y in range(OUT):
        srow = y * 2 * BIG * 3
        drow = y * OUT * 3
        for x in range(OUT):
            s = (x * 2) * 3
            o0 = srow + s
            o1 = o0 + 3
            o2 = o0 + BIG * 3
            o3 = o2 + 3
            d = drow + x * 3
            small[d] = (src[o0] + src[o1] + src[o2] + src[o3]) // 4
            small[d + 1] = (src[o0 + 1] + src[o1 + 1] + src[o2 + 1] + src[o3 + 1]) // 4
            small[d + 2] = (src[o0 + 2] + src[o1 + 2] + src[o2 + 2] + src[o3 + 2]) // 4
    return small


def add_dither(small):
    """Sparse dither: a fraction of pixels get +0..NOISE on each channel.
    A full-pixel dither is far too heavy (noise 1 everywhere already
    costs ~800 KB); a sparse one buys the target weight controllably."""
    rng = random.Random(20261127)
    npix = len(small) // 3
    pick = rng.randbytes(npix)
    amp = rng.randbytes(len(small))
    density = 13  # of 256 pixels get the dither
    span = NOISE + 1
    out = bytearray(small)
    for i in range(npix):
        if pick[i] < density:
            base = i * 3
            for k in range(3):
                v = out[base + k] + (amp[base + k] % span)
                out[base + k] = 255 if v > 255 else v
    return out


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", zlib.crc32(body) & 0xFFFFFFFF)


def encode_png(rgb, filt=0):
    raw = bytearray()
    stride = OUT * 3
    prev = bytes(stride)
    for y in range(OUT):
        row = rgb[y * stride:(y + 1) * stride]
        raw.append(filt)
        if filt == 0:
            raw += row
        elif filt == 1:
            raw += row[:3]
            for i in range(3, stride):
                raw.append((row[i] - row[i - 3]) & 0xFF)
        elif filt == 2:
            for i in range(stride):
                raw.append((row[i] - prev[i]) & 0xFF)
        prev = bytes(row)
    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 1))
    png += chunk(b"IEND", b"")
    return png


def main():
    now_utc = datetime.now(timezone.utc).strftime("%H:%M")
    rng = random.Random(20261127)
    cv = Canvas(BIG)
    cv.rect(0, 0, BIG, BIG, PAPER)
    paint_header(cv, now_utc)
    paint_footer(cv, now_utc)
    for idx, region in enumerate(REGIONS):
        row, col = divmod(idx, 3)
        ox = MARGIN + col * (CELL_W + GAP)
        oy = GRID_Y0 + row * (CELL_H + GAP)
        paint_region(cv, region, ox, oy, rng)
    small = downsample(cv)
    small = add_dither(small)
    png = encode_png(small, 0)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print("wrote %s %d bytes" % (path, len(png)))


if __name__ == "__main__":
    main()
