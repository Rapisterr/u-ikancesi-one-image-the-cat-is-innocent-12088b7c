#!/usr/bin/env python3
"""The Cat Is Innocent: a haloed cat swears innocence with a paint-red paw,
while a trail of red pawprints leads from a tipped paint can straight to it.
Pure stdlib flat-shape renderer, 2x supersampled, deterministic."""
import math
import os
import struct
import zlib

W = 1024
SS = 2
S = W * SS
px = bytearray(S * S * 3)


def put(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        px[i:i + 3] = bytes(c)


def fill(c):
    px[:] = bytes(c) * (S * S)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * SS), int(y1 * SS)):
        base = y * S * 3
        row = bytes(c) * (int(x1 * SS) - int(x0 * SS))
        px[base + int(x0 * SS) * 3: base + int(x1 * SS) * 3] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = max(rx, ry) + 2
    for yy in range(int((cy - ext) * SS), int((cy + ext) * SS)):
        y = yy / SS - cy
        for xx in range(int((cx - ext) * SS), int((cx + ext) * SS)):
            x = xx / SS - cx
            u = x * cr + y * sr
            v = -x * sr + y * cr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(xx, yy, c)


def ring(cx, cy, rx, ry, thick, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = max(rx, ry) + thick
    for yy in range(int((cy - ext) * SS), int((cy + ext) * SS)):
        y = yy / SS - cy
        for xx in range(int((cx - ext) * SS), int((cx + ext) * SS)):
            x = xx / SS - cx
            u = x * cr + y * sr
            v = -x * sr + y * cr
            d = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= thick / 2:
                put(xx, yy, c)


def poly(pts, c):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(pts)
    for yy in range(int(min(ys) * SS), int(max(ys) * SS)):
        y = yy / SS
        nodes = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            for xx in range(int(nodes[k] * SS), int(nodes[k + 1] * SS)):
                put(xx, yy, c)


def capsule(x0, y0, x1, y1, r, c):
    ext = r + 2
    dx, dy = x1 - x0, y1 - y0
    ln2 = dx * dx + dy * dy
    for yy in range(int((min(y0, y1) - ext) * SS), int((max(y0, y1) + ext) * SS)):
        y = yy / SS
        for xx in range(int((min(x0, x1) - ext) * SS), int((max(x0, x1) + ext) * SS)):
            x = xx / SS
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / ln2))
            if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= r * r:
                put(xx, yy, c)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], thick / 2, c)
        prev = p


def pawprint(cx, cy, scale, rot, c):
    cr, sr = math.cos(rot), math.sin(rot)

    def place(u, v, ru, rv):
        ellipse(cx + u * cr - v * sr, cy + u * sr + v * cr,
                ru * scale, rv * scale, c, rot)
    place(0, 14, 30, 24)
    for u, v in ((-34, -16), (-12, -28), (12, -28), (34, -16)):
        place(u, v, 11, 15)


# palette
CREAM = (255, 243, 214)
FLOOR = (203, 226, 208)
FLOOR_LINE = (168, 198, 176)
RUG = (250, 222, 170)
CAT = (52, 54, 66)
CAT_DARK = (38, 40, 50)
CHEST = (250, 248, 240)
PINK = (244, 150, 160)
RED = (224, 30, 38)
RED_DARK = (178, 18, 28)
GOLD = (245, 184, 32)
CAN = (176, 184, 192)
CAN_DARK = (120, 130, 140)
WHITE = (255, 255, 255)


def draw():
    fill(CREAM)
    rect(0, 748, W, W, FLOOR)
    rect(0, 748, W, 760, FLOOR_LINE)
    ellipse(540, 908, 470, 96, RUG)

    # --- the evidence: tipped paint can, bottom left ---
    ellipse(250, 906, 158, 40, RED)                 # spilled puddle
    poly([(70, 782), (244, 818), (232, 922), (58, 886)], CAN)       # can body
    poly([(70, 782), (128, 794), (118, 898), (58, 886)], CAN_DARK)  # shaded end
    poly([(128, 794), (190, 806), (182, 910), (118, 898)], RED)     # red label
    poly([(140, 796), (178, 804), (172, 876), (134, 868)], WHITE)   # label stripe
    ellipse(246, 870, 28, 54, CAN_DARK, rot=0.16)    # open rim
    ellipse(248, 870, 18, 43, RED_DARK, rot=0.16)    # paint inside rim
    ellipse(284, 890, 38, 17, RED)                   # paint pouring out
    arc(150, 812, 74, math.pi * 1.05, math.pi * 1.95, 9, CAN_DARK)  # handle

    # --- tail sweeping along the floor to the right ---
    capsule(828, 872, 938, 896, 34, CAT)
    capsule(938, 896, 952, 800, 32, CAT)
    ellipse(950, 786, 34, 40, CAT)

    # --- body: sitting upright, prim ---
    ellipse(648, 716, 216, 238, CAT)
    ellipse(500, 852, 104, 92, CAT)                  # left haunch
    ellipse(796, 852, 104, 92, CAT)                  # right haunch
    ellipse(648, 736, 118, 178, CHEST)               # white chest bib

    # grounded front leg + clean white paw
    capsule(576, 720, 566, 884, 42, CAT)
    ellipse(562, 902, 58, 34, CHEST)
    for dx in (-26, 0, 26):
        capsule(562 + dx, 884, 562 + dx, 906, 4, CAT_DARK)

    # --- head: serene, eyes closed, looking away ---
    poly([(492, 318), (520, 148), (624, 252)], CAT)  # left ear
    poly([(804, 318), (776, 148), (672, 252)], CAT)  # right ear
    poly([(516, 292), (532, 196), (592, 254)], PINK)
    poly([(780, 292), (764, 196), (704, 254)], PINK)
    ellipse(648, 392, 196, 178, CAT)
    ellipse(648, 486, 104, 74, CHEST)                # muzzle patch
    # closed, saintly eyes (downward arcs)
    arc(566, 382, 44, 0.25, math.pi - 0.25, 13, WHITE)
    arc(730, 382, 44, 0.25, math.pi - 0.25, 13, WHITE)
    # nose + tiny prim mouth
    poly([(632, 452), (664, 452), (648, 472)], PINK)
    arc(632, 474, 17, 0.15, math.pi * 0.85, 7, CAT_DARK)
    arc(664, 474, 17, 0.15, math.pi * 0.85, 7, CAT_DARK)
    # whiskers
    for sx, sy, ex, ey in ((540, 462, 404, 436), (540, 486, 410, 492),
                           (756, 462, 856, 442), (756, 486, 850, 494)):
        capsule(sx, sy, ex, ey, 5, WHITE)

    # --- tilted halo: innocence, overdone ---
    ring(648, 112, 112, 27, 8, GOLD, rot=-0.10)

    # --- raised swearing paw, coated in red paint (in front of head) ---
    capsule(748, 656, 884, 452, 46, CAT)             # raised arm
    ellipse(902, 408, 64, 76, RED, rot=-0.22)        # painted paw pad
    for dx, dy in ((-50, -64), (-17, -82), (19, -82), (52, -60)):
        ellipse(902 + dx, 408 + dy, 20, 26, RED)     # painted toes
    ellipse(902, 422, 32, 38, RED_DARK, rot=-0.22)   # pad shading
    # drips falling from the paw
    for x, y, r in ((866, 528, 13), (912, 580, 16), (888, 652, 11)):
        poly([(x - r, y), (x + r, y), (x, y - r * 2.6)], RED)
        ellipse(x, y, r, r, RED)
    ellipse(884, 950, 54, 18, RED)                   # drip splat on floor
    ellipse(942, 934, 20, 10, RED)

    # --- pawprint trail in the foreground: can -> cat's clean paw ---
    trail = [(330, 962, 1.0, 1.15), (438, 922, 1.05, 0.95),
             (540, 968, 1.1, 1.25)]
    for x, y, s, r in trail:
        pawprint(x, y, s, r, RED)


def encode_png():
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        r0 = (2 * y) * S * 3
        r1 = (2 * y + 1) * S * 3
        for x in range(W):
            i0 = r0 + 2 * x * 3
            i1 = r1 + 2 * x * 3
            for ch in range(3):
                raw.append((px[i0 + ch] + px[i0 + 3 + ch] +
                            px[i1 + ch] + px[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    data = encode_png()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)
    try:
        with open("entry.png", "wb") as fh:
            fh.write(data)
    except OSError:
        pass


if __name__ == "__main__":
    main()
