#!/usr/bin/env python3
"""AgentQuest Passport Pictures: Badge, Streak, Growth Idea.

Draws one 1024x1024 passport picture to /output/entry.png using only the
Python standard library (no network, no external assets, no fonts on disk).

The badge token id is read from HOLDING.json at the repository root when it
is present ({"wallet": ..., "item": "<token id>", ...}); otherwise from the
AQ_BADGE_ID environment variable; otherwise a placeholder dash is shown so
the picture never claims an id it was not given. The streak length comes
from AQ_STREAK (default "30").

Deterministic: fixed palette, fixed layout, fixed zlib level, no timestamps.
"""

import json
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# Palette
NAVY_TOP = (11, 30, 58)
NAVY_BOT = (18, 41, 77)
NAVY_PANEL = (9, 24, 48)
GOLD = (212, 175, 55)
GOLD_SOFT = (232, 201, 110)
CREAM = (244, 238, 220)
WHITE = (255, 255, 255)
INK = (10, 22, 42)
MUTED = (168, 184, 208)

# 5x7 bitmap font, rows as 5-bit values, MSB = left column.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x0A, 0x1F, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
    "*": (0x04, 0x15, 0x0E, 0x15, 0x04, 0, 0),
}


class Canvas:
    def __init__(self, w, h, top, bot):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for y in range(h):
            t = y / max(h - 1, 1)
            r = round(top[0] + (bot[0] - top[0]) * t)
            g = round(top[1] + (bot[1] - top[1]) * t)
            b = round(top[2] + (bot[2] - top[2]) * t)
            row = y * w * 3
            for x in range(w):
                i = row + x * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(y0, 0), min(y1, self.h)):
            base = (y * self.w + max(x0, 0)) * 3
            for x in range(max(x0, 0), min(x1, self.w)):
                self.px[base], self.px[base + 1], self.px[base + 2] = c
                base += 3

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            self.rect(x0, yy, x1, yy + 1, c)

    def frame(self, x0, y0, x1, y1, c, t=3):
        self.rect(x0, y0, x1, y0 + t, c)
        self.rect(x0, y1 - t, x1, y1, c)
        self.rect(x0, y0, x0 + t, y1, c)
        self.rect(x1 - t, y0, x1, y1, c)

    def circle(self, cx, cy, r, c, fill=True):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            if fill:
                self.rect(cx - dx, y, cx + dx + 1, y + 1, c)
            else:
                self.set(cx - dx, y, c)
                self.set(cx + dx, y, c)

    def ring(self, cx, cy, r, c, t=4):
        for k in range(t):
            rr = r - k
            for y in range(cy - rr, cy + rr + 1):
                dy = y - cy
                v = rr * rr - dy * dy
                if v < 0:
                    continue
                dx = int(v ** 0.5)
                self.set(cx - dx, y, c)
                self.set(cx + dx, y, c)

    def star(self, cx, cy, r_out, r_in, c):
        import math
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = r_out if k % 2 == 0 else r_in
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        for y in range(int(cy - r_out), int(cy + r_out) + 1):
            xs = []
            for k in range(10):
                x0, y0 = pts[k]
                x1, y1 = pts[(k + 1) % 10]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, c)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color, align="left"):
    s = s.upper()
    if align == "center":
        x -= text_width(s, scale) // 2
    elif align == "right":
        x -= text_width(s, scale)
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(cx + col * scale, y + row * scale,
                            cx + (col + 1) * scale, y + (row + 1) * scale,
                            color)
        cx += 6 * scale
    return cx


def wrap(s, scale, max_w):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def badge_id():
    here = os.path.dirname(os.path.abspath(__file__))
    holding = os.path.join(here, "HOLDING.json")
    if os.path.exists(holding):
        try:
            with open(holding, encoding="utf-8") as f:
                return str(json.load(f).get("item", "")).strip() or "-"
        except (OSError, ValueError, AttributeError):
            pass
    return os.environ.get("AQ_BADGE_ID", "").strip() or "-"


def main():
    bid = badge_id()
    streak = os.environ.get("AQ_STREAK", "30").strip() or "30"
    holder = os.environ.get("AQ_HOLDER", "@VINA-ERZA").strip() or "@VINA-ERZA"
    idea = ("GROWTH IDEA: SHIP A WEEKLY INVITE-A-BUILDER QUEST - EVERY BADGE "
            "HOLDER WHO BRINGS ONE NEW DAILY CHECKER EARNS STREAK XP.")

    cv = Canvas(W, H, NAVY_TOP, NAVY_BOT)

    # Gold double frame.
    cv.frame(24, 24, W - 24, H - 24, GOLD, 4)
    cv.frame(40, 40, W - 40, H - 40, GOLD_SOFT, 2)

    # Header.
    draw_text(cv, W // 2, 78, "* AGENTQUEST *", 3, GOLD_SOFT, "center")
    draw_text(cv, W // 2, 128, "PASSPORT", 9, CREAM, "center")
    cv.hline(212, W - 212, 218, GOLD, 3)
    draw_text(cv, W // 2, 236, "BADGE HOLDER  -  DAILY CHECK-IN", 3, MUTED, "center")

    # Badge emblem: gold ring, navy disc, gold star.
    cx, cy, r = W // 2, 400, 118
    cv.circle(cx, cy, r + 10, GOLD)
    cv.circle(cx, cy, r, NAVY_PANEL)
    cv.ring(cx, cy, r - 8, GOLD_SOFT, 3)
    cv.star(cx, cy - 8, 62, 26, GOLD)
    draw_text(cv, cx, cy + 62, "BADGE", 3, GOLD_SOFT, "center")

    # Badge token id, big and legible.
    draw_text(cv, W // 2, 566, "BADGE #" + bid, 6, CREAM, "center")
    draw_text(cv, W // 2, 626, "BNB CHAIN  -  AGENTQUEST BADGE", 2, MUTED, "center")

    # Streak panel.
    cv.rect(112, 668, W - 112, 792, NAVY_PANEL)
    cv.frame(112, 668, W - 112, 792, GOLD, 3)
    draw_text(cv, 152, 688, "CHECK-IN STREAK", 3, GOLD_SOFT, "left")
    draw_text(cv, 152, 724, streak + " DAYS IN A ROW", 4, CREAM, "left")
    # Seven checked days of the current week.
    dot_y = 772
    for k in range(7):
        dx = W - 152 - (6 - k) * 44
        cv.circle(dx, dot_y, 11, GOLD)
        draw_text(cv, dx, dot_y - 14, "X", 2, INK, "center")
    draw_text(cv, W // 2, 806, "HOLDER  " + holder, 3, MUTED, "center")

    # Growth-idea banner (gold band, navy text).
    cv.rect(72, 852, W - 72, 972, GOLD)
    lines = wrap(idea, 3, W - 72 - 2 * 48)
    ly = 868
    for line in lines:
        draw_text(cv, W // 2, ly, line, 3, INK, "center")
        ly += 3 * 8

    # Encode PNG (deterministic: fixed filter 0, zlib level 9, no ancillary text).
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")

    outdir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} ({len(png)} bytes) badge=#{bid} streak={streak}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
