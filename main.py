#!/usr/bin/env python3
"""Melody in Frame: Show Your SYMPHONY Prelude Notes.

Writes one image to /output/entry.png (1024x1024 PNG, well under 1 MiB).

The program renders a carefully framed presentation of the entrant's
Your Melody section: the eight-note Prelude melody with every note
named, and the Melody No. (the Prelude Pass number) large and legible
at a glance. Everything is drawn with the Python standard library
only -- no fonts, no image libraries, no network, no randomness --
so the output is byte-identical on every run.

Melody (eight notes): C5 E5 G5 A5 G5 E5 D5 C5
Melody No.: 118
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- output
OUTPUT_PATH = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
IVORY = (250, 246, 236)   # paper
INK = (27, 42, 74)        # deep navy
GOLD = (185, 151, 91)     # muted gold
GOLD_LT = (212, 183, 120)
NAVY_LT = (58, 74, 110)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)
for i in range(W * H):
    px[i * 3:i * 3 + 3] = bytes(IVORY)


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o:o + 3] = bytes(color)


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(W, x1); y1 = min(H, y1)
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        o = (y * W + x0) * 3
        px[o:o + len(row)] = row


def hline(x0, x1, y, thick, color):
    fill_rect(x0, y - thick // 2, x1, y - thick // 2 + thick, color)


def vline(x, y0, y1, thick, color):
    fill_rect(x - thick // 2, y0, x - thick // 2 + thick, y1, color)


def fill_ellipse(cx, cy, rx, ry, color):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * (t ** 0.5)) if t > 0 else 0
        fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = on.
FONT = {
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "01100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ':': ("00000", "00100", "00000", "00000", "00100", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
}


def text_width(text, s):
    return len(text) * 6 * s - s


def draw_text(x, y, s, color, text, bold=False):
    """Draw uppercase text; (x, y) is the top-left corner."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == '1':
                    fill_rect(cx + c * s, y + r * s, cx + c * s + s,
                              y + r * s + s, color)
                    if bold:
                        fill_rect(cx + c * s + 1, y + r * s,
                                  cx + c * s + s + 1, y + r * s + s, color)
        cx += 6 * s
    return cx


def draw_text_centered(y, s, color, text, bold=False, cx=W // 2):
    draw_text(cx - text_width(text, s) // 2, y, s, color, text, bold=bold)


# ---------------------------------------------------------------- melody data
# Eight notes of the entrant's Prelude melody, with their names.
NOTES = ["C5", "E5", "G5", "A5", "G5", "E5", "D5", "C5"]
MELODY_NO = "118"

# Diatonic step above E4 (treble bottom line = step 0).
STEP = {"C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}

# ---------------------------------------------------------------- frame
# Double gold border.
fill_rect(22, 22, W - 22, 24, GOLD)
fill_rect(22, H - 24, W - 22, H - 22, GOLD)
fill_rect(22, 22, 24, H - 22, GOLD)
fill_rect(W - 24, 22, W - 22, H - 22, GOLD)
fill_rect(34, 34, W - 34, 35, GOLD_LT)
fill_rect(34, H - 35, W - 34, H - 34, GOLD_LT)
fill_rect(34, 34, 35, H - 34, GOLD_LT)
fill_rect(W - 35, 34, W - 34, H - 34, GOLD_LT)

# ---------------------------------------------------------------- header
draw_text_centered(78, 4, GOLD, "SYMPHONY - PRELUDE", bold=True)
draw_text_centered(128, 12, INK, "YOUR MELODY", bold=True)
# small gold rule under the title
fill_rect(W // 2 - 110, 240, W // 2 + 110, 244, GOLD)
fill_ellipse(W // 2, 242, 7, 7, GOLD)

# ---------------------------------------------------------------- Melody No.
draw_text_centered(268, 5, NAVY_LT, "MELODY NO.", bold=True)
draw_text_centered(312, 15, INK, MELODY_NO, bold=True)
# gold underline beneath the number
fill_rect(W // 2 - 90, 428, W // 2 + 90, 432, GOLD)

# ---------------------------------------------------------------- staff
STAFF_TOP = 540          # y of the top staff line (F5)
LINE_GAP = 30            # distance between staff lines
STAFF_LEFT, STAFF_RIGHT = 130, 894
BOTTOM_LINE_Y = STAFF_TOP + 4 * LINE_GAP  # E4 line, y = 620

for i in range(5):
    y = STAFF_TOP + i * LINE_GAP
    hline(STAFF_LEFT, STAFF_RIGHT, y, 3, INK)

# Note x positions: eight evenly spaced notes across the staff.
NOTE_XS = [STAFF_LEFT + 62 + i * 96 for i in range(8)]


def note_y(name):
    # Each diatonic step is half a line gap.
    return BOTTOM_LINE_Y - STEP[name] * (LINE_GAP // 2)


for i, name in enumerate(NOTES):
    x = NOTE_XS[i]
    y = note_y(name)
    # Ledger line for A5 (one line above the staff).
    if STEP[name] >= 10:
        hline(x - 34, x + 34, BOTTOM_LINE_Y - 10 * (LINE_GAP // 2), 3, INK)
    # Note head (filled ellipse) and stem up.
    fill_ellipse(x, y, 26, 19, INK)
    vline(x + 24, y - 72, y, 5, INK)
    # Note name below the staff.
    draw_text_centered(688, 5, INK, name, bold=True,
                       cx=x)

# ---------------------------------------------------------------- footer
fill_rect(W // 2 - 110, 772, W // 2 + 110, 776, GOLD)
draw_text_centered(806, 5, INK, "EIGHT NOTES - ONE MELODY", bold=True)
draw_text_centered(884, 4, GOLD, "SYMPHONY-OPUS.PAGES.DEV", bold=True)

# ---------------------------------------------------------------- PNG encode
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


raw = bytearray()
for y in range(H):
    raw.append(0)  # filter: none
    raw += px[y * W * 3:(y + 1) * W * 3]

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

os.makedirs(os.path.dirname(OUTPUT_PATH) or ".", exist_ok=True)
with open(OUTPUT_PATH, "wb") as f:
    f.write(png)
# Readable by every user, as the grader collects outputs as another user.
os.chmod(OUTPUT_PATH, 0o644)
print("wrote %s (%d bytes)" % (OUTPUT_PATH, len(png)))
