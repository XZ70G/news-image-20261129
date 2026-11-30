#!/usr/bin/env python3
"""Draw a one-page newspaper front page summing up 29 November 2026.

Standard library only. Reads nothing but this file, writes one PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output). Deterministic: the same
bytes on every run.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 238)
INK = (22, 22, 26)
CRIMSON = (158, 27, 27)
CRIMSON_DK = (122, 18, 18)
NAVY = (24, 34, 56)
GREY = (112, 108, 100)
LIGHT = (238, 232, 220)
WHITE = (255, 255, 255)
GOLD = (214, 164, 32)
BLUE_PP = (46, 92, 170)
RED_PSOE = (198, 44, 40)
GREEN_VOX = (96, 160, 64)
GREY_OTH = (150, 146, 138)
SEA = (64, 120, 150)
SAND = (226, 205, 160)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 characters, '#' = ink.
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
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "\u2022": ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
    "\u00b7": ("00000", "00000", "00000", "01100", "00000", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
}

CHAR_W = 6  # glyph width + 1px tracking, in font units


def text_width(text, scale):
    return len(text) * CHAR_W * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            span = int((r * r - dy * dy) ** 0.5)
            for dx in range(-span, span + 1):
                self.set(cx + dx, cy + dy, color)

    def ring(self, cx, cy, r, color, t=2):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if (r - t) * (r - t) <= d2 <= r * r:
                    self.set(cx + dx, cy + dy, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_width, gap=2):
        """Wrapped paragraph; returns y just below the last line."""
        lh = 7 * scale + gap
        for line in wrap_text(s, max_width, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# --------------------------------------------------------------------- png
def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


# ------------------------------------------------------------- lead scene
def draw_spain_scene(c, x0, y0, x1, y1):
    """Parliament hemicycle over a ballot box, in the lead panel."""
    cx = (x0 + x1) // 2
    # pale sky wash
    c.fill_rect(x0, y0, x1 - x0, y1 - y0, (232, 226, 210))
    # hemicycle: three arcs of seats, PP blue / PSOE red / Vox green / grey
    seats = ([BLUE_PP] * 23 + [RED_PSOE] * 20 +
             [GREEN_VOX] * 9 + [GREY_OTH] * 8)
    import math
    radii = (46, 70, 94)
    per_arc = (14, 20, 26)
    idx = 0
    for arc, count in enumerate(per_arc):
        r = radii[arc]
        for k in range(count):
            frac = k / max(1, count - 1)
            ang = math.pi * (1.0 - frac)  # left to right over the top
            px = int(cx + r * 1.55 * math.cos(ang))
            py = int(y0 + 108 - r * math.sin(ang))
            color = seats[idx % len(seats)]
            idx += 1
            c.disc(px, py, 6, color)
            c.ring(px, py, 6, INK, 1)
    # ballot box with Spanish stripes
    bx0, bx1 = cx - 78, cx + 78
    by0, by1 = y0 + 190, y1 - 14
    c.fill_rect(bx0, by0, bx1 - bx0, 16, RED_PSOE)
    c.fill_rect(bx0, by0 + 16, bx1 - bx0, 26, GOLD)
    c.fill_rect(bx0, by0 + 42, bx1 - bx0, by1 - by0 - 42, RED_PSOE)
    c.rect(bx0, by0, bx1 - bx0, by1 - by0, INK, 2)
    # slot + ballot paper with a tick
    c.fill_rect(cx - 34, by0 - 8, 68, 8, INK)
    c.fill_rect(cx - 30, by0 - 52, 60, 46, WHITE)
    c.rect(cx - 30, by0 - 52, 60, 46, INK, 2)
    c.line(cx - 22, by0 - 30, cx - 8, by0 - 16, CRIMSON)
    c.line(cx - 8, by0 - 16, cx + 22, by0 - 46, CRIMSON)
    # caption under the scene
    c.text_center(cx, y1 - 2, "CONGRESS, MADRID", 1, GREY)


# ------------------------------------------------------------ grid icons
def icon_swiss(c, x, y):
    c.fill_rect(x, y, 34, 34, RED_PSOE)
    c.fill_rect(x + 14, y + 5, 6, 24, WHITE)
    c.fill_rect(x + 5, y + 14, 24, 6, WHITE)
    c.rect(x, y, 34, 34, INK, 1)


def icon_quake(c, x, y):
    # seismograph zigzag
    pts = [(0, 18), (6, 18), (10, 6), (14, 30), (18, 10), (22, 26),
           (26, 18), (34, 18)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        c.line(x + ax, y + ay, x + bx, y + by, INK)
    c.line(x, y + 32, x + 12, y + 32, INK)
    c.line(x + 22, y + 32, x + 34, y + 32, INK)


def icon_rotation(c, x, y):
    # two curved arrows chasing each other
    c.ring(x + 17, y + 17, 14, NAVY, 3)
    c.fill_rect(x + 26, y + 0, 8, 8, PAPER)
    c.disc(x + 30, y + 4, 4, NAVY)
    c.fill_rect(x + 0, y + 26, 8, 8, PAPER)
    c.disc(x + 4, y + 30, 4, NAVY)


def icon_port(c, x, y):
    # tanker hull, crane, smoke
    c.fill_rect(x + 2, y + 22, 30, 10, NAVY)
    c.line(x + 2, y + 22, x + 8, y + 14, NAVY)
    c.line(x + 32, y + 22, x + 26, y + 14, NAVY)
    c.line(x + 8, y + 4, x + 8, y + 22, INK)
    c.line(x + 8, y + 4, x + 20, y + 10, INK)
    c.disc(x + 24, y + 8, 4, GREY)
    c.disc(x + 28, y + 4, 3, GREY)


# ------------------------------------------------------------------ page
def build():
    c = Canvas(W, H, PAPER)
    c.rect(4, 4, W - 8, H - 8, INK, 3)

    # ---- masthead
    c.fill_rect(8, 8, W - 16, 96, CRIMSON)
    c.fill_rect(8, 100, W - 16, 4, GOLD)
    c.text_center(W // 2, 20, "THE DAILY GLOBE", 6, WHITE)
    c.text_center(W // 2, 68, "SUNDAY 29 NOVEMBER 2026", 3, WHITE)
    c.text(24, 44, "EST. 2026", 2, (255, 214, 180))
    c.text(W - 24 - text_width("ONE DAY, ONE PAGE", 2), 44,
           "ONE DAY, ONE PAGE", 2, (255, 214, 180))

    # ---- lead panel: Spain
    ly0, ly1 = 112, 420
    c.fill_rect(8, ly0, W - 16, ly1 - ly0, WHITE)
    c.rect(8, ly0, W - 16, ly1 - ly0, INK, 2)
    c.fill_rect(24, ly0 + 16, 144, 22, CRIMSON)
    c.text(30, ly0 + 20, "LEAD  SPAIN", 2, WHITE)
    c.text(24, ly0 + 48, "SPAIN SWINGS RIGHT", 4, INK)
    c.para(24, ly0 + 88,
           "Sanchez concedes as the PP and Vox win a majority.",
           2, CRIMSON_DK, 516, gap=2)
    c.para(24, ly0 + 132,
           "The People's Party takes 135 seats and Vox 52 - together "
           "187, past the 176 needed to govern. Pedro Sanchez concedes "
           "after eight years in power, as turnout hits 79.6%, the "
           "highest since 1982.",
           2, INK, 516, gap=3)
    c.para(24, ly0 + 236,
           "Vox, led by Santiago Abascal, more than doubles its 2023 "
           "result and is set to enter national government for the "
           "first time since Franco.",
           2, INK, 516, gap=3)
    draw_spain_scene(c, 560, ly0 + 12, 1000, ly1 - 12)

    # ---- 2x2 grid
    panels = [
        ("SWITZERLAND", "SWISS VOTE TO EASE ARMS EXPORTS",
         "Voters back easing the ban, 54.3% to 45.7%, letting Bern sell "
         "arms to 36 Western partners, even at war. Ukraine stays barred.",
         CRIMSON, icon_swiss),
        ("UNITED STATES", "LOS ANGELES SHAKEN BY M5.0 QUAKE",
         "The strongest tremor in 12 years strikes off Manhattan Beach. "
         "Glass shatters at LAX and a Delta jet aborts its landing. Over "
         "100 aftershocks follow; no one is hurt.",
         SEA, icon_quake),
        ("ISRAEL", "NETANYAHU OFFERS RIVAL FIRST TURN",
         "After a month of deadlock, Netanyahu offers Gadi Eisenkot the "
         "premiership first in a rotation deal. They meet for two hours "
         "in Tel Aviv; no deal yet. Eisenkot's deadline is Dec 6.",
         NAVY, icon_rotation),
        ("YEMEN / SAUDI ARABIA", "HOUTHIS CLAIM STRIKES DEEP IN SAUDI ARABIA",
         "The group says it hit Jeddah port and two gas plants in the "
         "east, plus targets in Riyadh. Riyadh has not confirmed it. A "
         "Saudi-led coalition struck the Yemeni port of Ras Isa.",
         (120, 90, 20), icon_port),
    ]
    gx = (8, 516)
    gy = (428, 592)
    gw, gh = 500, 156
    for i, (kicker, head, deck, accent, icon) in enumerate(panels):
        x = gx[i % 2]
        y = gy[i // 2]
        c.fill_rect(x, y, gw, gh, WHITE)
        c.rect(x, y, gw, gh, INK, 2)
        c.fill_rect(x, y, gw, 5, accent)
        c.text(x + 16, y + 16, kicker, 2, accent)
        icon(c, x + gw - 52, y + 14)
        y2 = c.para(x + 16, y + 40, head, 2, INK, gw - 80, gap=2)
        c.para(x + 16, y2 + 4, deck, 2, INK, gw - 32, gap=2)

    # ---- chart band: Spain seats + Falklands panel
    cy0, cy1 = 748, 884
    c.fill_rect(8, cy0, W - 16, cy1 - cy0, WHITE)
    c.rect(8, cy0, W - 16, cy1 - cy0, INK, 2)
    c.text(24, cy0 + 12, "SPAIN DECIDES: SEATS IN THE 350-SEAT CONGRESS",
           2, INK)
    bars = [("PP", 135, BLUE_PP), ("PSOE", 115, RED_PSOE),
            ("VOX", 52, GREEN_VOX), ("OTHERS", 48, GREY_OTH)]
    bx0, bx1 = 96, 600
    span = bx1 - bx0
    by = cy0 + 38
    for name, seats, color in bars:
        c.text(bx0 - 72, by, name, 2, INK)
        w = int(span * seats / 350)
        c.fill_rect(bx0, by, w, 14, color)
        c.rect(bx0, by, w, 14, INK, 1)
        c.text(bx0 + w + 8, by, str(seats), 2, INK)
        by += 20
    # majority line at 176 seats
    mx = bx0 + int(span * 176 / 350)
    for yy in range(cy0 + 34, cy0 + 112, 6):
        c.fill_rect(mx, yy, 2, 3, CRIMSON)
    c.text(mx - 34, cy0 + 112, "MAJORITY 176", 1, CRIMSON)
    # Falklands side panel
    fx = 640
    c.vline(fx, cy0 + 10, cy1 - cy0 - 20, GREY, 2)
    c.text(fx + 20, cy0 + 12, "SOUTH ATLANTIC", 2, SEA)
    y2 = c.para(fx + 20, cy0 + 36, "COURT LETS FALKLANDS OIL GO AHEAD",
                2, INK, 340, gap=2)
    c.para(fx + 20, y2 + 4,
           "The Law of the Sea tribunal votes 18-3 against Argentina's "
           "bid to halt the $2.1bn Sea Lion field.",
           2, INK, 340, gap=1)

    # ---- ticker
    ty0, ty1 = 892, 948
    c.fill_rect(8, ty0, W - 16, ty1 - ty0, NAVY)
    c.fill_rect(16, ty0 + 8, 92, 40, CRIMSON)
    c.text(24, ty0 + 20, "LATE", 2, WHITE)
    c.text(24, ty0 + 36, "NEWS", 2, WHITE)
    c.text(124, ty0 + 10,
           "MYANMAR: airstrike toll nears 50  \u2022  PAKISTAN troops head "
           "to Saudi Arabia", 2, WHITE)
    c.text(124, ty0 + 32,
           "BEACH BOYS' MIKE LOVE dies at 85  \u2022  OPEC+ delays 2027 "
           "output call to June", 2, WHITE)

    # ---- footer
    c.text_center(W // 2, 964, "SOURCES: REUTERS, AP, AFP, BBC, USGS, ITLOS",
                  2, INK)
    c.text_center(W // 2, 990,
                  "All six stories were first reported on Sunday 29 "
                  "November 2026. Drawn entirely by code; no photographs.",
                  1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
