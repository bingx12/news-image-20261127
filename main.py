"""THE WORLD TODAY - Friday 27 November 2026 front page.

Pure-stdlib Python 3.13. Draws a one-page newspaper front page summing up
the world's news of Friday 27 November 2026 and writes /output/entry.png
(1024x1024 PNG, under 1 MiB). Deterministic: no network, no clock, no
randomness; two runs write byte-identical files. Text comes from bitmap
glyphs in font_data.py (DejaVu Sans Book + Bold at one 64px base size),
scaled at runtime with stroke-preserving max sampling.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from font_data import FONTS

W, H = 1024, 1024
M = 36  # page margin
CW = W - 2 * M  # content width

PAPER = (245, 241, 230)
INK = (22, 22, 22)
RED = (172, 32, 32)
GREY = (110, 106, 96)
NIGHT = (16, 22, 44)
NIGHT_DEEP = (8, 10, 24)
BURST = (255, 138, 42)
BURST_HOT = (255, 214, 90)
MOON = (238, 232, 205)
SKYLINE = (10, 13, 30)
WINDOW = (255, 205, 90)
DRONE = (190, 196, 210)
PANEL = (233, 227, 212)
RULE_LIGHT = (180, 174, 158)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, c)

    def burst(self, cx, cy, r, core, hot):
        # Star-burst: 16 spokes plus a hot core and a mid ring of dots.
        spokes = 16
        for k in range(spokes):
            ang = 3.141592653589793 * 2.0 * k / spokes
            c = hot if k % 2 == 0 else core
            x1 = cx + int(r * _cos(ang))
            y1 = cy + int(r * _sin(ang))
            self.line(cx, cy, x1, y1, c)
        self.disc(cx, cy, max(2, r // 4), hot)
        self.disc(cx, cy, max(1, r // 7), (255, 240, 200))

    def png_bytes(self):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * self.w * 3:(y + 1) * self.w * 3]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def _cos(a):
    # cosine via Taylor around 0 with range reduction; good to ~1e-6 here
    while a > 3.141592653589793:
        a -= 2 * 3.141592653589793
    while a < -3.141592653589793:
        a += 2 * 3.141592653589793
    a2 = a * a
    return 1 - a2 / 2 + a2 * a2 / 24 - a2 * a2 * a2 / 720


def _sin(a):
    return _cos(a - 1.5707963267948966)


# ---------------------------------------------------------------- text

def glyph(font, ch):
    return FONTS[font].get(ch) or FONTS[font]["?"]


def glyph_width(font, ch):
    # Width is the max bit_length over ALL rows: the top row of 'A' or
    # 'W' is a point, so rows[0] alone understates the glyph.
    _w, _o, rows = glyph(font, ch)
    if not rows:
        return _w
    return max(r.bit_length() for r in rows)


def text_width(text, size, font):
    # Sum the same rounded per-glyph advances draw_text uses, so centred
    # and right-aligned text lands exactly where measured.
    scale = size / 64.0
    total = 0
    for ch in text:
        total += int(round(glyph_width(font, ch) * scale))
    return total


def draw_text(cv, x, baseline, text, size, font, color):
    """Draw text with its baseline at y=baseline; returns end x."""
    scale = size / 64.0
    cx = x
    for ch in text:
        w, off, rows = glyph(font, ch)
        gw = glyph_width(font, ch)
        if rows:
            # Top of the scaled glyph box, baseline-anchored: off is the
            # distance from the glyph's top row to its baseline at 64px.
            top = baseline - int(round(off * scale))
            for sy, rowbits in enumerate(rows):
                oy = top + int(sy * size / 64.0)
                if oy < 0 or oy >= H:
                    continue
                bits = rowbits
                sx = 0
                while bits:
                    if bits & 1:
                        ox = cx + int((gw - 1 - sx) * size / 64.0)
                        cv.set(ox, oy, color)
                    bits >>= 1
                    sx += 1
        cx += int(round(gw * scale))
    return cx


def draw_centered(cv, cx, baseline, text, size, font, color):
    w = text_width(text, size, font)
    return draw_text(cv, int(cx - w / 2), baseline, text, size, font, color)


def wrap(text, size, font, max_w):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, size, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, width, text, size, font, color, leading):
    baseline = y + size
    for ln in wrap(text, size, font, width):
        draw_text(cv, x, baseline, ln, size, font, color)
        baseline += leading
    return baseline - size


def kicker(cv, x, baseline, text, size=15):
    return draw_text(cv, x, baseline, text.upper(), size, "bold", RED)


# ---------------------------------------------------------------- page

def draw_masthead(cv):
    cv.hline(M, 22, CW, INK, 3)
    cv.hline(M, 28, CW, INK, 1)
    draw_centered(cv, W // 2, 96, "THE WORLD TODAY", 64, "bold", INK)
    draw_text(cv, M, 124, "FRIDAY, 27 NOVEMBER 2026", 15, "bold", INK)
    draw_centered(cv, W // 2, 124, "ONE PAGE  -  EVERY STORY", 15, "book", GREY)
    draw_text(cv, W - M - int(text_width("No. 331", 15, "book")), 124,
              "No. 331", 15, "book", GREY)
    cv.hline(M, 136, CW, INK, 2)


def draw_lead(cv):
    y = 150
    kicker(cv, M, y + 14, "Ukraine war  -  night attack", 15)
    draw_text(cv, M, y + 62, "RUSSIA RAINS 155 DRONES ON UKRAINE",
              44, "bold", INK)
    baseline = y + 62
    deck = ("Kyiv answers with strikes deep inside Russia as air defences "
            "down 110 of the drones.")
    draw_para(cv, M, baseline + 6, CW, deck, 16, "book", GREY, 21)
    # split: text left, night-sky illustration right
    tx, tw = M, 560
    iy, ih = baseline + 34, 170
    ix, iw = M + tw + 24, CW - tw - 24
    body = ("Russia launched 155 strike drones at Ukraine overnight, "
            "Ukrainian air defences said on Friday, with strikes recorded "
            "at 27 locations and nine people hurt in Kharkiv and Izium. "
            "Kyiv answered with drones that hit a synthetic rubber plant "
            "and a power station in Yefremov, deep inside Russia, while "
            "its president said strikes on Russian targets abroad are "
            "coordinated with partner countries.")
    draw_para(cv, tx, iy, tw, body, 16, "book", INK, 23)
    draw_night_sky(cv, ix, iy, iw, ih)
    cap = "Drones over Ukraine on the night of 26-27 November."
    draw_text(cv, ix, iy + ih + 18, cap, 12, "book", GREY)
    return iy + ih + 34


def draw_night_sky(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, NIGHT)
    # deterministic stars from a small LCG (fixed seed, no randomness)
    seed = 1234567
    for _ in range(46):
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        sx = x + 6 + seed % (w - 12)
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        sy = y + 6 + seed % (h - 70)
        cv.set(sx, sy, (200, 205, 225))
        if seed % 5 == 0:
            cv.set(sx + 1, sy, (200, 205, 225))
    cv.disc(x + w - 52, y + 34, 17, MOON)
    cv.disc(x + w - 58, y + 30, 15, NIGHT)
    cv.burst(x + 92, y + 62, 30, BURST, BURST_HOT)
    cv.burst(x + w - 96, y + 88, 22, BURST, BURST_HOT)
    draw_drone(cv, x + 170, y + 46)
    draw_drone(cv, x + 250, y + 30)
    draw_drone(cv, x + 60, y + 110)
    # skyline along the bottom
    base = y + h
    heights = [26, 40, 18, 52, 30, 62, 22, 44, 34, 16, 48, 28, 38, 20]
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        cv.fill_rect(x + i * bw, base - bh, bw - 2, bh, SKYLINE)
        if i % 3 == 0:
            cv.fill_rect(x + i * bw + 4, base - bh + 8, 3, 3, WINDOW)
        if i % 4 == 1:
            cv.fill_rect(x + i * bw + 6, base - bh + 16, 3, 3, WINDOW)
    cv.hline(x, base - 1, w, NIGHT_DEEP, 2)


def draw_drone(cv, cx, cy):
    cv.fill_rect(cx - 7, cy - 2, 14, 4, DRONE)
    cv.fill_rect(cx - 2, cy - 6, 4, 12, DRONE)
    cv.disc(cx - 10, cy - 6, 2, DRONE)
    cv.disc(cx + 10, cy - 6, 2, DRONE)
    cv.disc(cx - 10, cy + 6, 2, DRONE)
    cv.disc(cx + 10, cy + 6, 2, DRONE)


def draw_column(cv, x, y, w, kick, head, body, head_size=21):
    kicker(cv, x, y + 13, kick, 14)
    baseline = y + 40
    for ln in wrap(head, head_size, "bold", w):
        draw_text(cv, x, baseline, ln, head_size, "bold", INK)
        baseline += head_size + 6
    draw_para(cv, x, baseline + 2, w, body, 14, "book", INK, 19)
    return baseline


def draw_row1(cv, y):
    cv.hline(M, y, CW, INK, 2)
    y += 16
    colw = (CW - 48) // 3
    xs = [M, M + colw + 24, M + 2 * (colw + 24)]
    draw_column(cv, xs[0], y, colw, "China",
                "Beijing pledges market support as stocks surge",
                "China's cabinet pledged stronger support for capital "
                "markets on Friday, and shares soared: Shanghai rose more "
                "than 3 percent and the tech-heavy STAR 50 jumped 12 "
                "percent as chip stocks gained over 16 percent.")
    draw_column(cv, xs[1], y, colw, "Europe",
                "EU budget talks stall; German pay deal averts strikes",
                "European leaders made almost no progress on the bloc's "
                "next long-term budget at an emergency summit and will "
                "resume talks in December. In Germany, IG Metall and "
                "employers struck a pay deal after marathon talks.")
    draw_column(cv, xs[2], y, colw, "Diplomacy",
                "Zelensky: Kyiv coordinates deep strikes with partners",
                "President Volodymyr Zelensky said Ukraine coordinates "
                "its strikes on Russian targets abroad with partner "
                "countries. Kyiv and Moscow are also preparing the "
                "largest prisoner swap of the war, with a first stage "
                "possible in early December.")
    return y + 208


def draw_row2(cv, y):
    cv.hline(M, y, CW, INK, 2)
    y += 16
    half = (CW - 24) // 2
    # Asia-Pacific: New Zealand hung parliament
    draw_column(cv, M, y, half, "Asia-Pacific",
                "New Zealand left with a hung parliament",
                "New Zealand's ruling coalition fell one seat short of a "
                "parliamentary majority, leaving the country with a hung "
                "parliament after the election.")
    # ballot box sketch under the NZ story
    bx, by = M + 8, y + 132
    cv.fill_rect(bx, by, 64, 44, PANEL)
    cv.hline(bx, by, 64, INK, 2)
    cv.hline(bx, by + 43, 64, INK, 2)
    cv.vline(bx, by, 44, INK, 2)
    cv.vline(bx + 62, by, 44, INK, 2)
    cv.fill_rect(bx + 18, by - 16, 28, 18, PAPER)
    cv.hline(bx + 18, by - 16, 28, INK, 1)
    cv.hline(bx + 18, by + 1, 28, INK, 1)
    cv.vline(bx + 18, by - 16, 18, INK, 1)
    cv.vline(bx + 45, by - 16, 18, INK, 1)
    draw_text(cv, bx + 78, by + 26, "One seat short", 14, "bold", INK)
    draw_text(cv, bx + 78, by + 44, "of a majority.", 14, "book", GREY)
    # ALSO TODAY box
    ax = M + half + 24
    cv.fill_rect(ax, y, half, 184, PANEL)
    cv.hline(ax, y, half, INK, 2)
    cv.hline(ax, y + 183, half, INK, 2)
    cv.vline(ax, y, 184, INK, 2)
    cv.vline(ax + half - 2, y, 184, INK, 2)
    kicker(cv, ax + 14, y + 24, "Also today", 15)
    items = [
        "Nepal to declare 213 missing Indians dead after August floods.",
        "Guinea-Bissau delays its vote by about two years.",
        "US and Qatar plan bridge loans to clear Venezuela's bank arrears.",
        "Britain contacts 100,000 veterans over military readiness.",
        "Costa Rica bars UN rapporteur Francesca Albanese.",
        "Poland to sign a defence deal with Palantir on Friday.",
        "French economy contracts more than expected in Q3.",
        "UN forecasts zero growth in global maritime trade.",
    ]
    iy = y + 34
    col2 = half // 2
    for i, it in enumerate(items):
        cx = ax + 14 + (i // 4) * col2
        cy = iy + (i % 4) * 37
        draw_text(cv, cx, cy + 12, "-", 13, "bold", RED)
        draw_para(cv, cx + 12, cy, col2 - 26, it, 12, "book", INK, 15)
    return y + 212


def draw_footer(cv, y):
    cv.hline(M, y, CW, INK, 1)
    src = ("Sources: Reuters, BBC, The Independent, Kyiv Independent, "
           "Xinhua. Every story happened or was first reported on "
           "Friday 27 November 2026.")
    draw_centered(cv, W // 2, y + 22, src, 11, "book", GREY)
    draw_centered(cv, W // 2, y + 38,
                  "THE WORLD TODAY  -  27 NOVEMBER 2026  -  PAGE 1",
                  11, "bold", GREY)


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    y = draw_lead(cv)
    y = draw_row1(cv, y + 8)
    y = draw_row2(cv, y + 8)
    draw_footer(cv, y + 2)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(cv.png_bytes())
    print("wrote", path)


if __name__ == "__main__":
    main()
