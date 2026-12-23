"""It Was Already Like That.

A square picture of a cat sitting very calmly beside a mug it definitely
did not knock over. Rendered with Pillow at 2x and downscaled for smooth
edges; writes /output/entry.png (1024x1024).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor
W = 1024 * S


def pt(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def blob(d, cx, cy, rx, ry, wobble, seed, fill):
    """An organic puddle shape."""
    rng = random.Random(seed)
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        r = 1.0 + wobble * math.sin(3 * a + seed) + rng.uniform(-0.05, 0.05)
        pts.append(pt(cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d.polygon(pts, fill=fill)


def main():
    img = Image.new("RGB", (W, W), (250, 231, 199))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- room: warm wall, soft light, tabletop ---------------------------
    for y in range(0, 1024, 4):
        t = y / 1024
        col = (int(252 - 26 * t), int(233 - 34 * t), int(201 - 44 * t))
        d.rectangle(box(0, y, 1024, y + 4), fill=col)
    # window light pool on the wall
    d.ellipse(box(560, -260, 1180, 420), fill=(255, 244, 214, 90))
    # picture frame, slightly crooked (someone bumped it)
    frame = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(box(96, 84, 356, 300), radius=14 * S, fill=(146, 96, 58))
    fd.rounded_rectangle(box(116, 104, 336, 280), radius=8 * S, fill=(199, 226, 232))
    fd.ellipse(box(238, 128, 300, 190), fill=(255, 205, 92))          # sun
    fd.polygon([pt(116, 280), pt(210, 196), pt(286, 280)], fill=(122, 176, 120))
    fd.polygon([pt(210, 280), pt(292, 214), pt(336, 280)], fill=(94, 150, 98))
    frame = frame.rotate(3.2, resample=Image.BICUBIC, center=pt(226, 100))
    img.paste(frame, (0, 0), frame)
    d = ImageDraw.Draw(img, "RGBA")

    # tabletop
    d.rectangle(box(0, 700, 1024, 1024), fill=(176, 118, 74))
    d.rectangle(box(0, 700, 1024, 722), fill=(198, 140, 92))
    for i, yy in enumerate(range(748, 1024, 56)):
        d.line([pt(0, yy), pt(1024, yy + (6 if i % 2 else -4))],
               fill=(156, 100, 60, 120), width=3 * S)

    # soft shadows
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(box(150, 842, 620, 952), fill=(70, 38, 18, 110))       # cat
    sd.ellipse(box(600, 850, 990, 950), fill=(70, 38, 18, 90))        # mug + spill
    img.paste(shadow.filter(ImageFilter.GaussianBlur(18 * S)), (0, 0),
              shadow.filter(ImageFilter.GaussianBlur(18 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the evidence: coffee spill --------------------------------------
    blob(d, 790, 902, 196, 52, 0.16, 7, (92, 52, 28))
    blob(d, 790, 898, 178, 44, 0.16, 7, (116, 68, 36))
    blob(d, 742, 888, 90, 22, 0.2, 11, (140, 88, 48))                 # sheen
    for (x, y, r) in [(592, 884, 13), (618, 926, 9), (972, 872, 11),
                      (944, 934, 8), (660, 856, 7), (896, 842, 6)]:
        d.ellipse(box(x - r, y - r * 0.62, x + r, y + r * 0.62), fill=(104, 60, 32))
    # a trail of tiny coffee paw prints walking away from the scene
    for (x, y, a) in [(612, 948, -18), (548, 972, 14), (478, 950, -12)]:
        for dx, dy, r in [(0, 0, 11), (-15, -11, 6), (0, -15, 6), (15, -11, 6)]:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            px, py = x + dx * ca - dy * sa, y + dx * sa + dy * ca
            d.ellipse(box(px - r, py - r * 0.8, px + r, py + r * 0.8),
                      fill=(96, 54, 30, 190))

    # ---- the mug, on its side, mouth toward the spill --------------------
    mug = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug)
    # body drawn upright on a layer, then tipped over
    md.rounded_rectangle(box(700, 640, 880, 880), radius=26 * S, fill=(66, 128, 168))
    md.rectangle(box(700, 700, 880, 726), fill=(240, 244, 246))       # stripe
    md.rectangle(box(700, 806, 880, 830), fill=(240, 244, 246))
    md.ellipse(box(700, 616, 880, 688), fill=(52, 104, 140))          # rim
    md.ellipse(box(716, 626, 864, 678), fill=(74, 42, 22))            # coffee inside
    md.arc(box(862, 676, 968, 826), start=300, end=120, fill=(52, 104, 140),
           width=26 * S)                                              # handle
    md.ellipse(box(726, 740, 762, 776), fill=(255, 255, 255, 70))     # gloss
    mug = mug.rotate(-96, resample=Image.BICUBIC, center=pt(790, 800))
    img.paste(mug, (0, 0), mug)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the suspect ------------------------------------------------------
    fur = (238, 156, 74)
    fur_dark = (214, 122, 48)
    cream = (253, 238, 214)
    outline = (146, 82, 36)

    # tail curling around, tip twitching up
    d.line([pt(540, 880), pt(650, 906), pt(716, 862), pt(700, 788)],
           fill=fur, width=52 * S, joint="curve")
    for (x, y) in [(646, 900), (692, 872), (708, 826)]:
        d.line([pt(x - 16, y - 20), pt(x + 18, y + 16)], fill=fur_dark, width=13 * S)
    d.ellipse(box(668, 748, 732, 812), fill=cream)                    # tail tip

    # body: a calm, upright loaf
    d.ellipse(box(196, 512, 574, 928), fill=fur)
    d.ellipse(box(268, 606, 502, 918), fill=cream)                    # belly
    for i in range(4):                                                # side stripes
        y = 600 + i * 66
        d.arc(box(196, y, 330, y + 92), start=96, end=196, fill=fur_dark, width=15 * S)
        d.arc(box(440, y, 574, y + 92), start=-16, end=84, fill=fur_dark, width=15 * S)

    # front legs, neatly together (very proper, very innocent)
    for x in (322, 414):
        d.rounded_rectangle(box(x, 742, x + 64, 916), radius=30 * S, fill=fur)
        d.ellipse(box(x - 6, 872, x + 70, 926), fill=cream)
        for tx in (x + 18, x + 38):
            d.line([pt(tx, 896), pt(tx, 916)], fill=outline, width=4 * S)
    # haunches
    d.ellipse(box(168, 756, 330, 928), fill=fur)
    d.ellipse(box(452, 756, 600, 928), fill=fur)
    d.ellipse(box(196, 868, 322, 930), fill=cream)
    d.ellipse(box(470, 868, 592, 930), fill=cream)

    # one paw still raised mid-air, nowhere near the mug, obviously
    d.line([pt(512, 668), pt(606, 596)], fill=fur, width=58 * S)
    d.ellipse(box(566, 540, 660, 634), fill=cream)
    for (x, y, r) in [(596, 600, 15), (576, 566, 9), (604, 556, 9), (630, 568, 9)]:
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(244, 160, 160))  # toe beans
    # a single coffee drip falling from that paw
    d.polygon([pt(600, 636), pt(588, 668), pt(612, 668)], fill=(104, 60, 32))
    d.ellipse(box(586, 662, 614, 692), fill=(104, 60, 32))

    # head
    d.polygon([pt(238, 372), pt(262, 196), pt(368, 300)], fill=fur)   # ears
    d.polygon([pt(532, 372), pt(508, 196), pt(402, 300)], fill=fur)
    d.polygon([pt(266, 336), pt(280, 244), pt(338, 306)], fill=(248, 178, 178))
    d.polygon([pt(504, 336), pt(490, 244), pt(432, 306)], fill=(248, 178, 178))
    d.ellipse(box(202, 258, 568, 610), fill=fur)
    for dx in (-56, 0, 56):                                           # forehead stripes
        d.line([pt(385 + dx, 272), pt(385 + dx * 0.8, 330)], fill=fur_dark, width=14 * S)
    d.ellipse(box(268, 442, 502, 606), fill=cream)                    # muzzle

    # wide innocent eyes, looking anywhere but at the mug
    for cx in (308, 462):
        d.ellipse(box(cx - 56, 362, cx + 56, 478), fill=(255, 255, 255))
        d.ellipse(box(cx - 56, 362, cx + 56, 478), outline=outline, width=5 * S)
        # iris + pupil pushed up-left, away from the scene of the crime
        d.ellipse(box(cx - 44, 368, cx + 8, 434), fill=(86, 150, 96))
        d.ellipse(box(cx - 34, 378, cx - 4, 424), fill=(28, 24, 22))
        d.ellipse(box(cx - 30, 382, cx - 14, 398), fill=(255, 255, 255))
        d.ellipse(box(cx - 12, 406, cx - 2, 416), fill=(255, 255, 255))
    # raised brows: who, me?
    d.arc(box(252, 318, 364, 392), start=196, end=322, fill=outline, width=9 * S)
    d.arc(box(406, 318, 518, 392), start=218, end=344, fill=outline, width=9 * S)

    # nose and a tiny, shocked little mouth
    d.polygon([pt(362, 492), pt(408, 492), pt(385, 518)], fill=(232, 116, 132))
    d.ellipse(box(366, 532, 404, 574), fill=(122, 62, 52))
    d.ellipse(box(374, 550, 396, 572), fill=(226, 130, 140))
    # blush
    d.ellipse(box(232, 482, 312, 526), fill=(248, 168, 150, 130))
    d.ellipse(box(458, 482, 538, 526), fill=(248, 168, 150, 130))
    # whiskers, perfectly still
    for sgn, x0 in ((-1, 300), (1, 470)):
        for dy, tilt in ((-16, -22), (2, 0), (20, 24)):
            d.line([pt(x0, 508 + dy), pt(x0 + sgn * 128, 508 + dy + tilt)],
                   fill=(120, 84, 52), width=5 * S)

    # halo of innocence (self-awarded)
    d.ellipse(box(282, 128, 488, 196), outline=(255, 205, 84), width=17 * S)
    d.ellipse(box(282, 128, 488, 196), outline=(255, 232, 160), width=6 * S)

    img = img.resize((1024, 1024), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", img.size)


if __name__ == "__main__":
    main()
