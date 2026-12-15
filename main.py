import os
import random
import struct
import zlib

# Editorial-cartoon gag in one frame: a golden retriever sits proudly
# in the middle of a sofa cushion that has exploded, white fluff
# everywhere, wearing the calm of a dog certain nothing happened.
# Pure standard library, deterministic: same bytes on every run.
W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


WALL = (38, 92, 96)
FLOOR = (146, 102, 66)
SOFA = (178, 62, 58)
SOFA_D = (140, 44, 42)
INK = (52, 34, 24)
GOLD = (232, 168, 76)
GOLD_D = (198, 128, 48)
CREAM = (250, 226, 178)
FLUFF = (252, 250, 244)
FLUFF_S = (216, 214, 204)


def fluff_puff(cx, cy, r, rng):
    for _ in range(7):
        circle(cx + rng.randint(-r, r), cy + rng.randint(-r // 2, r // 2),
               rng.randint(r // 2, r), FLUFF)
    circle(cx, cy, r // 2, FLUFF_S)


def draw():
    rng = random.Random(20261215)
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    # sofa: back, arms, base, two side cushions
    rect(90, 300, 934, 700, INK)
    rect(104, 314, 920, 686, SOFA)
    rect(104, 314, 920, 470, SOFA_D)
    rect(60, 470, 210, 790, INK)
    rect(74, 484, 196, 776, SOFA)
    rect(814, 470, 964, 790, INK)
    rect(828, 484, 950, 776, SOFA)
    rect(196, 620, 828, 800, SOFA_D)
    ellipse(300, 640, 120, 62, SOFA)   # left cushion intact
    ellipse(724, 640, 120, 62, SOFA)   # right cushion intact
    # exploded centre cushion: torn shell + jagged split
    ellipse(512, 668, 190, 84, INK)
    ellipse(512, 660, 178, 76, SOFA)
    for i in range(9):  # torn flaps
        x = 360 + i * 38
        ellipse(x, 640 + (i % 2) * 26, 34, 20, SOFA_D)
    # fluff drifts on sofa and floor, puffs in the air
    for _ in range(46):
        fluff_puff(rng.randint(90, 934), rng.randint(560, 960),
                   rng.randint(14, 40), rng)
    for _ in range(26):
        fluff_puff(rng.randint(70, 954), rng.randint(90, 520),
                   rng.randint(10, 30), rng)
    # dog sitting proudly in the wreckage: tail, body, paws
    ellipse(688, 700, 92, 34, GOLD_D)
    ellipse(512, 620, 168, 176, INK)
    ellipse(512, 614, 156, 166, GOLD)
    ellipse(512, 676, 96, 104, CREAM)
    ellipse(392, 776, 62, 30, INK)
    ellipse(392, 770, 54, 24, GOLD)
    ellipse(632, 776, 62, 30, INK)
    ellipse(632, 770, 54, 24, GOLD)
    # big head, floppy ears
    ellipse(356, 392, 62, 128, INK)
    ellipse(356, 392, 50, 116, GOLD_D)
    ellipse(668, 392, 62, 128, INK)
    ellipse(668, 392, 50, 116, GOLD_D)
    circle(512, 380, 178, INK)
    circle(512, 380, 166, GOLD)
    # snout, nose, smug little mouth
    ellipse(512, 462, 92, 64, CREAM)
    ellipse(512, 428, 38, 26, INK)
    for x in range(512, 566):
        put(x, 486 + (x - 512) // 6, INK)
        put(x, 487 + (x - 512) // 6, INK)
        put(x, 488 + (x - 512) // 6, INK)
    # eyes glancing sideways, brows raised: total innocence
    circle(438, 356, 30, FLUFF)
    circle(586, 356, 30, FLUFF)
    circle(424, 360, 15, INK)
    circle(572, 360, 15, INK)
    circle(418, 354, 5, FLUFF)
    circle(566, 354, 5, FLUFF)
    for x in range(398, 474):  # brows arched high: who, me?
        y = 288 + abs(x - 436) // 3
        for d in range(7):
            put(x, y + d, INK)
    for x in range(550, 626):
        y = 288 + abs(x - 588) // 3
        for d in range(7):
            put(x, y + d, INK)
    # torn cushion halves splayed either side of the dog, stuffing out
    ellipse(268, 716, 96, 52, INK)
    ellipse(268, 710, 86, 44, SOFA)
    ellipse(300, 700, 52, 30, FLUFF)
    ellipse(756, 716, 96, 52, INK)
    ellipse(756, 710, 86, 44, SOFA)
    ellipse(724, 700, 52, 30, FLUFF)
    # fluff stuck on head and chest: evidence he ignores
    fluff_puff(512, 222, 30, rng)
    fluff_puff(420, 268, 20, rng)
    fluff_puff(600, 640, 24, rng)
    fluff_puff(512, 806, 34, rng)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
