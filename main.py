"""One Image: The Cat Who Definitely Didn't Touch the Sofa.

Draws the scene pixel by pixel and writes a PNG with only the
standard library, so it runs in a bare sandbox.
"""

import os
import struct
import zlib

W, H = 1024, 1024
px = bytearray(W * H * 3)


def set_px(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, rgb)


def tri(ax, ay, bx, by, cx, cy, rgb):
    minx, maxx = min(ax, bx, cx), max(ax, bx, cx)
    miny, maxy = min(ay, by, cy), max(ay, by, cy)
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if d == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            b = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, rgb)


def scene():
    # Warm living-room wall and floor
    rect(0, 0, W, 720, (238, 222, 196))
    rect(0, 720, W, H, (150, 104, 70))
    for x in range(0, W, 128):
        rect(x, 720, x + 6, H, (128, 86, 56))
    # Picture frame, slightly crooked guilt in the air
    rect(90, 90, 330, 300, (120, 84, 52))
    rect(112, 112, 308, 278, (196, 220, 226))
    ellipse(210, 180, 42, 42, (250, 214, 110))
    tri(112, 278, 210, 190, 308, 278, (110, 160, 120))
    # The sofa: big, teal, and covered in suspicious scratches
    rect(150, 470, 880, 760, (52, 128, 134))            # back
    rect(120, 600, 230, 830, (44, 112, 118))            # arms
    rect(800, 600, 910, 830, (44, 112, 118))
    rect(220, 660, 820, 790, (66, 146, 152))            # seat
    rect(505, 660, 520, 790, (44, 112, 118))            # cushion seam
    rect(170, 830, 210, 880, (90, 62, 40))              # legs
    rect(820, 830, 860, 880, (90, 62, 40))
    for i in range(26):                                  # scratch marks
        x = 800 + (i * 37) % 96
        y = 620 + (i * 53) % 190
        rect(x, y, x + 26, y + 4, (226, 232, 220))
    for i in range(40):                                  # loose stuffing
        x = 760 + (i * 61) % 200
        y = 800 + (i * 47) % 130
        ellipse(x, y, 10, 6, (246, 244, 236))
    # The cat, sitting innocently ON the floor, paws up: "wasn't me"
    ellipse(430, 820, 120, 96, (238, 150, 70))          # body
    ellipse(430, 846, 70, 66, (250, 214, 170))          # belly
    ellipse(430, 668, 92, 80, (238, 150, 70))           # head
    tri(356, 622, 386, 536, 420, 606, (238, 150, 70))   # ears
    tri(504, 622, 474, 536, 440, 606, (238, 150, 70))
    tri(368, 606, 388, 562, 408, 600, (250, 190, 180))
    tri(492, 606, 472, 562, 452, 600, (250, 190, 180))
    for i in range(5):                                   # forehead stripes
        rect(392 + i * 18, 596, 402 + i * 18, 630, (204, 116, 48))
    ellipse(392, 664, 20, 24, (255, 255, 255))          # wide innocent eyes
    ellipse(468, 664, 20, 24, (255, 255, 255))
    ellipse(392, 668, 9, 13, (30, 30, 34))
    ellipse(468, 668, 9, 13, (30, 30, 34))
    tri(420, 694, 440, 694, 430, 708, (226, 110, 120))  # nose
    rect(402, 716, 430, 721, (120, 70, 50))             # small flat mouth
    rect(430, 716, 458, 721, (120, 70, 50))
    for dy in (-14, 0, 14):                              # whiskers
        rect(286, 692 + dy, 368, 696 + dy, (120, 100, 84))
        rect(492, 692 + dy, 574, 696 + dy, (120, 100, 84))
    # Both front paws raised in surrender, claws politely hidden
    ellipse(318, 760, 34, 74, (238, 150, 70))
    ellipse(542, 760, 34, 74, (238, 150, 70))
    ellipse(318, 692, 36, 32, (250, 214, 170))
    ellipse(542, 692, 36, 32, (250, 214, 170))
    for dx in (-18, 0, 18):
        ellipse(318 + dx, 668, 10, 12, (250, 214, 170))
        ellipse(542 + dx, 668, 10, 12, (250, 214, 170))
    # Tail curled around, one tell-tale teal thread stuck to it
    ellipse(580, 884, 110, 30, (238, 150, 70))
    ellipse(664, 872, 34, 24, (204, 116, 48))
    rect(636, 842, 700, 848, (66, 146, 152))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    scene()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
