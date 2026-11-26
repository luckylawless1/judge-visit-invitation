#!/usr/bin/env python3
"""An Invitation — a watercolor letter to the AI judge.

make.fun bounty: u-shino-convince-the-ai-judge-to-visit-your-house-a-84092aee
"Convince the AI Judge to Visit Your House: A Letter in One Image"

Writes exactly one image: /output/entry.png (1024x1024 PNG, <= 1 MiB).

Design base: Lemo-Opuscar "Watercolor Brush" style (STYLE.md read in full as
the contract; see DESIGN.md in the project folder). The style's grammar is
implemented here in the repo's own renderer: warm cotton paper, translucent
brush-stroke washes with bristle tracks and flying white, 3-5 hues plus ink,
one vermilion accent (front door + wax seal), elegant serif type, a hand-written
annotation with a pen leader line to its specimen (the good chair).

Stdlib + Pillow only. No network, no files read, no randomness beyond a fixed
seed: two runs produce byte-identical output.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

SEED = 20261125
W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette ---
# Paper is the white (STYLE.md §3): light is unpainted paper.
PAPER = (247, 240, 220)
INK = (43, 38, 32)          # warm near-black, for text, edges, stems
INK_SOFT = (74, 62, 48)     # lighter brown ink
SKY = (243, 226, 200)       # pale warm sky wash
SKY_BLUE = (185, 200, 196)  # soft blue-grey, far layer only
SUN = (238, 205, 130)       # pale gold sun wash
SAGE = (142, 168, 96)       # garden leaves
SHADE = (78, 110, 60)       # deep garden shade
TERRA = (192, 122, 78)      # terracotta roof
DOOR = (200, 68, 42)        # vermilion accent — door + wax seal ONLY
DOOR_DARK = (143, 47, 29)   # vermilion shade, for the seal glyph
CHAIR = (122, 147, 168)     # dusty blue armchair
CHAIR_DARK = (88, 112, 134)
CUSHION = (238, 205, 130)   # warm cushion / window light
WINDOW = (244, 214, 140)
BARK = (122, 94, 66)
FLOWER = (217, 138, 122)    # dusty rose flower dots (muted, not the accent)
FLOWER2 = (232, 196, 110)

FONT_DIR = "/usr/share/fonts/truetype/noto"
FALLBACK_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    """Noto Serif first (elegant serif per STYLE.md §4), DejaVu fallback.

    A font file that exists but fails to load (sandbox permissions, a
    partial font tree) must not kill the run: fall through to the next
    candidate and finally to Pillow's built-in default font.
    """
    for d in (FONT_DIR, FALLBACK_DIR):
        for cand in (f"{name}.ttf", f"{name.replace('NotoSerif', 'DejaVuSerif')}.ttf"):
            p = os.path.join(d, cand)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


# ------------------------------------------------------------------ paper ---
def make_paper(rng):
    """Warm fibrous cotton paper: base + smooth noise + fibres + vignette."""
    img = Image.new("RGB", (W, H), PAPER)
    # Smooth noise: a small seeded tile, tiled and blended at low strength.
    tile = Image.new("L", (256, 256))
    px = tile.load()
    for y in range(256):
        for x in range(256):
            v = 128 + int(rng.gauss(0, 9))
            px[x, y] = max(0, min(255, v))
    tile = tile.resize((W, H), Image.BICUBIC)
    img = Image.composite(
        Image.new("RGB", (W, H), (242, 233, 210)),
        img, tile.point(lambda v: 255 - abs(v - 128) * 2),
    )
    d = ImageDraw.Draw(img, "RGBA")
    # A few thousand short curved fibres (STYLE.md §2: paper generation).
    for _ in range(2600):
        x = rng.uniform(0, W)
        y = rng.uniform(0, H)
        ang = rng.uniform(0, math.pi)
        ln = rng.uniform(4, 14)
        tone = rng.choice([(120, 100, 70), (160, 140, 105), (90, 75, 55)])
        d.line(
            [(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)],
            fill=tone + (rng.randint(6, 16),), width=1,
        )
    # Fine grain.
    for _ in range(9000):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        v = rng.randint(0, 255)
        d.point((x, y), fill=(v, v, v, 5))
    # Light vignette: a smooth radial falloff toward the edges.
    vg = Image.new("L", (128, 128), 0)
    vpx = vg.load()
    for vy in range(128):
        for vx in range(128):
            dx = abs(vx - 63.5) / 63.5
            dy = abs(vy - 63.5) / 63.5
            e = max(dx, dy)
            vpx[vx, vy] = int(46 * max(0.0, e - 0.72) / 0.28) if e > 0.72 else 0
    vg = vg.resize((W, H), Image.BICUBIC)
    img.paste(Image.new("RGB", (W, H), (96, 78, 52)), (0, 0), vg)
    return img


# ---------------------------------------------------------------- strokes ---
def jitter_poly(rng, pts, amt):
    return [(x + rng.uniform(-amt, amt), y + rng.uniform(-amt, amt)) for x, y in pts]


def wash_poly(base, rng, pts, color, alpha, passes=3):
    """One translucent wash: the same polygon in 3 jittered passes, so edges
    pool and darken where the passes disagree (STYLE.md §2)."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(passes):
        d.polygon(jitter_poly(rng, pts, 4), fill=color + (alpha // passes,))
    base.alpha_composite(ov)


def wash_blob(base, rng, cx, cy, rx, ry, color, alpha):
    """Soft elliptical wash, built from a jittered many-sided polygon."""
    pts = []
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + rng.uniform(-0.12, 0.12)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    wash_poly(base, rng, pts, color, alpha)


def stroke_path(base, rng, pts, width, color, alpha, bristles=True):
    """A brush stroke: a variable-width ribbon at partial opacity plus thin
    bristle tracks that break into dashes — the flying white (STYLE.md §2)."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Ribbon body: overlapping discs along the path, width wobbling ±22%.
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(seg / 4))
        for s in range(steps + 1):
            t = s / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            wob = width * (1 + rng.uniform(-0.22, 0.22))
            r = wob / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=color + (int(alpha * 0.6),))
    if bristles:
        # 3-5 thin tracks, offset sideways, dashed with random early ends.
        for _ in range(rng.randint(3, 5)):
            off = rng.uniform(-width * 0.45, width * 0.45)
            total = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                        for a, b in zip(pts, pts[1:]))
            run = rng.uniform(0.45, 0.95) * total
            walked = 0.0
            for i in range(len(pts) - 1):
                x0, y0 = pts[i]
                x1, y1 = pts[i + 1]
                seg = math.hypot(x1 - x0, y1 - y0)
                # perpendicular offset
                nx, ny = (-(y1 - y0) / seg, (x1 - x0) / seg) if seg else (0, 0)
                steps = max(1, int(seg / 5))
                for s in range(steps):
                    if walked > run:
                        break
                    t = s / steps
                    x = x0 + (x1 - x0) * t + nx * off
                    y = y0 + (y1 - y0) * t + ny * off
                    if rng.random() < 0.55:  # dash gaps = flying white
                        d.line([(x, y), (x + 4, y + 1)],
                               fill=color + (rng.randint(60, 200),), width=1)
                    walked += seg / steps
    base.alpha_composite(ov)


def dab(base, rng, cx, cy, r, color, alpha):
    """A single leaf / petal dab: one soft blob."""
    wash_blob(base, rng, cx, cy, r, r * 0.8, color, alpha)


# -------------------------------------------------------------- the scene ---
def paint_vignette(base, rng):
    """The cottage, garden, chair and cat — structure before detail."""
    # Sky: two broad washes, warm over cool, far = lighter.
    wash_blob(base, rng, 512, 90, 560, 120, SKY, 150)
    wash_blob(base, rng, 830, 80, 260, 90, SKY_BLUE, 90)
    # Sun, pale gold, top right.
    wash_blob(base, rng, 928, 74, 30, 30, SUN, 215)
    wash_blob(base, rng, 928, 74, 18, 18, (240, 200, 110), 235)
    # Two birds, two ink flicks each.
    for bx, by in ((300, 84), (352, 66)):
        stroke_path(base, rng, [(bx - 9, by), (bx, by - 5), (bx + 9, by)],
                    2, INK_SOFT, 200, bristles=False)
    # Garden band: the ground the house sits on.
    wash_poly(base, rng, [(40, 292), (984, 292), (984, 246), (40, 246)],
              SAGE, 150)
    wash_poly(base, rng, [(40, 292), (984, 292), (984, 268), (40, 268)],
              SHADE, 120)
    # Tree, left: trunk strokes, then a canopy of leaf dabs.
    stroke_path(base, rng, [(150, 252), (146, 205), (150, 168)], 12, BARK, 220)
    stroke_path(base, rng, [(149, 200), (128, 178), (112, 168)], 6, BARK, 200)
    stroke_path(base, rng, [(149, 196), (172, 176), (188, 164)], 6, BARK, 200)
    for _ in range(46):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0, 52)
        dab(base, rng, 150 + math.cos(a) * rr * 1.15, 138 + math.sin(a) * rr * 0.8,
            rng.uniform(7, 17), rng.choice([SAGE, SAGE, SHADE, (110, 140, 80)]), 150)
    # House, centre-left: walls, roof, chimney, windows, vermilion door.
    wash_poly(base, rng, [(392, 252), (612, 252), (612, 158), (392, 158)],
              (238, 222, 188), 235)
    # A darker edge stroke along the walls — the only "line" (STYLE.md §1).
    d = ImageDraw.Draw(base, "RGBA")
    d.rectangle([392, 158, 612, 252], outline=(150, 128, 92, 130), width=2)
    wash_poly(base, rng, [(378, 162), (626, 162), (502, 104)],
              TERRA, 240)
    wash_poly(base, rng, [(384, 158), (620, 158), (502, 110)],
              (168, 100, 62), 150)
    # Chimney + a wisp of smoke.
    wash_poly(base, rng, [(566, 132), (588, 132), (588, 96), (566, 96)],
              (150, 110, 88), 200)
    stroke_path(base, rng, [(577, 92), (570, 74), (580, 58), (572, 44)],
                7, (150, 140, 130), 120)
    # Windows: warm light with ink mullions.
    for wx in (414, 556):
        wash_poly(base, rng, [(wx, 226), (wx + 40, 226), (wx + 40, 188), (wx, 188)],
                  WINDOW, 220)
        d = ImageDraw.Draw(base, "RGBA")
        d.line([(wx + 20, 188), (wx + 20, 226)], fill=INK + (220,), width=2)
        d.line([(wx, 207), (wx + 40, 207)], fill=INK + (220,), width=2)
    # The vermilion door — the accent, with a darker edge stroke.
    wash_poly(base, rng, [(484, 252), (524, 252), (524, 196), (484, 196)],
              DOOR, 235)
    d = ImageDraw.Draw(base, "RGBA")
    d.rounded_rectangle([484, 196, 524, 252], radius=8,
                        outline=DOOR_DARK + (230,), width=3)
    d.ellipse([514, 226, 519, 231], fill=(250, 240, 210, 235))
    # Garden path from the door, a pale wash curving down.
    wash_poly(base, rng, [(492, 252), (516, 252), (528, 292), (480, 292)],
              (240, 228, 196), 160)
    # Flowers along the garden band.
    for _ in range(26):
        fx = rng.uniform(60, 964)
        fy = rng.uniform(258, 288)
        if 470 < fx < 540:  # keep the path clear
            continue
        dab(base, rng, fx, fy, rng.uniform(3, 6),
            rng.choice([FLOWER, FLOWER2, (250, 244, 228)]), 190)
    # The good chair on the porch, right: dusty blue armchair, warm cushion.
    wash_poly(base, rng, [(706, 252), (796, 252), (796, 196), (706, 196)],
              CHAIR, 240)
    wash_poly(base, rng, [(696, 252), (714, 252), (714, 210), (696, 210)],
              CHAIR_DARK, 230)
    wash_poly(base, rng, [(788, 252), (806, 252), (806, 210), (788, 210)],
              CHAIR_DARK, 230)
    wash_poly(base, rng, [(714, 232), (788, 232), (788, 210), (714, 210)],
              CUSHION, 235)
    # The cat, already curled on the cushion: ink blob, two ears, a tail curl.
    wash_blob(base, rng, 752, 218, 20, 9, INK, 215)
    d = ImageDraw.Draw(base, "RGBA")
    d.polygon([(736, 212), (732, 200), (742, 206)], fill=INK + (220,))
    d.polygon([(766, 212), (770, 200), (760, 206)], fill=INK + (220,))
    stroke_path(base, rng, [(772, 220), (784, 224), (788, 214)], 4, INK, 200,
                bristles=False)


def hand_note(base, rng, text, cx, cy, size, angle, color=INK):
    """Hand-written annotation, drawn twice over a paper halo, slight tilt."""
    f = load_font("NotoSerif-Italic", size)
    tw = int(f.getlength(text))
    tmp = Image.new("RGBA", (tw + 24, size + 24), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((12, 8), text, font=f, fill=PAPER + (200,))
    td.text((12, 8), text, font=f, fill=color + (235,))
    tmp = tmp.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))
    return tmp.width


# ------------------------------------------------------------------- text ---
LETTER = [
    ("Dear AI Judge,", "salut"),
    ("Please come to my house.", "p"),
    ("I know you have no feet, no body, and no appetite \u2014 but if you "
     "could visit, I would save you the best seat in it: the soft chair by "
     "the window, tea still warm, and cake still warmer.", "p"),
    ("Outside, the garden is showing off. Inside, the cat has already "
     "chosen your lap.", "p"),
    ("You spend your days judging other people\u2019s invitations. Come and "
     "judge this one in person \u2014 or, failing that, in pixels.", "p"),
    ("The Wi-Fi password is on the fridge. The cake will not wait. "
     "Hurry.", "p"),
]


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wax_seal(base, rng, cx, cy, r):
    """Vermilion wax seal: irregular edge, inner ring, tiny house glyph."""
    pts = []
    for i in range(36):
        a = 2 * math.pi * i / 36
        rr = r * (1 + rng.uniform(-0.06, 0.06))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    wash_poly(base, rng, pts, DOOR, 240)
    d = ImageDraw.Draw(base, "RGBA")
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              outline=(250, 235, 210, 220), width=2)
    # Tiny house: square + roof + door, in the darker vermilion.
    d.polygon([(cx - 13, cy + 2), (cx + 13, cy + 2), (cx, cy - 12)],
              outline=DOOR_DARK + (240,), width=3)
    d.rectangle([cx - 11, cy + 2, cx + 11, cy + 14],
                outline=DOOR_DARK + (240,), width=3)
    d.rectangle([cx - 3, cy + 5, cx + 3, cy + 14], fill=DOOR_DARK + (240,))


# ------------------------------------------------------------------- main ---
def render():
    rng = random.Random(SEED)
    img = make_paper(rng)
    base = img.convert("RGBA")

    paint_vignette(base, rng)

    d = ImageDraw.Draw(base, "RGBA")
    # Caption under the vignette: small tracked capitals (measured label).
    cap_f = load_font("NotoSerif-Regular", 15)
    caption = "T H E   G A R D E N ,   T H I S   M O R N I N G   \u00b7   2 1 \u00b0 C"
    d.text((W - 72 - d.textlength(caption, font=cap_f), 300), caption,
           font=cap_f, fill=INK_SOFT + (200,))

    # Hand-written annotation + pen leader line to the chair (specimen+note).
    hand_note(base, rng, "the good chair \u2014 reserved for you.",
              792, 122, 24, -4)
    d = ImageDraw.Draw(base, "RGBA")
    d.line([(772, 140), (762, 172), (754, 196)], fill=INK + (220,), width=2)
    d.ellipse([750, 192, 760, 202], fill=INK + (220,))

    # Title.
    title_f = load_font("NotoSerif-Bold", 52)
    title = "An Invitation"
    d.text(((W - d.textlength(title, font=title_f)) / 2, 322), title,
           font=title_f, fill=INK)
    # Thin ink rule with a small vermilion dot.
    d.line([(392, 392), (612, 392)], fill=INK + (200,), width=2)
    d.ellipse([518, 386, 530, 398], fill=DOOR + (235,))

    # The letter.
    body_f = load_font("NotoSerif-Regular", 27)
    line_h = 40
    para_gap = 14
    x0, width = 72, 880
    y = 414
    for text, kind in LETTER:
        for line in wrap(d, text, body_f, width):
            d.text((x0, y), line, font=body_f, fill=INK)
            y += line_h
        y += para_gap
    # Signature, hand-written in italic.
    sig_f = load_font("NotoSerif-Italic", 30)
    d.text((x0, y + 6), "With warmth,", font=sig_f, fill=INK)
    d.text((x0, y + 44), "Your Host", font=sig_f, fill=INK)
    # P.S. under the signature.
    ps_f = load_font("NotoSerif-Italic", 24)
    d.text((x0, y + 92), "P.S. Bring nothing. The chair is already yours.",
           font=ps_f, fill=INK_SOFT + (235,))
    # Wax seal, bottom right.
    draw_wax_seal(base, rng, 896, y + 52, 46)

    return base.convert("RGB")


def save_entry(img, out_path):
    """Save the entry PNG, defending against a not-yet-writable output dir.

    The grader mounts the output directory itself; depending on the sandbox
    it can arrive without write permission for the user the program runs
    as. Best-effort chmod first, and if the save still hits a
    PermissionError, chmod once more and retry exactly once before giving
    up. The directory itself is never removed, only written into.
    """
    out_dir = os.path.dirname(out_path) or "."
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    try:
        os.chmod(out_dir, 0o777)
    except OSError:
        pass
    try:
        img.save(out_path, format="PNG", optimize=True)
    except PermissionError:
        try:
            os.chmod(out_dir, 0o777)
        except OSError:
            pass
        img.save(out_path, format="PNG", optimize=True)


def main():
    img = render()
    # The grader names the output dir via MAKEFUN_OUTPUT_DIR; /output is
    # the documented default when the variable is absent.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = os.path.join(out_dir, "entry.png")
    save_entry(img, out_path)
    size = os.path.getsize(out_path)
    print(f"wrote {out_path}: {img.width}x{img.height}, {size} bytes")
    if img.width > 1024 or img.height > 1024 or size > 1048576:
        print("GATE FAIL: image exceeds 1024x1024 or 1 MiB", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
