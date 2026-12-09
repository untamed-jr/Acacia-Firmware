"""Drawing kit for the Acacia theme: 1-bit pixel art for the Flipper Zero screen.

Images are Pillow 'L' images where INK (255) is a lit pixel and CLR (0) is background.
`to_png_1bit` converts to what Flipper tooling expects: black ink on white.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageOps

INK, CLR = 255, 0

FONT = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    ".": ".....|.....|.....|.....|.....|.....|..#..",
}


def new(w=128, h=64):
    return Image.new("L", (w, h), CLR)


def to_png_1bit(img):
    """Ink -> black, background -> white, mode '1' (what asset_packer expects)."""
    return ImageOps.invert(img.point(lambda v: 255 if v > 127 else 0)).convert("1")


def from_png_1bit(path):
    """Load a stock Flipper PNG (black ink on white) into this module's convention."""
    return ImageOps.invert(Image.open(path).convert("L")).point(lambda v: 255 if v > 127 else 0)


# ------------------------------------------------------------------ text
def text(img, x, y, s, scale=1, adv=None, color=INK):
    px = img.load()
    W, H = img.size
    adv = adv if adv is not None else 6 * scale
    for i, ch in enumerate(s):
        for ry, row in enumerate(FONT[ch].split("|")):
            for rx, c in enumerate(row):
                if c != "#":
                    continue
                for dy in range(scale):
                    for dx in range(scale):
                        X, Y = x + i * adv + rx * scale + dx, y + ry * scale + dy
                        if 0 <= X < W and 0 <= Y < H:
                            px[X, Y] = color


def text_w(s, scale=1, adv=None):
    adv = adv if adv is not None else 6 * scale
    return adv * (len(s) - 1) + 5 * scale


def ctext(img, cx, y, s, scale=1, adv=None, color=INK):
    text(img, cx - text_w(s, scale, adv) // 2, y, s, scale, adv, color)


# ------------------------------------------------------------------ helpers
def haloed(img, draw_fn):
    """Draw in ink with a 1px clear outline, so a shape reads over busy backgrounds."""
    m = new(*img.size)
    draw_fn(ImageDraw.Draw(m))
    halo = m.filter(ImageFilter.MaxFilter(3))
    img.paste(CLR, mask=halo)
    img.paste(INK, mask=m)


def dither(img, box, density=2, phase=0, mask=None):
    x0, y0, x1, y1 = [int(v) for v in box]
    W, H = img.size
    px = img.load()
    mp = mask.load() if mask is not None else None
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            if mp is not None and not mp[x, y]:
                continue
            if density == 2 and (x + y + phase) % 2 == 0:
                px[x, y] = INK
            elif density == 4 and x % 2 == 0 and (y + phase) % 2 == 0:
                px[x, y] = INK


def sparkle(img, x, y, r=2):
    d = ImageDraw.Draw(img)
    d.line([(x - r, y), (x + r, y)], fill=INK)
    d.line([(x, y - r), (x, y + r)], fill=INK)


def shift(img, dx, dy):
    out = new(*img.size)
    out.paste(img, (dx, dy))
    return out


# ------------------------------------------------------------------ symbols
def square_and_compasses(img, cx, top, size=1.0, with_g=True):
    s = size

    def P(x, y):
        return (cx + x * s, top + y * s)

    d = ImageDraw.Draw(img)
    d.line([P(-22, 30), P(0, 52), P(22, 30)], fill=INK, width=max(2, round(4 * s)))

    def comp(dd):
        w = max(1, round(3 * s))
        dd.line([P(0, 2), P(-17, 47)], fill=INK, width=w)
        dd.line([P(0, 2), P(17, 47)], fill=INK, width=w)
        dd.ellipse([P(-3, -1), P(3, 5)], fill=INK)

    haloed(img, comp)
    if with_g:
        if s >= 0.8:
            text(img, round(cx - 2), round(top + 22 * s), "G")
        else:
            gx, gy = round(cx), round(top + 25 * s)
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], outline=INK)


def eye_in_triangle(
    img, cx, cy, r, rays_phase=None, blink=False, look=0, no_down=False, tear=False, closed_sad=False, ray_scale=1.0
):
    d = ImageDraw.Draw(img)
    pts = [(cx, cy - r), (cx - r * 0.95, cy + r * 0.55), (cx + r * 0.95, cy + r * 0.55)]
    if rays_phase is not None:
        n = 16
        for i in range(n):
            a = 2 * math.pi * (i + rays_phase * 0.5) / n
            if no_down and math.sin(a) > 0.3:
                continue
            r0 = r * 1.15
            r1 = r * (1.9 if (i + rays_phase) % 2 == 0 else 1.55) * ray_scale
            d.line(
                [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
                fill=INK,
                width=1,
            )
        d.polygon(pts, fill=CLR)
    d.polygon(pts, outline=INK)
    d.polygon([(x + (cx - x) * 0.12, y + (cy - y) * 0.12) for x, y in pts], outline=INK)
    ey = cy + r * 0.12
    ew = r * 0.42
    if blink or closed_sad:
        if closed_sad:
            d.arc([cx - ew, ey - ew * 0.5, cx + ew, ey + ew * 0.5], 200, 340, fill=INK)
        else:
            d.line([(cx - ew, ey), (cx + ew, ey)], fill=INK, width=1)
            d.line([(cx - ew * 0.6, ey + 1), (cx + ew * 0.6, ey + 1)], fill=INK)
    else:
        d.chord([cx - ew, ey - ew * 0.6, cx + ew, ey + ew * 0.6], 0, 360, outline=INK)
        ir = max(2, r * 0.17)
        ix = cx + look * ew * 0.35
        d.ellipse([ix - ir, ey - ir, ix + ir, ey + ir], fill=INK)
        d.point((ix - 1, ey - 1), fill=CLR)
    if tear:
        tx, ty = cx + ew * 0.5, ey + 3
        d.ellipse([tx - 1, ty, tx + 1, ty + 3], fill=INK)


def pillar(img, x, letter, top=10, bottom=63, w=9):
    d = ImageDraw.Draw(img)
    d.rectangle([x - 1, bottom - 3, x + w, bottom], fill=INK)
    d.rectangle([x, top + 6, x + w - 1, bottom - 4], fill=INK)
    for fx in range(x + 2, x + w - 1, 3):
        d.line([(fx, top + 9), (fx, bottom - 7)], fill=CLR)
    d.rectangle([x - 1, top + 3, x + w, top + 5], fill=INK)
    r = (w + 2) // 2
    cx = x + (w - 1) / 2
    d.ellipse([cx - r, top - 2 * r + 4, cx + r, top + 4], outline=INK, fill=CLR)
    d.line([(cx - r, top + 4 - r), (cx + r, top + 4 - r)], fill=INK)
    d.rectangle([x + 1, bottom - 16, x + w - 2, bottom - 8], fill=CLR)
    text(img, int(cx - 2), bottom - 15, letter)


def acacia_sprig(img, base, height, grow=1.0, flowers=True, lean=1.0, bloom_phase=0):
    d = ImageDraw.Draw(img)
    bx, by = base

    def stem(t):
        return (bx + lean * 7 * math.sin(t * 2.3), by - height * t)

    steps = 40
    last = None
    for i in range(int(steps * grow) + 1):
        p = stem(i / steps)
        if last:
            d.line([last, p], fill=INK, width=2 if i < steps * 0.5 else 1)
        last = p
    for t in [0.22, 0.36, 0.5, 0.63, 0.76, 0.88]:
        if grow < t:
            continue
        size = min(1.0, (grow - t) / 0.18)
        sx, sy = stem(t)
        for side in (-1, 1):
            L = (14 - 7 * t) * size * height / 46
            ang = math.radians(-35 if side > 0 else -145) + lean * 0.15
            ex, ey = sx + L * math.cos(ang), sy + L * math.sin(ang)
            d.line([(sx, sy), (ex, ey)], fill=INK)
            n = max(1, int(L / 2.5))
            for j in range(1, n + 1):
                f = j / (n + 0.5)
                lx, ly = sx + (ex - sx) * f, sy + (ey - sy) * f
                for da in (-1.2, 1.2):
                    d.line([(lx, ly), (lx + 1.5 * math.cos(ang + da), ly + 1.5 * math.sin(ang + da))], fill=INK)
    if flowers and grow >= 1.0:
        tx, ty = stem(1.0)
        k = height / 46
        for i, (fx, fy) in enumerate([(tx, ty - 2 * k), (tx - 6 * k, ty + 5 * k), (tx + 6 * k, ty + 8 * k)]):
            d.ellipse([fx - 2, fy - 2, fx + 2, fy + 2], fill=INK)
            off = 22.5 if (i + bloom_phase) % 2 else 0
            for a in range(0, 360, 45):
                aa = math.radians(a + off)
                d.point((fx + 3.5 * math.cos(aa), fy + 3.5 * math.sin(aa)), fill=INK)


def open_book(img, cx, y, w=7, rays=False):
    d = ImageDraw.Draw(img)
    d.polygon([(cx, y + 3), (cx - w, y), (cx - w, y + 4), (cx, y + 6)], outline=INK, fill=CLR)
    d.polygon([(cx, y + 3), (cx + w, y), (cx + w, y + 4), (cx, y + 6)], outline=INK, fill=CLR)
    if rays:
        for a in range(200, 341, 28):
            aa = math.radians(a)
            d.line(
                [
                    (cx + (w + 2) * math.cos(aa), y + 2 + (w + 2) * math.sin(aa) * 0.8),
                    (cx + (w + 6) * math.cos(aa), y + 2 + (w + 6) * math.sin(aa) * 0.8),
                ],
                fill=INK,
            )


def big_book(img, cx, top, w=24, h=16):
    """Open Volume of the Sacred Law seen from the front, with square & compasses on it."""
    d = ImageDraw.Draw(img)
    # pages (left & right), slightly curved
    d.polygon([(cx, top + 4), (cx - w, top), (cx - w, top + h), (cx, top + h + 4)], fill=CLR, outline=INK)
    d.polygon([(cx, top + 4), (cx + w, top), (cx + w, top + h), (cx, top + h + 4)], fill=CLR, outline=INK)
    for i in range(3, h - 2, 3):
        d.line([(cx - w + 3, top + i + 1), (cx - 3, top + i + 4)], fill=INK)
        d.line([(cx + 3, top + i + 4), (cx + w - 3, top + i + 1)], fill=INK)
    # cover edge
    d.line([(cx - w - 2, top + h + 1), (cx, top + h + 6), (cx + w + 2, top + h + 1)], fill=INK, width=2)


def hourglass(img, cx, top, h=40, fill_t=0.5):
    d = ImageDraw.Draw(img)
    w = h * 0.45
    d.rectangle([cx - w - 3, top, cx + w + 3, top + 3], fill=INK)
    d.rectangle([cx - w - 3, top + h - 3, cx + w + 3, top + h], fill=INK)
    mid = top + h / 2
    left = [(cx - w, top + 4), (cx - 2, mid), (cx - w, top + h - 4)]
    right = [(cx + w, top + 4), (cx + 2, mid), (cx + w, top + h - 4)]
    d.line(left, fill=INK)
    d.line(right, fill=INK)
    # sand: top bulb drains, bottom fills
    m = new(*img.size)
    md = ImageDraw.Draw(m)
    sand_top = mid - (mid - top - 5) * (1 - fill_t)
    md.polygon([(cx - w + 1, top + 5), (cx + w - 1, top + 5), (cx + 1, mid - 1), (cx - 1, mid - 1)], fill=255)
    md.rectangle([0, 0, img.size[0], sand_top], fill=0)
    dither(img, (cx - w, top, cx + w, mid), 2, mask=m)
    m2 = new(*img.size)
    md2 = ImageDraw.Draw(m2)
    pile_h = (h / 2 - 6) * fill_t
    md2.polygon([(cx - w + 2, top + h - 5), (cx + w - 2, top + h - 5), (cx, top + h - 5 - pile_h)], fill=255)
    dither(img, (cx - w, mid, cx + w, top + h), 2, mask=m2)
    if 0 < fill_t < 1:
        d.line([(cx, mid), (cx, top + h - 5 - pile_h)], fill=INK)
    # frame posts
    d.line([(cx - w - 2, top + 3), (cx - w - 2, top + h - 3)], fill=INK)
    d.line([(cx + w + 2, top + 3), (cx + w + 2, top + h - 3)], fill=INK)


def perfect_ashlar(img, x0, y0, s=23, k=8, top_dither=False):
    d = ImageDraw.Draw(img)
    d.polygon([(x0, y0), (x0 + k, y0 - k), (x0 + s + k, y0 - k), (x0 + s, y0)], fill=CLR, outline=INK)
    if top_dither:
        m = new(*img.size)
        ImageDraw.Draw(m).polygon(
            [(x0 + 2, y0 - 1), (x0 + k + 1, y0 - k + 1), (x0 + s + k - 2, y0 - k + 1), (x0 + s - 1, y0 - 1)], fill=255
        )
        dither(img, (x0, y0 - k, x0 + s + k, y0), 4, mask=m)
    d.rectangle([x0, y0, x0 + s, y0 + s], fill=CLR, outline=INK)
    d.polygon([(x0 + s, y0), (x0 + s + k, y0 - k), (x0 + s + k, y0 + s - k), (x0 + s, y0 + s)], fill=INK)


def gavel(img, hand, head):
    d = ImageDraw.Draw(img)
    d.line([hand, head], fill=INK, width=2)
    dx, dy = head[0] - hand[0], head[1] - hand[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px_, py_ = -uy, ux
    hw, hl = 3, 7
    c = (head[0] + ux * 2, head[1] + uy * 2)
    d.polygon(
        [
            (c[0] + px_ * hl + ux * hw, c[1] + py_ * hl + uy * hw),
            (c[0] - px_ * hl + ux * hw, c[1] - py_ * hl + uy * hw),
            (c[0] - px_ * hl - ux * hw, c[1] - py_ * hl - uy * hw),
            (c[0] + px_ * hl - ux * hw, c[1] + py_ * hl - uy * hw),
        ],
        fill=INK,
    )


def candle(img, x, base, h, flame_phase):
    d = ImageDraw.Draw(img)
    d.rectangle([x - 6, base - 2, x + 6, base], fill=INK)  # candlestick foot
    d.rectangle([x - 1, base - 9, x + 1, base - 2], fill=INK)  # stem
    d.rectangle([x - 4, base - 11, x + 4, base - 9], fill=INK)  # drip pan
    d.rectangle([x - 3, base - 11 - h, x + 3, base - 11], fill=CLR, outline=INK)
    dither(img, (x + 1, base - 10 - h, x + 2, base - 12), 2)
    top = base - 11 - h
    d.line([(x, top), (x, top - 2)], fill=INK)  # wick
    sway = [0, 1, 0, -1][flame_phase % 4]
    fh = [10, 12, 9, 11][flame_phase % 4]
    d.polygon([(x - 3, top - 4), (x + 3, top - 4), (x + sway, top - 2 - fh)], fill=INK)
    d.ellipse([x - 3, top - 7, x + 3, top - 1], fill=INK)
    d.line([(x, top - 5), (x, top - 3)], fill=CLR)
    if flame_phase % 2 == 0:
        for a in (-30, -60, -120, -150):
            aa = math.radians(a)
            d.point((x + 8 * math.cos(aa), top - 6 + 8 * math.sin(aa)), fill=INK)


def beehive(img, cx, base, w=30, h=28):
    d = ImageDraw.Draw(img)
    bands = 6
    for i in range(bands):
        t0 = i / bands
        t1 = (i + 1) / bands
        ww0 = w * math.sqrt(max(0.0, 1 - t0**2))
        ww1 = w * math.sqrt(max(0.0, 1 - t1**2))
        y0 = base - h * t0
        y1 = base - h * t1
        d.rounded_rectangle([cx - ww0, y1, cx + ww0, y0], radius=3, outline=INK, fill=CLR)
        dither(img, (cx - ww1 + 2, y1 + 2, cx - ww1 + 6, y0 - 1), 2)
    d.ellipse([cx - 3, base - h - 4, cx + 3, base - h + 1], fill=CLR, outline=INK)
    d.chord([cx - 5, base - 9, cx + 5, base + 1], 180, 360, fill=INK)  # door
    d.line([(cx - w - 6, base), (cx + w + 6, base)], fill=INK, width=2)


def bee(img, x, y, wing_up):
    d = ImageDraw.Draw(img)
    d.ellipse([x - 2, y - 1, x + 2, y + 1], fill=INK)
    if wing_up:
        d.line([(x - 1, y - 2), (x - 2, y - 4)], fill=INK)
        d.line([(x + 1, y - 2), (x + 2, y - 4)], fill=INK)
    else:
        d.line([(x - 2, y - 2), (x - 4, y - 2)], fill=INK)
        d.line([(x + 2, y - 2), (x + 4, y - 2)], fill=INK)


# ------------------------------------------------------------------ lodge room
HORIZON = 14
FLOOR_TOP = 36
WORLD_W = 1.15


def lodge(img, eye_phase=0, wall_top=4, show_altar=True, eye=True, lights=None):
    px = img.load()
    for y in range(FLOOR_TOP, 64):
        dd = y - HORIZON
        for x in range(128):
            wx = (x - 64) / dd
            if abs(wx) > WORLD_W:
                continue
            if (math.floor(wx * 3.2) + math.floor(70 / dd)) % 2 == 0:
                px[x, y] = INK
    d = ImageDraw.Draw(img)
    back_half = WORLD_W * (FLOOR_TOP - HORIZON)
    bl, br = 64 - back_half, 64 + back_half
    front_half = WORLD_W * (63 - HORIZON)
    d.line([(bl, FLOOR_TOP), (64 - front_half, 63)], fill=INK)
    d.line([(br, FLOOR_TOP), (64 + front_half, 63)], fill=INK)
    d.rectangle([bl, wall_top, br, FLOOR_TOP - 1], outline=INK)
    d.line([(bl, wall_top), (bl - 30, wall_top - 14)], fill=INK)
    d.line([(br, wall_top), (br + 30, wall_top - 14)], fill=INK)
    if eye:
        eye_in_triangle(img, 64, wall_top + 12, 8, rays_phase=eye_phase, no_down=True)
    if show_altar:
        d.rectangle([56, 33, 72, 43], fill=CLR, outline=INK)
        dither(img, (57, 36, 71, 42), 4)
        d.line([(55, 33), (73, 33)], fill=INK)
        open_book(img, 64, 28, 6)
        d.line([(61, 30), (64, 27), (67, 30)], fill=INK)
    pillar(img, 3, "B", top=12)
    pillar(img, 116, "J", top=12)


def walker(img, foot_y, step, kneel=False):
    dd = foot_y - HORIZON
    h = 0.46 * dd
    cx = 64

    def fig(dr):
        hh = h * (0.7 if kneel else 1.0)
        head_r = max(1.5, h * 0.11)
        top = foot_y - hh
        dr.ellipse([cx - head_r, top, cx + head_r, top + 2 * head_r], fill=INK)
        sh = top + 2 * head_r + 1
        bw = max(2, h * 0.2)
        hip = foot_y - hh * 0.45
        dr.polygon([(cx - bw, sh), (cx + bw, sh), (cx + bw * 0.8, hip), (cx - bw * 0.8, hip)], fill=INK)
        sway = (1 if step % 2 else -1) * max(1, h * 0.06)
        aw = max(1, int(h * 0.08))
        dr.line([(cx - bw, sh + 1), (cx - bw - 1, hip + sway)], fill=INK, width=aw)
        dr.line([(cx + bw, sh + 1), (cx + bw + 1, hip - sway)], fill=INK, width=aw)
        lw = max(1, int(h * 0.1))
        if kneel:
            dr.line([(cx - bw * 0.5, hip), (cx - bw * 0.6, foot_y)], fill=INK, width=lw)
            dr.line([(cx + bw * 0.5, hip), (cx + bw * 0.9, foot_y - 1)], fill=INK, width=lw)
        else:
            lift = max(1, h * 0.12)
            ly = foot_y - (lift if step % 2 else 0)
            ry = foot_y - (0 if step % 2 else lift)
            dr.line([(cx - bw * 0.5, hip), (cx - bw * 0.5, ly)], fill=INK, width=lw)
            dr.line([(cx + bw * 0.5, hip), (cx + bw * 0.5, ry)], fill=INK, width=lw)

    haloed(img, fig)


def rough_stone(img, stage, cx=58, base=56):
    rng = random.Random(7)
    jag = [9, 5, 2][stage]
    w, h = 34, 24
    pts = []
    corners = [(-w / 2, 0), (-w / 2, -h), (w / 2, -h), (w / 2, 0)]
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        for t in (0, 0.33, 0.66):
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            if y0 == 0 and y1 == 0:
                pts.append((cx + x, base))
            else:
                pts.append((cx + x + rng.uniform(-jag, jag), base + y + rng.uniform(-jag, jag * 0.6)))
    m = new(*img.size)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    dither(img, (0, 0, img.size[0] - 1, img.size[1] - 1), 2, mask=m)
    ImageDraw.Draw(img).polygon(pts, outline=INK)
