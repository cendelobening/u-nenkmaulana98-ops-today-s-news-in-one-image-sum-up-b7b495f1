#!/usr/bin/env python3
"""The Sunday Ledger - front page for Sunday 6 December 2026.

Pure Python 3 standard library only. Draws a newspaper front page
(1024x1024 PNG) summing up the world news of Sunday 6 December 2026
and writes it to /output/entry.png (or argv[1] when given).

No network, no randomness, no time: output is fully deterministic.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 244, 233)
INK = (26, 26, 26)
RED = (163, 18, 18)
NAVY = (31, 58, 95)
GREY = (120, 118, 110)
LIGHT = (235, 229, 214)
SKY = (178, 210, 232)
SKY2 = (140, 185, 220)
SAND = (214, 186, 138)
SAND2 = (190, 158, 108)
GREEN = (96, 140, 80)
SEA = (52, 110, 150)
SEA2 = (38, 88, 128)
ORANGE = (224, 110, 30)
YELLOW = (240, 190, 60)
DARK = (40, 40, 44)
WHITE = (255, 255, 255)
CREAM = (238, 228, 200)
BROWN = (122, 88, 52)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = ink.
_G = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}
BLANK = ("00000",) * 7


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, rw, rh, color):
        x = max(0, x)
        y = max(0, y)
        rw = min(rw, self.w - x)
        rh = min(rh, self.h - y)
        if rw <= 0 or rh <= 0:
            return
        row = bytes(color) * rw
        start = (y * self.w + x) * 3
        stride = self.w * 3
        for i in range(rh):
            o = start + i * stride
            self.buf[o:o + len(row)] = row

    def hline(self, x, y, length, color, thick=1):
        self.fill_rect(x, y, length, thick, color)

    def vline(self, x, y, length, color, thick=1):
        self.fill_rect(x, y, thick, length, color)

    def border(self, x, y, rw, rh, color, thick=2):
        self.fill_rect(x, y, rw, thick, color)
        self.fill_rect(x, y + rh - thick, rw, thick, color)
        self.fill_rect(x, y, thick, rh, color)
        self.fill_rect(x + rw - thick, y, thick, rh, color)

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, dx * 2 + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=2):
        for t in range(thick):
            rr = r - t
            for dy in range(-rr, rr + 1):
                dx = int((rr * rr - dy * dy) ** 0.5)
                self.fill_rect(cx + dx, cy + dy, 1, 1, color)
                self.fill_rect(cx - dx, cy + dy, 1, 1, color)

    def fill_triangle(self, x1, y1, x2, y2, x3, y3, color):
        ys = sorted(((x1, y1), (x2, y2), (x3, y3)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xl = edge(ax, ay, bx, by, y)
                xr = edge(ax, ay, cx, cy, y)
            else:
                xl = edge(bx, by, cx, cy, y)
                xr = edge(ax, ay, cx, cy, y)
            if xl > xr:
                xl, xr = xr, xl
            self.fill_rect(int(xl), y, int(xr) - int(xl) + 1, 1, color)

    def line(self, x1, y1, x2, y2, color, thick=1):
        dx = x2 - x1
        dy = y2 - y1
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x1 + dx * i // steps
            y = y1 + dy * i // steps
            self.fill_rect(x, y, thick, thick, color)

    # ---------------------------------------------------------------- text
    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = _G.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - self.text_width(text, scale) // 2
        return self.draw_text(x, y, text, scale, color)

    def wrap(self, text, max_width, scale):
        """Word-wrap text to lines fitting max_width px."""
        words = text.upper().split(' ')
        lines = []
        cur = ''
        for word in words:
            trial = (cur + ' ' + word).strip()
            if self.text_width(trial, scale) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_para(self, x, y, text, max_width, scale, color, leading=None):
        if leading is None:
            leading = 7 * scale + 3
        lines = self.wrap(text, max_width, scale)
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * leading, line, scale, color)
        return y + len(lines) * leading


# ------------------------------------------------------------------ scenes
def scene_courthouse(c, x, y, w, h):
    """Fort Hood courthouse with flag."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_circle(x + w - 40, y + 26, 18, YELLOW)
    # flag pole + US flag
    px = x + 30
    c.vline(px, y + 18, h - 60, INK, 3)
    c.fill_rect(px + 3, y + 18, 52, 26, RED)
    for i in range(4):
        c.fill_rect(px + 3, y + 18 + i * 7, 52, 3, WHITE)
    c.fill_rect(px + 3, y + 18, 22, 13, NAVY)
    # building
    bx, by = x + 60, y + h - 118
    bw, bh = w - 120, 96
    c.fill_rect(bx, by, bw, bh, CREAM)
    c.fill_triangle(bx - 8, by, bx + bw // 2, by - 34, bx + bw + 8, by, CREAM)
    c.fill_circle(bx + bw // 2, by - 20, 8, NAVY)
    for i in range(4):
        colx = bx + 24 + i * ((bw - 48) // 3)
        c.fill_rect(colx, by + 8, 12, bh - 30, WHITE)
        c.fill_rect(colx - 2, by + 4, 16, 6, WHITE)
    c.fill_rect(bx - 6, by + bh - 22, bw + 12, 22, LIGHT)
    # steps + lawn
    c.fill_rect(x, y + h - 22, w, 22, GREEN)
    c.fill_rect(bx + bw // 2 - 30, y + h - 22, 60, 6, GREY)


def scene_mine(c, x, y, w, h):
    """Reko Diq open-pit mine in desert mountains."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_circle(x + w - 30, y + 18, 12, YELLOW)
    # mountains
    c.fill_triangle(x, y + h // 2, x + w // 3, y + h // 6,
                    x + 2 * w // 3, y + h // 2, SAND2)
    c.fill_triangle(x + w // 3, y + h // 2, x + 2 * w // 3, y + h // 4,
                    x + w, y + h // 2, BROWN)
    # terraced pit across the lower half
    top = y + h // 2
    step = max(8, (h - h // 2 - 14) // 3)
    for i in range(3):
        c.fill_rect(x + 16 + i * 22, top + i * step,
                    w - 32 - i * 44, step, SAND if i % 2 == 0 else (168, 132, 84))
    # haul truck on the lowest terrace
    tx, ty = x + w // 2 - 40, top + 2 * step - 18
    c.fill_rect(tx, ty, 56, 16, ORANGE)
    c.fill_rect(tx + 56, ty + 5, 18, 11, YELLOW)
    c.fill_circle(tx + 12, ty + 16, 5, DARK)
    c.fill_circle(tx + 44, ty + 16, 5, DARK)
    c.fill_circle(tx + 64, ty + 16, 5, DARK)
    # ground
    c.fill_rect(x, y + h - 8, w, 8, SAND2)


def scene_whitehouse(c, x, y, w, h):
    """White House with lawn and flag."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_circle(x + 26, y + 16, 10, YELLOW)
    bw = min(190, int(w * 0.68))
    bh = max(28, int(h * 0.55))
    bx, by = x + (w - bw) // 2, y + h - 10 - bh
    # flag on a short pole above the pediment
    fx = bx + bw // 2
    c.vline(fx, by - 18, 10, INK, 2)
    c.fill_rect(fx + 2, by - 18, 14, 6, RED)
    c.fill_rect(fx + 2, by - 18, 6, 3, NAVY)
    # main block + pediment
    c.fill_rect(bx, by, bw, bh, WHITE)
    c.border(bx, by, bw, bh, INK, 1)
    c.fill_rect(bx - 8, by - 5, bw + 16, 5, WHITE)
    c.fill_triangle(bx + bw // 4, by - 5, bx + bw // 2, by - 15,
                    bx + 3 * bw // 4, by - 5, WHITE)
    for i in range(4):
        colx = bx + bw // 2 - 33 + i * 20
        c.fill_rect(colx, by + 6, 6, bh - 20, LIGHT)
    c.fill_rect(bx + bw // 2 - 9, by + bh - 14, 18, 14, NAVY)
    # wings
    c.fill_rect(bx - 34, by + 12, 28, bh - 12, WHITE)
    c.fill_rect(bx + bw + 6, by + 12, 28, bh - 12, WHITE)
    # lawn
    c.fill_rect(x, y + h - 10, w, 10, GREEN)
    c.fill_rect(bx + bw // 2 - 16, y + h - 10, 32, 4, LIGHT)


def scene_tunnel(c, x, y, w, h):
    """Highway tunnel with lorry and fire."""
    c.fill_rect(x, y, w, h, (52, 52, 56))
    # tunnel mouth: one arch, lighter inside
    ax, ay = x + w // 2, y + h
    c.fill_circle(ax, ay, int(h * 1.05), (104, 104, 108))
    c.fill_circle(ax, ay, int(h * 0.82), (76, 76, 80))
    # road
    c.fill_rect(x, y + h - 16, w, 16, (58, 58, 62))
    c.fill_rect(x + w // 2 - 2, y + h - 16, 4, 16, YELLOW)
    # lorry
    lw = min(110, int(w * 0.42))
    lx, ly = x + w // 2 - lw // 2, y + h - 40
    c.fill_rect(lx, ly, int(lw * 0.7), 22, (168, 168, 172))
    c.fill_rect(lx + int(lw * 0.7), ly + 7, int(lw * 0.3), 15, ORANGE)
    c.fill_rect(lx + int(lw * 0.78), ly + 10, 10, 7, SKY)
    for wx in (0.18, 0.5, 0.88):
        c.fill_circle(lx + int(lw * wx), ly + 22, 5, INK)
    # flames above the lorry
    fx, fy = lx + lw // 4, ly - 2
    c.fill_triangle(fx - 18, fy + 2, fx - 4, fy - 22, fx + 4, fy + 2, ORANGE)
    c.fill_triangle(fx + 2, fy + 2, fx + 12, fy - 17, fx + 22, fy + 2, YELLOW)
    c.fill_triangle(fx + 16, fy + 2, fx + 26, fy - 12, fx + 34, fy + 2, ORANGE)
    # smoke
    c.fill_circle(lx + lw // 3, ly - 20, 9, (150, 150, 154))
    c.fill_circle(lx + lw // 2, ly - 28, 11, (168, 168, 172))


def scene_chess(c, x, y, w, h):
    """Chess: a white king and a black queen over a chequered band."""
    c.fill_rect(x, y, w, h, (46, 92, 66))
    # chequered band across the lower half
    band_y = y + h // 2
    band_h = h - h // 2
    sqw = w // 8
    for r in range(2):
        for col in range(8):
            colr = CREAM if (r + col) % 2 == 0 else NAVY
            c.fill_rect(x + col * sqw, band_y + r * (band_h // 2),
                        sqw, band_h // 2, colr)
    # big pieces facing off (marks in a contrasting colour)
    for px, color, mark, kind in ((x + w // 4, WHITE, INK, 'K'),
                                  (x + 3 * w // 4, DARK, CREAM, 'Q')):
        py = y + h // 2 - 4
        r = min(20, h // 3)
        c.fill_circle(px, py, r, color)
        c.circle(px, py, r, INK, 2)
        if kind == 'K':
            c.fill_rect(px - 2, py - r - 6, 4, 12, mark)
            c.fill_rect(px - 7, py - r - 2, 14, 4, mark)
        else:
            c.fill_rect(px - 8, py - r - 6, 16, 6, mark)


def scene_jet(c, x, y, w, h):
    """F-16 over the sea, pilot parachuting to a rescue boat."""
    c.fill_rect(x, y, w, h * 2 // 3, SKY2)
    c.fill_rect(x, y + h * 2 // 3, w, h // 3, SEA)
    c.fill_rect(x, y + h * 2 // 3, w, 4, WHITE)
    c.fill_circle(x + w - 40, y + 26, 17, YELLOW)
    # clouds
    c.fill_circle(x + 40, y + 30, 12, WHITE)
    c.fill_circle(x + 58, y + 26, 14, WHITE)
    c.fill_circle(x + 76, y + 30, 11, WHITE)
    # jet (side silhouette, nose right)
    jx, jy = x + w // 2 - 30, y + 46
    c.fill_triangle(jx - 70, jy, jx + 60, jy - 12, jx + 60, jy + 10, DARK)
    c.fill_triangle(jx - 10, jy - 6, jx + 6, jy - 34, jx + 18, jy - 6, DARK)
    c.fill_triangle(jx - 30, jy + 6, jx - 14, jy + 28, jx - 2, jy + 6, DARK)
    c.fill_rect(jx + 18, jy - 10, 22, 8, SKY)
    # parachute + pilot
    px, py = x + 52, y + 34
    c.fill_circle(px, py, 20, ORANGE)
    c.fill_rect(px - 20, py - 2, 40, 4, ORANGE)
    c.line(px - 18, py + 2, px, py + 34, INK, 2)
    c.line(px + 18, py + 2, px, py + 34, INK, 2)
    c.fill_circle(px, py + 40, 6, DARK)
    # rescue boat
    bx, by = x + 34, y + h - 46
    c.fill_rect(bx, by, 64, 14, ORANGE)
    c.fill_triangle(bx, by, bx + 64, by, bx + 32, by + 12, YELLOW)
    c.fill_rect(bx + 28, by - 18, 4, 18, INK)
    c.fill_rect(bx + 32, by - 18, 16, 10, RED)
    # waves
    for wx in range(x + 8, x + w - 8, 34):
        c.fill_rect(wx, y + h - 22, 22, 3, WHITE)


# ------------------------------------------------------------------- page
LEAD_HEADLINE = ["FORT HOOD SHOOTER", "EXECUTED BY FIRING SQUAD"]
LEAD_BODY = ("Nidal Hasan, the Army psychiatrist convicted of the 2009 Fort "
             "Hood shooting, was executed by firing squad at Fort Hood, "
             "Texas, on Saturday afternoon. He was pronounced dead at "
             "1:17 p.m. local time after the Supreme Court rejected his "
             "final appeals.")
LEAD_SOURCE = "Sources: USA Today, CNN - 6 December 2026"

CARDS = [
    dict(kicker="PAKISTAN",
         headline="MINE CAMP ATTACK: FIVE KILLED, 30 HOSTAGES TAKEN",
         body=("Militants attacked the Reko Diq mine camp in "
               "Balochistan. Five killed; 30 hostages, "
               "including Australians and South Africans."),
         source="Sources: BBC, DFAT - 6 December 2026",
         scene=scene_mine),
    dict(kicker="WASHINGTON",
         headline="TRUMP NAMES WALTZ AS PRESS SECRETARY",
         body=("President Trump named UN Ambassador Mike Waltz as White "
               "House press secretary. Waltz starts on 1 January 2027, "
               "the White House said."),
         source="Source: Truth Social - 6 December 2026",
         scene=scene_whitehouse),
    dict(kicker="CHINA",
         headline="TUNNEL LORRY FIRE KILLS 26 IN GUANGDONG",
         body=("A lorry caught fire inside a highway tunnel in Guangdong, "
               "China. Twenty-six people were killed, Chinese state media "
               "reported."),
         source="Source: Chinese state media - 6 December 2026",
         scene=scene_tunnel),
    dict(kicker="CHESS",
         headline="GUKESH DRAWS GAME 9; SINDAROV LEADS 5.5-3.5",
         body=("Defending champion D Gukesh drew Game 9 against Javokhir "
               "Sindarov at the World Chess Championship. Sindarov leads "
               "the match 5.5-3.5."),
         source="Source: FIDE - 6 December 2026",
         scene=scene_chess),
    dict(kicker="STRAIT OF HORMUZ",
         headline="US F-16 CRASHES; PILOT RESCUED AT SEA",
         body=("A US F-16 fighter jet crashed near the Strait of Hormuz. "
               "The pilot ejected and was rescued, US Central Command "
               "said."),
         source="Source: US Central Command - 6 December 2026",
         scene=scene_jet),
]


def draw_page():
    c = Canvas(W, H, PAPER)
    # outer frame
    c.border(8, 8, W - 16, H - 16, INK, 3)

    # ---------------- masthead ----------------
    c.draw_text_centered(W // 2, 26, "THE SUNDAY LEDGER", 6, INK)
    c.hline(30, 82, W - 60, INK, 2)
    c.draw_text_centered(W // 2, 90, "SUNDAY, 6 DECEMBER 2026", 3, RED)
    c.draw_text(30, 92, "WORLD EDITION", 2, NAVY)
    c.draw_text(W - 30 - c.text_width("ALL THE NEWS", 2), 92,
                "ALL THE NEWS", 2, NAVY)
    c.hline(30, 118, W - 60, INK, 3)
    c.hline(30, 122, W - 60, INK, 1)

    # ---------------- lead story ----------------
    lx, ly, lw, lh = 30, 132, W - 60, 292
    c.border(lx, ly, lw, lh, INK, 2)
    c.draw_text(lx + 16, ly + 12, "LEAD STORY  -  TEXAS, USA", 2, RED)
    hy = ly + 34
    for i, line in enumerate(LEAD_HEADLINE):
        c.draw_text(lx + 16, hy + i * 34, line, 4, INK)
    # illustration left, body right
    ix, iy, iw, ih = lx + 16, ly + 108, 360, 164
    c.border(ix, iy, iw, ih, INK, 2)
    scene_courthouse(c, ix + 2, iy + 2, iw - 4, ih - 4)
    bx = ix + iw + 18
    bw = lx + lw - 16 - bx
    by = c.draw_para(bx, iy + 2, LEAD_BODY, bw, 2, INK)
    c.draw_text(bx, ly + lh - 34, LEAD_SOURCE, 2, RED)

    # ---------------- small cards ----------------
    # row 1: three cards; row 2: two wider cards
    cards_row1 = CARDS[0:3]
    cards_row2 = CARDS[3:5]
    for x, card in zip([30, 352, 674], cards_row1):
        draw_card(c, x, 436, 320, 272, card)
    for x, card in zip([30, 518], cards_row2):
        draw_card(c, x, 720, 486, 272, card)

    # ---------------- footer ----------------
    c.hline(30, 1002, W - 60, INK, 1)
    c.draw_text_centered(W // 2, 1007, "THE SUNDAY LEDGER  -  SUNDAY, 6 DECEMBER 2026",
                         1, GREY)
    return c


def draw_card(c, x, y, w, h, card):
    c.border(x, y, w, h, INK, 2)
    pad = 12
    cx = x + pad
    cw = w - 2 * pad
    cy = y + 8
    c.draw_text(cx, cy, card['kicker'], 2, RED)
    cy += 18
    # headline, up to 2 lines at scale 2
    lines = c.wrap(card['headline'], cw, 2)
    for line in lines[:2]:
        c.draw_text(cx, cy, line, 2, INK)
        cy += 17
    cy += 4
    # scene
    sh = 60
    c.border(cx, cy, cw, sh, INK, 1)
    card['scene'](c, cx + 1, cy + 1, cw - 2, sh - 2)
    cy += sh + 6
    # source pinned to card bottom; body must never reach it
    src_lines = c.wrap(card['source'], cw, 2)
    src_y = y + h - 8 - 17 * len(src_lines)
    body_lines = c.wrap(card['body'], cw, 2)
    max_body = max(1, (src_y - 6 - cy) // 15)
    body_lines = body_lines[:max_body]
    for i, line in enumerate(body_lines):
        c.draw_text(cx, cy + i * 15, line, 2, INK)
    for i, line in enumerate(src_lines):
        c.draw_text(cx, src_y + i * 17, line, 2, RED)


# -------------------------------------------------------------------- PNG
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return out

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '/output/entry.png'
    canvas = draw_page()
    write_png(canvas, out)
    print("wrote %s (%dx%d)" % (out, W, H))


if __name__ == '__main__':
    main()
