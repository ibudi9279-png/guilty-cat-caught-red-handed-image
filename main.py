#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Candidate selection (genuine, from ~10 drafted gags): stock lines the whole
field uses ("it was already like that", crooked halo, paw still on the mug,
blame gravity / the dog) were discarded first. The winner reverses the roles:
the cat plays detective, points an accusing paw at the tipped mug under an
interrogation lamp, and closes its own case -- while a coffee-dripping raised
paw, a pawprint trail back to its feet, flat ears, darting pupils and a mouse
witness holding an "I SAW NOTHING" sign all betray it. One joke, readable in
one second: THE MUG DID IT. CASE CLOSED.

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png):
1024x1024 PNG, well under the 1 MiB gate. Deterministic (seeded texture).
"""
import math
import os
import random
import struct
import sys
import zlib

W = H = 1024
S = 2  # supersample factor, downscaled for smooth edges
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

INK = (38, 26, 22)
ORANGE = (240, 140, 52)
ORANGE_D = (205, 105, 34)
CREAM = (255, 226, 190)
PINK = (245, 130, 150)
COFFEE = (74, 42, 24)
COFFEE_L = (122, 76, 42)
RED = (205, 48, 48)


def font(size):
    from PIL import ImageFont

    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    try:
        return ImageFont.load_default(size=size * S)
    except TypeError:
        return ImageFont.load_default()


def draw_scene():
    from PIL import Image, ImageDraw, ImageFilter

    img = Image.new("RGB", (W * S, H * S), (18, 32, 52))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(20261221)

    def sc(box):
        return [v * S for v in box]

    def ellipse(box, **kw):
        if "width" in kw:
            kw["width"] *= S
        d.ellipse(sc(box), **kw)

    def poly(pts, **kw):
        if "width" in kw:
            kw["width"] *= S
        d.polygon([(x * S, y * S) for x, y in pts], **kw)

    def line(pts, fill, width):
        d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S,
               joint="curve")

    def text(xy, s, size, fill, anchor="mm", stroke=0, stroke_fill=INK):
        d.text((xy[0] * S, xy[1] * S), s, font=font(size), fill=fill,
               anchor=anchor, stroke_width=stroke * S, stroke_fill=stroke_fill,
               align="center")

    # ---- room: wall gradient + table -------------------------------------
    for y in range(H):
        t = y / H
        c = (int(26 + 10 * t), int(46 + 8 * t), int(74 - 14 * t))
        d.line([(0, y * S), (W * S, y * S)], fill=c, width=S)
    # crooked picture frame on the wall (knocked askew in the struggle)
    frame = Image.new("RGBA", (240 * S, 190 * S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rectangle([0, 0, 240 * S, 190 * S], fill=(96, 62, 34), outline=INK, width=6 * S)
    fd.rectangle([18 * S, 18 * S, 222 * S, 172 * S], fill=(196, 222, 235))
    fd.ellipse([55 * S, 65 * S, 165 * S, 125 * S], fill=(90, 160, 200), outline=INK, width=4 * S)
    fd.polygon([(160 * S, 95 * S), (205 * S, 65 * S), (205 * S, 125 * S)],
               fill=(90, 160, 200), outline=INK)
    fd.ellipse([78 * S, 85 * S, 94 * S, 101 * S], fill=INK)
    img.paste(frame.rotate(7, expand=True, resample=Image.BICUBIC),
              (26 * S, 168 * S), frame.rotate(7, expand=True, resample=Image.BICUBIC))
    d = ImageDraw.Draw(img, "RGBA")

    # table
    d.rectangle(sc([0, 706, W, H]), fill=(122, 76, 44))
    d.rectangle(sc([0, 706, W, 726]), fill=(150, 98, 58))
    for i in range(46):  # wood grain
        y = rng.uniform(735, 1010)
        x = rng.uniform(-40, 700)
        ln = rng.uniform(140, 420)
        line([(x, y), (x + ln, y + rng.uniform(-4, 4))],
             (104, 62, 34, rng.randint(70, 140)), 3)

    # ---- interrogation lamp + light cone over the mug --------------------
    poly([(742, 128), (828, 128), (985, 790), (585, 790)], fill=(255, 214, 130, 52))
    line([(785, 0), (785, 92)], INK, 7)
    poly([(712, 150), (858, 150), (818, 84), (752, 84)], fill=(44, 54, 66), outline=INK, width=5)
    ellipse([738, 132, 832, 168], fill=(255, 226, 150), outline=INK, width=4)

    # ---- caption ----------------------------------------------------------
    text((398, 72), "THE MUG DID IT.", 74, (255, 244, 214), stroke=3)

    # ---- coffee spill (under everything on the table) --------------------
    ellipse([588, 812, 992, 942], fill=COFFEE)
    ellipse([640, 832, 930, 918], fill=COFFEE_L)
    ellipse([700, 848, 860, 892], fill=(150, 100, 60))
    for x, y, r in [(596, 806, 13), (986, 824, 10), (940, 950, 12), (650, 946, 9),
                    (1010, 888, 8), (566, 872, 8)]:
        ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=COFFEE)
    # pawprint trail: spill -> cat's feet (the evidence that convicts)
    for cx, cy, a in [(592, 934, -18), (500, 962, 14), (408, 938, -12)]:
        ellipse([cx - 24, cy - 19, cx + 24, cy + 21], fill=(196, 150, 104))
        ellipse([cx - 18, cy - 14, cx + 18, cy + 16], fill=COFFEE)
        for dx, dy in [(-20, -20), (-7, -27), (7, -27), (20, -20)]:
            ellipse([cx + dx - 7, cy + dy - 8, cx + dx + 7, cy + dy + 8], fill=COFFEE)

    # ---- cat tail (behind body), tip dipped in coffee --------------------
    for pts, col, wd in [
        ([(215, 845), (120, 882), (66, 812), (86, 732), (128, 706)], ORANGE_D, 52),
        ([(215, 845), (120, 882), (66, 812), (86, 732), (128, 706)], ORANGE, 40),
    ]:
        line(pts, col, wd)
    ellipse([100, 676, 156, 732], fill=COFFEE)  # stained tail tip
    ellipse([114, 690, 142, 718], fill=COFFEE_L)

    # ---- cat body ---------------------------------------------------------
    ellipse([168, 508, 572, 898], fill=ORANGE, outline=INK, width=7)
    ellipse([252, 620, 492, 886], fill=CREAM)
    for i in range(26):  # fur strokes
        x = rng.uniform(195, 545)
        y = rng.uniform(545, 855)
        if 265 < x < 480 and y > 635:
            continue
        line([(x, y), (x + rng.uniform(-8, 8), y + rng.uniform(16, 30))],
             (ORANGE_D[0], ORANGE_D[1], ORANGE_D[2], 150), 5)
    # feet
    ellipse([218, 842, 348, 906], fill=ORANGE, outline=INK, width=6)
    ellipse([398, 842, 528, 906], fill=ORANGE, outline=INK, width=6)
    for fx in (262, 300, 442, 480):
        line([(fx, 868), (fx, 892)], INK, 5)

    # raised surrender paw, dripping coffee (left)
    line([(232, 640), (150, 545)], ORANGE_D, 62)
    line([(232, 640), (150, 545)], ORANGE, 48)
    ellipse([102, 478, 198, 574], fill=ORANGE, outline=INK, width=6)
    ellipse([128, 520, 172, 558], fill=PINK)  # pad
    for dx, dy in [(-32, -6), (-12, -22), (12, -22), (32, -6)]:
        ellipse([150 + dx - 11, 512 + dy - 12, 150 + dx + 11, 512 + dy + 12],
                fill=PINK, outline=INK, width=3)
    ellipse([104, 486, 196, 540], fill=(COFFEE[0], COFFEE[1], COFFEE[2], 215))  # coffee-soaked top
    for x, y in [(122, 592), (158, 618), (186, 586)]:
        poly([(x, y - 16), (x - 9, y + 6), (x + 9, y + 6)], fill=COFFEE)
        ellipse([x - 9, y - 2, x + 9, y + 14], fill=COFFEE)

    # accusing paw, pointing straight at the mug (right)
    line([(512, 652), (648, 598)], ORANGE_D, 62)
    line([(512, 652), (648, 598)], ORANGE, 48)
    ellipse([622, 556, 716, 640], fill=ORANGE, outline=INK, width=6)
    line([(692, 584), (756, 576)], ORANGE, 30)  # pointing toe
    ellipse([742, 560, 774, 592], fill=ORANGE, outline=INK, width=5)

    # ---- head -------------------------------------------------------------
    # flat guilty ears, splayed sideways
    poly([(232, 300), (118, 252), (196, 392)], fill=ORANGE, outline=INK, width=6)
    poly([(498, 300), (612, 252), (534, 392)], fill=ORANGE, outline=INK, width=6)
    poly([(222, 312), (152, 282), (202, 368)], fill=PINK)
    poly([(508, 312), (578, 282), (528, 368)], fill=PINK)
    ellipse([182, 208, 552, 578], fill=ORANGE, outline=INK, width=7)
    # forehead + cheek stripes
    for x in (312, 367, 422):
        line([(x, 226), (x, 282)], ORANGE_D, 13)
    for pts in [[(196, 400), (252, 412)], [(200, 452), (254, 452)],
                [(538, 400), (482, 412)], [(534, 452), (480, 452)]]:
        line(pts, ORANGE_D, 11)
    ellipse([262, 452, 472, 574], fill=CREAM)  # muzzle
    # eyes: huge, pupils darting at the viewer -- caught
    for cx in (298, 438):
        ellipse([cx - 56, 322, cx + 56, 442], fill=(255, 255, 255), outline=INK, width=6)
        ellipse([cx - 30, 356, cx + 22, 428], fill=(52, 120, 70))  # iris, shifted
        ellipse([cx - 17, 368, cx + 9, 416], fill=INK)
        ellipse([cx - 12, 374, cx + 2, 390], fill=(255, 255, 255))
    # raised inner brows: the guilty arch
    line([(248, 318), (330, 288)], INK, 11)
    line([(486, 318), (404, 288)], INK, 11)
    # nose + wavy grimace + one fang
    poly([(342, 462), (392, 462), (367, 490)], fill=PINK, outline=INK, width=4)
    wave = [(367 + i * 9, 512 + (10 if i % 2 else -4)) for i in range(-7, 8)]
    line(wave, INK, 7)
    poly([(414, 506), (436, 506), (425, 540)], fill=(255, 255, 255), outline=INK, width=3)
    # whiskers
    for pts in [[(268, 478), (150, 452)], [(268, 500), (152, 508)],
                [(466, 478), (584, 452)], [(466, 500), (582, 508)]]:
        line(pts, (255, 255, 255, 220), 5)
    # sweat drops flying off
    for x, y, r in [(168, 300, 17), (566, 292, 15), (140, 392, 12)]:
        poly([(x, y - r * 2), (x - r, y + r // 2), (x + r, y + r // 2)],
             fill=(140, 205, 245), outline=INK, width=3)
        ellipse([x - r, y - r // 2, x + r, y + r + 6], fill=(140, 205, 245),
                outline=INK, width=3)

    # detective hat, tilted, ears poking out under it
    hat = Image.new("RGBA", (430 * S, 230 * S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    hd.ellipse([10 * S, 138 * S, 420 * S, 214 * S], fill=(122, 86, 52), outline=INK, width=6 * S)
    hd.rounded_rectangle([88 * S, 18 * S, 342 * S, 168 * S], radius=46 * S,
                         fill=(146, 104, 62), outline=INK, width=6 * S)
    hd.rectangle([88 * S, 118 * S, 342 * S, 160 * S], fill=(70, 46, 30))
    hd.ellipse([188 * S, 122 * S, 242 * S, 158 * S], fill=(240, 196, 80), outline=INK, width=4 * S)
    hat = hat.rotate(-9, expand=True, resample=Image.BICUBIC)
    img.paste(hat, (150 * S, 44 * S), hat)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the accused: tipped red mug, dizzy X eyes -----------------------
    mug = Image.new("RGBA", (340 * S, 300 * S), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug)
    md.arc([218 * S, 74 * S, 330 * S, 226 * S], start=-78, end=78,
           fill=RED, width=30 * S)  # handle
    md.rounded_rectangle([28 * S, 34 * S, 252 * S, 268 * S], radius=34 * S,
                         fill=RED, outline=INK, width=7 * S)
    md.rectangle([28 * S, 196 * S, 252 * S, 232 * S], fill=(255, 240, 220))
    md.ellipse([28 * S, 14 * S, 252 * S, 76 * S], fill=(255, 240, 220), outline=INK, width=6 * S)
    md.ellipse([52 * S, 26 * S, 228 * S, 64 * S], fill=COFFEE)  # last of the coffee
    for cx in (96, 184):  # X X eyes
        for dx, dy in [(-17, -17), (17, 17)]:
            md.line([(cx - 17) * S, (128 - 17) * S, (cx + 17) * S, (128 + 17) * S],
                    fill=INK, width=10 * S)
            md.line([(cx - 17) * S, (128 + 17) * S, (cx + 17) * S, (128 - 17) * S],
                    fill=INK, width=10 * S)
            break
    md.arc([112 * S, 138 * S, 168 * S, 186 * S], start=200, end=340, fill=INK, width=8 * S)
    mug = mug.rotate(102, expand=True, resample=Image.BICUBIC)  # knocked over
    img.paste(mug, (632 * S, 596 * S), mug)
    d = ImageDraw.Draw(img, "RGBA")
    # steam curls off the fresh spill
    for x0 in (700, 792, 884):
        pts = [(x0 + 26 * math.sin(t / 34.0), 796 - t) for t in range(0, 118, 10)]
        line(pts, (255, 255, 255, 72), 15)

    # ---- evidence tents ----------------------------------------------------
    for cx, cy, n in [(622, 788, "1"), (548, 902, "2"), (972, 782, "3")]:
        poly([(cx - 34, cy + 30), (cx + 34, cy + 30), (cx, cy - 38)],
             fill=(250, 205, 60), outline=INK, width=5)
        text((cx, cy + 8), n, 40, INK)

    # ---- mouse witness: saw nothing, says the sign ------------------------
    ellipse([888, 584, 980, 684], fill=(158, 162, 172), outline=INK, width=5)
    ellipse([888, 532, 936, 580], fill=(158, 162, 172), outline=INK, width=4)
    ellipse([898, 542, 926, 570], fill=PINK)
    ellipse([932, 532, 980, 580], fill=(158, 162, 172), outline=INK, width=4)
    ellipse([942, 542, 970, 570], fill=PINK)
    ellipse([904, 612, 916, 624], fill=INK)  # eye looking firmly away
    line([(888, 662), (830, 700)], (200, 150, 160), 7)  # tail
    poly([(892, 624), (862, 640), (894, 650)], fill=PINK, outline=INK, width=3)  # nose
    for pts in [[(880, 632), (832, 620)], [(880, 644), (834, 650)]]:
        line(pts, (255, 255, 255, 200), 4)
    d.rounded_rectangle(sc([788, 440, 1004, 544]), radius=12 * S,
                        fill=(255, 250, 235), outline=INK, width=5 * S)
    text((896, 476), "I SAW", 38, INK)
    text((896, 518), "NOTHING", 38, INK)
    line([(896, 544), (922, 590)], INK, 8)  # sign pole

    # ---- CASE CLOSED stamp --------------------------------------------------
    stamp = Image.new("RGBA", (420 * S, 120 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([8 * S, 8 * S, 412 * S, 112 * S], radius=16 * S,
                         outline=RED, width=9 * S)
    sd.text((210 * S, 62 * S), "CASE CLOSED", font=font(56), fill=RED, anchor="mm")
    stamp = stamp.rotate(11, expand=True, resample=Image.BICUBIC)
    img.paste(stamp, (584 * S, 182 * S), stamp)
    d = ImageDraw.Draw(img, "RGBA")

    # vignette + seeded grain for a crafted, detailed finish
    vig = Image.new("L", (W * S, H * S), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260 * S, -260 * S, (W + 260) * S, (H + 260) * S], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180 * S))
    img = Image.composite(img, Image.new("RGB", img.size, (6, 10, 18)), vig)
    px = img.load()
    for _ in range(26000):
        x = rng.randrange(W * S)
        y = rng.randrange(H * S)
        r, g, b = px[x, y]
        n = rng.randint(-13, 13)
        px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)),
                    max(0, min(255, b + n)))

    return img.resize((W, H), Image.LANCZOS)


def fallback_png(path):
    """Stdlib-only valid PNG if Pillow is unavailable in the sandbox."""
    rows = []
    for y in range(H):
        row = bytearray(b"\x00")
        for x in range(W):
            cat = (x - 367) ** 2 + (y - 400) ** 2 < 190 ** 2
            mug = (x - 800) ** 2 + (y - 760) ** 2 < 110 ** 2
            row += bytes(ORANGE if cat else RED if mug else (24, 42, 68))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def check_gate(path):
    """Gate guard: whole PNG, <=1024x1024, <=1 MiB -- fail loudly, never ship bad."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return False, "entry.png is not a PNG"
    w, h = struct.unpack(">II", head[16:24])
    if w > 1024 or h > 1024 or size > 1048576:
        return False, f"gate violated: {w}x{h}, {size} bytes"
    return True, f"entry.png {w}x{h} {size} bytes"


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    try:
        img = draw_scene()
        img.save(OUT, "PNG", optimize=True)
    except ImportError:
        fallback_png(OUT)
    ok, msg = check_gate(OUT)
    print(msg, file=sys.stdout if ok else sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
