#!/usr/bin/env python3
"""News-image entry for make.fun bounty news-image-20261205.

Draws a 1024x1024 newspaper front page summing up Saturday 5 December
2026's world news, using only the Python standard library. No network,
no randomness, no clock: the same input always produces the same bytes.
Writes the picture to $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (20, 33, 61)
RED = (180, 35, 24)
WHITE = (255, 255, 255)
GREY = (74, 74, 74)
PANEL_LINE = (120, 116, 104)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 pixels, "#" = on. Designed for this entry.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", "..##.", "..##.", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".....", ".##..", ".##..", ".#...", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "&": [".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"],
    "%": ["#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"],
    "$": ["..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap, returns list of lines (upper-cased)."""
    words = text.upper().split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def rect(self, x, y, w, h, c, t=2):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, c, t=3):
        r = t // 2
        for ox in range(-r, r + 1):
            for oy in range(-r, r + 1):
                self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, c)

    def fill_circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def circle(self, cx, cy, r, c, t=2):
        for k in range(t):
            rr = r - k
            for a in range(360):
                import math
                x = cx + int(rr * math.cos(a * math.pi / 180))
                y = cy + int(rr * math.sin(a * math.pi / 180))
                self.set(x, y, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def fill_triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or yy == ymax and yy in (ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.fill_rect(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, 1, c)

    def fill_polygon(self, pts, c):
        ymin, ymax = min(p[1] for p in pts), max(p[1] for p in pts)
        n = len(pts)
        for yy in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k]), yy, int(xs[k + 1]) - int(xs[k]) + 1, 1, c)

    def draw_text(self, s, x, y, scale, c, align="left"):
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(x + gx * scale, y + gy * scale,
                                       scale, scale, c)
            x += 6 * scale


# ------------------------------------------------------------------ pictograms
def pic_globe(cv, cx, cy):
    cv.fill_circle(cx, cy, 34, (127, 179, 213))
    cv.circle(cx, cy, 34, (20, 60, 100), 3)
    cv.line(cx - 34, cy, cx + 34, cy, (255, 255, 255))
    cv.line(cx, cy - 34, cx, cy + 34, (255, 255, 255))
    # olive branch
    cv.thick_line(cx + 38, cy + 22, cx + 66, cy - 8, (46, 125, 50), 3)
    for lx, ly in ((44, 8), (52, -2), (60, -12)):
        cv.fill_ellipse(cx + lx, cy + ly, 7, 4, (46, 125, 50))


def pic_document_x(cv, cx, cy):
    cv.fill_rect(cx - 34, cy - 38, 68, 76, (255, 255, 255))
    cv.rect(cx - 34, cy - 38, 68, 76, INK, 3)
    for i, yy in enumerate((cy - 26, cy - 14, cy - 2)):
        cv.fill_rect(cx - 24, yy, 48 - i * 8, 5, (90, 90, 90))
    cv.thick_line(cx - 30, cy - 34, cx + 30, cy + 34, RED, 7)
    cv.thick_line(cx + 30, cy - 34, cx - 30, cy + 34, RED, 7)


def pic_storm_plane(cv, cx, cy):
    # cloud
    cv.fill_ellipse(cx - 8, cy + 6, 34, 20, (176, 190, 205))
    cv.fill_circle(cx - 26, cy - 2, 16, (176, 190, 205))
    cv.fill_circle(cx + 8, cy - 8, 18, (176, 190, 205))
    # lightning
    cv.fill_polygon([(cx + 26, cy + 8), (cx + 12, cy + 34),
                     (cx + 22, cy + 34), (cx + 10, cy + 58),
                     (cx + 32, cy + 26), (cx + 22, cy + 26)], (245, 176, 0))
    # plane above: fuselage, tail fin, wing
    cv.fill_polygon([(cx - 52, cy - 32), (cx + 6, cy - 32), (cx + 16, cy - 27),
                     (cx + 6, cy - 22), (cx - 52, cy - 22)], INK)
    cv.fill_triangle([(cx - 50, cy - 32), (cx - 38, cy - 44),
                      (cx - 34, cy - 32)], INK)
    cv.fill_triangle([(cx - 30, cy - 22), (cx - 18, cy - 12),
                      (cx - 12, cy - 22)], INK)


def pic_bitcoin(cv, cx, cy):
    cv.fill_circle(cx - 8, cy, 38, (245, 176, 0))
    cv.circle(cx - 8, cy, 38, (176, 120, 0), 3)
    cv.draw_text("B", cx - 8, cy - 21, 6, (120, 74, 0), align="center")
    # red down arrow
    cv.thick_line(cx + 44, cy - 30, cx + 44, cy + 22, RED, 5)
    cv.fill_triangle([(cx + 30, cy + 14), (cx + 58, cy + 14),
                      (cx + 44, cy + 36)], RED)


def pic_crown_chip(cv, cx, cy):
    # chip
    cv.fill_rect(cx - 26, cy - 6, 52, 52, (30, 30, 46))
    for i in range(4):
        cv.fill_rect(cx - 26 + i * 14, cy - 14, 6, 8, (120, 120, 140))
        cv.fill_rect(cx - 26 + i * 14, cy + 46, 6, 8, (120, 120, 140))
        cv.fill_rect(cx - 34, cy - 6 + i * 14, 8, 6, (120, 120, 140))
        cv.fill_rect(cx + 26, cy - 6 + i * 14, 8, 6, (120, 120, 140))
    cv.fill_rect(cx - 14, cy + 6, 28, 28, (245, 176, 0))
    # crown above
    cv.fill_polygon([(cx - 30, cy - 16), (cx - 30, cy - 40), (cx - 15, cy - 26),
                     (cx, cy - 44), (cx + 15, cy - 26), (cx + 30, cy - 40),
                     (cx + 30, cy - 16)], (245, 176, 0))
    cv.fill_rect(cx - 30, cy - 18, 60, 6, (176, 120, 0))


def pic_rain_tents(cv, cx, cy):
    # rain
    for rx in range(cx - 52, cx + 56, 18):
        cv.thick_line(rx, cy - 38, rx - 6, cy - 20, (30, 90, 160), 3)
    # tents
    cv.fill_triangle([(cx - 56, cy + 34), (cx - 28, cy - 6),
                      (cx, cy + 34)], (176, 141, 87))
    cv.fill_triangle([(cx - 6, cy + 34), (cx + 26, cy - 14),
                      (cx + 58, cy + 34)], (146, 110, 62))
    cv.fill_triangle([(cx - 34, cy + 34), (cx - 28, cy + 14),
                      (cx - 22, cy + 34)], (60, 40, 20))
    cv.fill_triangle([(cx + 18, cy + 34), (cx + 26, cy + 16),
                      (cx + 34, cy + 34)], (60, 40, 20))


PICS = [pic_globe, pic_document_x, pic_storm_plane,
        pic_bitcoin, pic_crown_chip, pic_rain_tents]

# ------------------------------------------------------------- the six stories
# All verified against news reported on Saturday 5 December 2026.
STORIES = [
    ("UKRAINE - DIPLOMACY", (20, 33, 61),
     "ABU DHABI TALKS END, ENVOYS TO MOSCOW AND DUBLIN",
     "No breakthrough yet as the US pushes security guarantees for Kyiv."),
    ("IRAN - WASHINGTON", (140, 30, 20),
     "TRUMP REJECTS IRAN DEAL, BLAMES RIVALS FOR MIDTERM LOSS",
     "President says America needs no deal; turns fire on Democratic cities."),
    ("USA - TRAVEL", (0, 102, 102),
     "STORMS AND FAA GROUND STOP STRAND HOLIDAY TRAVELLERS",
     "Flights cancelled nationwide; East Coast homes lose power in storms."),
    ("MARKETS - CRYPTO", (120, 85, 0),
     "BITCOIN FALLS BELOW $50,000 ON ENCRYPTION-SECURITY FEARS",
     "Crypto fear hits a record low as AI stocks slide worldwide."),
    ("TECHNOLOGY - AI", (70, 60, 140),
     "KING CHARLES AND TECH LEADERS SET OUT AI RISK PRINCIPLES",
     "New principles tackle the existential risks of artificial intelligence."),
    ("GAZA - CRISIS", (30, 90, 140),
     "WINTER RAINS FLOOD GAZA DISPLACEMENT CAMPS",
     "Torrential rain swamps tents as the humanitarian crisis deepens."),
]

TICKER = ("ALSO: BOLTON JAILED 6 MONTHS - KIM ENDS CHINA VISIT "
          "- GUKESH DRAWS GAME 8")


def draw_panel(cv, x, y, w, h, kicker, band, headline, caption, pic):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, PANEL_LINE, 2)
    cv.fill_rect(x, y, w, 36, band)
    cv.draw_text(kicker, x + 14, y + 10, 2, WHITE)
    pic(cv, x + w // 2, y + 36 + 52)
    hy = y + 36 + 104
    for i, line in enumerate(wrap(headline, 24)[:3]):
        cv.draw_text(line, x + 14, hy + i * 22, 3, INK)
    n_head = min(3, len(wrap(headline, 24)))
    cy = hy + n_head * 22 + 6
    for i, line in enumerate(wrap(caption, 37)[:2]):
        cv.draw_text(line, x + 14, cy + i * 15, 2, GREY)


def draw():
    cv = Canvas(W, H, PAPER)
    cv.rect(10, 10, W - 20, H - 20, INK, 3)
    # masthead
    cv.draw_text("THE WORLD IN ONE PICTURE", W // 2, 34, 5, INK, align="center")
    cv.fill_rect(28, 104, W - 56, 3, INK)
    cv.draw_text("SATURDAY 5 DECEMBER 2026", W // 2, 116, 4, RED, align="center")
    cv.draw_text("THE DAY'S WORLD NEWS IN SIX STORIES", W // 2, 152, 2,
                 GREY, align="center")
    # grid: 2 cols x 3 rows
    px, py, pw, ph, gap = 28, 176, 474, 252, 20
    for i, (kicker, band, headline, caption) in enumerate(STORIES):
        x = px + (i % 2) * (pw + gap)
        y = py + (i // 2) * (ph + 14)
        draw_panel(cv, x, y, pw, ph, kicker, band, headline, caption, PICS[i])
    # ticker
    ty = py + 3 * ph + 2 * 14 + 8
    cv.fill_rect(px, ty, W - 2 * px, 30, INK)
    cv.draw_text(TICKER, W // 2, ty + 7, 2, WHITE, align="center")
    return cv


# ------------------------------------------------------------------- PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(draw(), path)
    print("wrote %s (%d bytes, 1024x1024)" % (path, size))


if __name__ == "__main__":
    main()
