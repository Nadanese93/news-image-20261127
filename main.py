#!/usr/bin/env python3
"""THE WORLD - front page for Friday 27 November 2026.

Draws a 1024x1024 newspaper front page summarising the day's world news.
Pure Python standard library. No network, no external files, deterministic.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (253, 246, 227)
INK = (12, 12, 12)
RED = (178, 34, 34)
NAVY = (18, 42, 86)
GREY = (90, 90, 90)
LIGHT = (238, 228, 205)
BLUE = (70, 110, 160)
GREEN = (120, 140, 110)

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ("1" = ink).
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
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            base = (yy * self.w + max(x, 0)) * 3
            xx0 = max(x, 0)
            xx1 = min(x + w, self.w)
            for xx in range(xx0, xx1):
                i = base + (xx - xx0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / ry
            if abs(dy) > 1:
                continue
            dx = int(rx * (1 - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, color)

    def draw_char(self, x, y, ch, scale, color):
        glyph = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)

    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            self.draw_char(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_center(self, x, y, w, text, scale, color):
        tw = self.text_width(text, scale)
        self.draw_text(x + max(0, (w - tw) // 2), y, text, scale, color)

    def wrap(self, text, max_w, scale):
        """Greedy word wrap; returns list of lines, each fits max_w."""
        char_w = 6 * scale
        max_chars = max(1, max_w // char_w)
        words = text.split(" ")
        lines = []
        cur = ""
        for word in words:
            if not cur:
                cur = word
            elif len(cur) + 1 + len(word) <= max_chars:
                cur = cur + " " + word
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def draw_section(cv, x, y, w, title, items, color):
    """Section header bar + items. Each item: (dateline, text). Returns next y."""
    cv.fill_rect(x, y, w, 26, color)
    cv.draw_text(x + 8, y + 5, title, 2, (255, 255, 255))
    y += 26
    for dateline, text in items:
        line = dateline + " - " + text
        for ln in cv.wrap(line, w - 12, 2):
            cv.draw_text(x + 6, y, ln, 2, INK)
            y += 16
        y += 4
    return y + 4


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (214, 232, 240))
    cv.rect(x, y, w, h, NAVY, 2)
    # Rough continents as blobs (equirectangular-ish sketch).
    cv.ellipse(x + 90, y + 55, 62, 30, GREEN)    # N America
    cv.ellipse(x + 105, y + 115, 26, 24, GREEN)  # S America
    cv.ellipse(x + 215, y + 50, 30, 22, GREEN)   # Europe
    cv.ellipse(x + 225, y + 105, 34, 28, GREEN)  # Africa
    cv.ellipse(x + 300, y + 58, 66, 30, GREEN)   # Asia
    cv.ellipse(x + 330, y + 135, 26, 16, GREEN)  # SE Asia / Oceania
    cv.ellipse(x + 330, y + 168, 18, 10, GREEN)  # Australia
    dots = [
        # (x, y, label, label_dx, label_dy) - offsets keep labels apart.
        (95, 50, "NEW YORK", 8, -3),
        (212, 44, "LONDON", -46, -3),
        (232, 42, "KYIV", 8, -3),
        (170, 78, "GAZA", 8, -3),
        (225, 105, "CAIRO", 8, 6),
        (262, 76, "ISLAMABAD", -8, -14),
        (285, 78, "NEW DELHI", 8, 8),
        (305, 100, "BANGKOK", 8, 6),
        (322, 62, "SEOUL", 8, -3),
    ]
    for dx, dy, label, lox, loy in dots:
        cv.ellipse(x + dx, y + dy, 5, 5, RED)
        cv.ellipse(x + dx, y + dy, 2, 2, (255, 255, 255))
        cv.draw_text(x + dx + lox, y + dy + loy, label, 1, INK)
    cv.draw_text(x + 8, y + h - 16, "WHERE THE NEWS HAPPENED", 1, NAVY)


def png_bytes(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        start = yy * cv.w * 3
        raw += cv.px[start:start + cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def build():
    cv = Canvas(W, H, PAPER)
    # Outer frame
    cv.rect(10, 10, W - 20, H - 20, INK, 3)
    # Masthead
    cv.draw_text_center(0, 26, W, "THE WORLD", 9, NAVY)
    cv.hline(28, 100, W - 56, RED, 4)
    cv.hline(28, 108, W - 56, INK, 2)
    # Date - big and first thing a reader checks
    cv.draw_text_center(0, 118, W, "FRIDAY, 27 NOVEMBER 2026", 3, RED)
    cv.draw_text_center(0, 148, W,
        "WORLD NEWS IN ONE PAGE - ALL STORIES FIRST REPORTED 27 NOVEMBER 2026",
        2, INK)
    cv.hline(28, 172, W - 56, INK, 2)

    # ---- Lead story (left) ----
    lx, lw = 28, 462
    cv.draw_text(lx, 186, "LEAD STORY", 2, RED)
    for i, ln in enumerate(cv.wrap("CAIRO TANKER FIRE KILLS AT LEAST 31", lw, 3)):
        cv.draw_text(lx, 210 + i * 24, ln, 3, INK)
    lead_body = ("A FUEL TANKER CAUGHT FIRE NEAR CAIRO, EGYPT, KILLING AT "
                 "LEAST 31 PEOPLE. RESCUE TEAMS WORKED THROUGH THE "
                 "WRECKAGE AS OFFICIALS OPENED AN INQUIRY.")
    yy = 268
    for ln in cv.wrap(lead_body, lw, 2):
        cv.draw_text(lx, yy, ln, 2, INK)
        yy += 16

    # ---- Second story (right) ----
    rx, rw = 534, 462
    cv.draw_text(rx, 186, "AMERICAS", 2, RED)
    for i, ln in enumerate(cv.wrap("STORM HALTS MACY'S 100TH PARADE", rw, 3)):
        cv.draw_text(rx, 210 + i * 24, ln, 3, INK)
    storm_body = ("A HUGE STORM FORCED THE 100TH MACY'S THANKSGIVING DAY "
                  "PARADE IN NEW YORK TO BE DELAYED FOR THE FIRST TIME. "
                  "OVER 500,000 HOMES AND BUSINESSES LOST POWER.")
    yy = 268
    for ln in cv.wrap(storm_body, rw, 2):
        cv.draw_text(rx, yy, ln, 2, INK)
        yy += 16

    cv.hline(28, 352, W - 56, INK, 2)
    cv.vline(511, 186, 152, GREY, 1)

    # ---- Section grid ----
    y_left = 366
    y_right = 366
    y_left = draw_section(cv, 28, y_left, 462, "EUROPE", [
        ("KYIV", "KN-23 SHIPMENTS PAUSED."),
        ("KYIV", "MISSILE HITS MALL; 7 HURT."),
        ("SAVASLEYKA", "5 RUSSIAN JETS DAMAGED."),
        ("LONDON", "MIGRATION AT 3-DECADE LOW."),
        ("KYIV", "ZELENSKYY WARNS OF STRIKES."),
        ("BRUSSELS", "NATO: NO WIDER WAR."),
    ], NAVY)
    y_left = draw_section(cv, 28, y_left, 462, "MARKETS", [
        ("EURO STOXX 50", "+1.94% TO 6,008.62."),
        ("FTSE 100", "+1.56% TO 10,589.70."),
        ("SILVER", "+3.05% TO $41.775."),
        ("WALL ST", "SHUT FOR THANKSGIVING."),
    ], NAVY)
    y_left = draw_section(cv, 28, y_left, 462, "SPORT", [
        ("TENNIS", "SINNER OUT OF AUS OPEN 2027."),
        ("DOHA", "SOORYAVANSHI, 17, 204 OFF 53."),
    ], NAVY)

    y_right = draw_section(cv, 534, y_right, 462, "MIDDLE EAST", [
        ("GAZA", "ABU NADA KILLED IN STRIKE."),
        ("GAZA", "AT LEAST 9 KILLED OVERNIGHT."),
        ("KUWAIT", "DRONE KILLS 2 ITALIANS."),
        ("GENEVA", "UN WARNS OF ATROCITY CRIMES."),
    ], RED)
    y_right = draw_section(cv, 534, y_right, 462, "ASIA-PACIFIC", [
        ("NZ", "COALITION 67 OF 131 SEATS."),
        ("SEOUL", "RATES UP 0.25 PTS TO 3.25%."),
        ("BANGKOK", "REFINERY BLAST HURTS 9."),
        ("MUMBAI", "TATA TRUSTS SUE; FLIPKART CEO TO GO."),
    ], NAVY)
    y_right = draw_section(cv, 534, y_right, 462, "AMERICAS", [
        ("BLACK FRIDAY", "$12.9BN ONLINE, +9.2%."),
        ("WASHINGTON", "TARIFFS ON 14 PARTNERS."),
    ], NAVY)
    y_right = draw_section(cv, 534, y_right, 462, "SCIENCE & TECH", [
        ("USA", "NVIDIA HALTS SERVER SHIPMENTS."),
        ("SPACE", "ESA HERA; CLAUDE OPUS 5.6."),
    ], NAVY)

    # ---- Bottom strip: IN BRIEF + UTC timeline + map ----
    strip_y = max(y_left, y_right) + 6
    if strip_y + 210 > 968:
        raise ValueError("layout overflow: strip_y=%d" % strip_y)
    cv.hline(28, strip_y, W - 56, INK, 2)
    strip_y += 10
    bx = 28
    cv.draw_text(bx, strip_y, "IN BRIEF", 2, RED)
    brief = [
        "BERLIN - 2 HELD OVER SYNAGOGUE PLOT.",
        "PYONGYANG - KIM VOWS MORE NUKES.",
        "ISLAMABAD - ALLIANCE MEETS 27-28 NOV.",
        "IBIZA - SHIP SINKS, OIL SPILL HUNTED.",
        "HONG KONG - 1 YEAR SINCE DEADLY FIRE.",
        "GAZA - THREAT TO MOVE 1 MILLION PEOPLE.",
        "80 MILLION TRAVELLED FOR THANKSGIVING.",
        "INDIA TARIFF UP TO 25%; JAPAN PROTESTS.",
        "126 MILLION SHOP FOR BLACK FRIDAY.",
    ]
    yy = strip_y + 26
    for ln in brief:
        for sub in cv.wrap(ln, 470, 2):
            cv.draw_text(bx, yy, sub, 2, INK)
            yy += 16
        yy += 2
    # UTC day timeline bar under the brief items.
    tl_y = yy + 6
    cv.hline(bx, tl_y, 470, NAVY, 2)
    for i, hh in enumerate(("00", "06", "12", "18", "24")):
        tx = bx + i * 117
        cv.vline(tx, tl_y - 3, 8, NAVY, 2)
        cv.draw_text(tx - 6, tl_y + 8, hh, 1, NAVY)
    cv.draw_text(bx + 400, tl_y + 8, "UTC", 1, NAVY)
    draw_map(cv, 534, strip_y, 462, 200)

    # ---- Footer ----
    cv.hline(28, 972, W - 56, INK, 2)
    cv.draw_text_center(0, 980, W,
        "COMPILED FROM WIRE REPORTS - REUTERS, AP, AFP", 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    if len(data) > 1048576:
        sys.stderr.write("entry.png too large: %d bytes\n" % len(data))
        return 1
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.stderr.write("bad PNG signature\n")
        return 1
    pw, ph = struct.unpack(">II", data[16:24])
    if (pw, ph) != (1024, 1024):
        sys.stderr.write("bad dimensions: %dx%d\n" % (pw, ph))
        return 1
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    sys.stdout.write("wrote %s (%d bytes)\n" % (path, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
