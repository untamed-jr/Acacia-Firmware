#!/usr/bin/env python3
"""Build the Acacia asset pack for Momentum firmware.

    pip install Pillow heatshrink2
    python3 theme/tools/build_pack.py

Writes:
  theme/source/Acacia/       editable PNG sources (Anims + Icons), regenerated each run
  theme/dist/Acacia/         packed pack, ready to copy to SD/asset_packs/Acacia
  theme/dist/Acacia-asset-pack.zip
  docs/preview/              GIFs and PNGs used by the README
"""
import io
import math
import pathlib
import shutil
import sys
import zipfile

from PIL import Image, ImageDraw, ImageOps

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import acacia_art as A  # noqa: E402
from acacia_art import INK, CLR, new  # noqa: E402

ROOT = HERE.parent.parent
SRC = ROOT / "theme" / "source"
PACK = SRC / "Acacia"
DIST = ROOT / "theme" / "dist"
PREVIEW = ROOT / "docs" / "preview"
STOCK = HERE / "stock"


# =================================================================== idle animations
class Anim:
    def __init__(self, name, passive, active=None, frame_rate=4, duration=300,
                 cooldown=7, cycles=3, bubble=None, weight=3):
        self.name, self.passive, self.active = name, passive, active or passive[-2:]
        self.frame_rate, self.duration, self.cooldown = frame_rate, duration, cooldown
        self.cycles, self.bubble, self.weight = cycles, bubble, weight

    def write(self, root):
        d = root / "Anims" / self.name
        d.mkdir(parents=True, exist_ok=True)
        uniq, order = [], []
        for img in self.passive + self.active:
            key = img.tobytes()
            for i, u in enumerate(uniq):
                if u.tobytes() == key:
                    order.append(i)
                    break
            else:
                uniq.append(img)
                order.append(len(uniq) - 1)
        for i, img in enumerate(uniq):
            A.to_png_1bit(img).save(d / f"frame_{i}.png")
        P, Ac = len(self.passive), len(self.active)
        meta = [
            "Filetype: Flipper Animation", "Version: 1", "",
            "Width: 128", "Height: 64",
            f"Passive frames: {P}", f"Active frames: {Ac}",
            "Frames order: " + " ".join(map(str, order)),
            f"Active cycles: {self.cycles}", f"Frame rate: {self.frame_rate}",
            f"Duration: {self.duration}", f"Active cooldown: {self.cooldown}", "",
        ]
        if self.bubble:
            x, y, txt, ah, av = self.bubble
            meta += ["Bubble slots: 1", "",
                     "Slot: 0", f"X: {x}", f"Y: {y}", "Text: " + txt.replace("\n", "\\n"),
                     f"AlignH: {ah}", f"AlignV: {av}",
                     f"StartFrame: {P}", f"EndFrame: {P + Ac * self.cycles - 1}", ""]
        else:
            meta += ["Bubble slots: 0", ""]
        (d / "meta.txt").write_text("\n".join(meta))
        return len(uniq)

    def manifest_entry(self):
        return "\n".join([f"Name: {self.name}", "Min butthurt: 0", "Max butthurt: 14",
                          "Min level: 1", "Max level: 30", f"Weight: {self.weight}", ""])


def logo_emblem_base():
    img = new()
    A.square_and_compasses(img, 30, 4, 1.05)
    A.text(img, 61, 18, 'ACACIA', scale=2, adv=11)
    A.ctext(img, 93, 38, 'FIRMWARE')
    return img


def anim_emblem():
    frames = []
    for gx in (58, 76, 94, 112, 200, 200):
        img = logo_emblem_base()
        d = ImageDraw.Draw(img)
        d.line([(64, 34), (122, 34)], fill=INK)
        if gx < 128:  # a glint sweeping across the wordmark
            for k in range(4):
                for y in range(16, 33):
                    x = gx + k + (32 - y) // 2
                    if 60 <= x < 128 and img.getpixel((x, y)) == INK and k in (1, 2):
                        img.putpixel((x, y), CLR)
            A.sparkle(img, min(gx + 10, 124), 14, 2)
        frames.append(img)
    act = []
    for k in range(2):
        img = logo_emblem_base()
        d = ImageDraw.Draw(img)
        d.line([(64, 34), (122, 34)], fill=INK)
        if k:
            A.sparkle(img, 30, 2, 2)
            A.sparkle(img, 8, 30, 1)
            A.sparkle(img, 52, 30, 1)
        act.append(img)
    return Anim("Acacia_Emblem", frames, act, frame_rate=4, bubble=(62, 44, "So mote it be", "Left", "Top"))


def logo_temple(phase):
    img = new()
    A.lodge(img, wall_top=18, show_altar=False, eye=False)
    A.eye_in_triangle(img, 64, 27, 7, rays_phase=phase, no_down=True, ray_scale=0.8)
    ImageDraw.Draw(img).rectangle([16, 0, 112, 16], fill=CLR)
    A.ctext(img, 64, 1, 'ACACIA', scale=2, adv=11)
    return img


def anim_temple():
    p = [logo_temple(0), logo_temple(1)]
    return Anim("Acacia_Temple", p, p, frame_rate=2, bubble=(30, 20, "Meet on\nthe level", "Left", "Top"))


def logo_sprig(lean, phase):
    img = new()
    A.acacia_sprig(img, (24, 62), 46, lean=lean, bloom_phase=phase)
    A.text(img, 52, 16, 'ACACIA', scale=2, adv=11)
    ImageDraw.Draw(img).line([(52, 35), (117, 35)], fill=INK)
    A.text(img, 52, 39, 'FIRMWARE', adv=8)
    return img


def anim_sprig():
    p = [logo_sprig(1.0, 0), logo_sprig(1.08, 1), logo_sprig(1.14, 0), logo_sprig(1.08, 1)]
    return Anim("Acacia_Sprig", p, p[:2], frame_rate=2, bubble=(56, 48, "Ever green", "Left", "Top"))


def anim_approach():
    walk = []
    n = 10
    for i in range(n):
        img = new()
        A.lodge(img, eye_phase=0)
        A.walker(img, int(63 - (63 - 46) * i / (n - 1)), i)
        walk.append(img)
    glow = []
    for k in range(8):
        img = new()
        A.lodge(img, eye_phase=k % 2)
        A.walker(img, 46, 0, kneel=k >= 2)
        glow.append(img)
    empty = new()
    A.lodge(empty, eye_phase=0)
    passive = [empty, empty] + walk + glow + [glow[-1]] * 4
    act = glow[-2:]
    return Anim("Lodge_Approach", passive, act, frame_rate=4, bubble=(14, 2, "Let there\nbe light", "Left", "Top"))


def anim_ashlar():
    def base():
        img = new()
        d = ImageDraw.Draw(img)
        d.line([(0, 57), (127, 57)], fill=INK)
        for x in range(2, 128, 7):
            d.point((x, 59), fill=INK)
            d.point((x + 3, 61), fill=INK)
        return img

    hand = (112, 46)
    up, down = (94, 12), (84, 27)
    chips = [[], [(78, 22), (74, 26), (82, 18), (70, 24)], [(70, 12), (64, 18), (76, 8), (60, 14)]]
    seq = [(0, up, 0), (0, down, 1), (1, up, 2), (1, down, 1), (2, up, 2), (2, down, 1), (3, up, 2)]
    frames = []
    for stage, head, ch in seq:
        img = base()
        if stage < 3:
            A.rough_stone(img, stage)
        else:
            A.perfect_ashlar(img, 42, 33)
        A.gavel(img, hand, head)
        for x, y in chips[ch]:
            ImageDraw.Draw(img).rectangle([x, y, x + 1, y + (ch == 1)], fill=INK)
        frames.append(img)
    shine = []
    for k in range(2):
        img = base()
        A.perfect_ashlar(img, 42, 33)
        A.gavel(img, hand, up)
        if k == 0:
            for sx, sy in [(38, 22), (72, 20), (34, 50)]:
                A.sparkle(img, sx, sy)
        shine.append(img)
    passive = frames + shine * 3
    return Anim("Perfect_Ashlar", passive, shine, frame_rate=4, bubble=(2, 2, "Rough to\nperfect", "Left", "Top"))


def anim_acacia_grows():
    def ground(img):
        d = ImageDraw.Draw(img)
        d.arc([34, 56, 94, 74], 180, 360, fill=INK)
        A.dither(img, (40, 60, 88, 63), 4)

    frames = []
    for i in range(11):
        img = new()
        ground(img)
        A.acacia_sprig(img, (64, 58), 46, grow=min(1.0, i / 10), lean=-1)
        frames.append(img)
    bloom = []
    for k in range(2):
        img = new()
        ground(img)
        A.acacia_sprig(img, (64, 58), 46, lean=-1, bloom_phase=k)
        if k == 0:
            for sx, sy in [(84, 8), (40, 18), (92, 30)]:
                A.sparkle(img, sx, sy, 1)
        bloom.append(img)
    passive = frames + bloom * 4
    return Anim("Acacia_Grows", passive, bloom, frame_rate=4, bubble=(2, 2, "Evergreen,\never living", "Left", "Top"))


def anim_eye():
    script = [(0, False, 0), (1, False, 0), (0, False, -1), (1, False, -1), (0, True, 0),
              (1, False, 0), (0, False, 1), (1, False, 1)]
    frames = []
    for ph, blink, look in script:
        img = new()
        A.eye_in_triangle(img, 64, 36, 20, rays_phase=ph, blink=blink, look=look)
        frames.append(img)
    return Anim("All_Seeing_Eye", frames, frames[:2], frame_rate=3, bubble=(2, 2, "Always\nwatching", "Left", "Top"))


def anim_point_circle():
    cx, cy, r = 64, 36, 15
    frames = []
    steps = 12
    for i in range(steps + 1):
        img = new()
        d = ImageDraw.Draw(img)
        th = -90 + 360 * i / steps
        if i:
            d.arc([cx - r, cy - r, cx + r, cy + r], -90, th, fill=INK)
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=INK)
        tx, ty = cx + r * math.cos(math.radians(th)), cy + r * math.sin(math.radians(th))
        hx, hy = (cx + tx) / 2 - 6, (cy + ty) / 2 - 15

        def comp(dd):
            dd.line([(cx, cy), (hx, hy)], fill=INK, width=2)
            dd.line([(tx, ty), (hx, hy)], fill=INK, width=2)
            dd.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=INK)
            dd.line([(hx, hy - 2), (hx, hy - 6)], fill=INK, width=2)

        A.haloed(img, comp)
        frames.append(img)
    tail = []
    for k in range(3):
        img = new()
        d = ImageDraw.Draw(img)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK)
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=INK)
        if k >= 1:
            d.line([(cx - r - 6, cy - r), (cx - r - 6, cy + r)], fill=INK, width=2)
            d.line([(cx + r + 6, cy - r), (cx + r + 6, cy + r)], fill=INK, width=2)
        if k >= 2:
            A.open_book(img, cx, cy - r - 9, 9)
        tail.append(img)
    passive = frames + [tail[0]] * 2 + [tail[1]] * 3 + [tail[2]] * 12
    return Anim("Point_Within_Circle", passive, [tail[2], tail[2]], frame_rate=6,
                bubble=(2, 2, "Keep within\ndue bounds", "Left", "Top"))


def anim_lesser_lights():
    frames = []
    for k in range(4):
        img = new()
        d = ImageDraw.Draw(img)
        # altar with the book in the middle, three lights around it
        d.rectangle([52, 44, 76, 62], fill=CLR, outline=INK)
        A.dither(img, (54, 48, 74, 61), 4)
        d.line([(50, 44), (78, 44)], fill=INK, width=2)
        A.open_book(img, 64, 38, 9)
        A.candle(img, 24, 63, 16, k)
        A.candle(img, 104, 63, 16, k + 1)
        A.candle(img, 64, 31, 6, k + 2)
        frames.append(img)
    return Anim("Lesser_Lights", frames, frames[:2], frame_rate=4,
                bubble=(84, 2, "Three\nlesser\nlights", "Left", "Top"))


def anim_beehive():
    frames = []
    n = 8
    for k in range(n):
        img = new()
        A.beehive(img, 46, 60)
        for b, (rx, ry, sp, ph) in enumerate([(26, 10, 1, 0.0), (18, 7, -1, 2.0), (34, 13, 1, 4.2)]):
            a = 2 * math.pi * (k / n) * sp + ph
            A.bee(img, 46 + rx * math.cos(a) + 14, 22 + ry * math.sin(a), (k + b) % 2 == 0)
        frames.append(img)
    return Anim("Beehive", frames, frames[:2], frame_rate=6, bubble=(84, 2, "Industry", "Left", "Top"))


def anims():
    return [anim_emblem(), anim_temple(), anim_sprig(), anim_approach(), anim_ashlar(),
            anim_acacia_grows(), anim_eye(), anim_point_circle(), anim_lesser_lights(), anim_beehive()]


# =================================================================== icons
def stock(name):
    return A.from_png_1bit(STOCK / name)


def keep_region(src, dst, box):
    dst.paste(src.crop(box), box[:2])


def emblem_icon(size_wh, cx, top, s, keep_from=None, keep_box=None):
    img = new(*size_wh)
    if keep_from:
        keep_region(stock(keep_from), img, keep_box)
    A.square_and_compasses(img, cx, top, s)
    return img


def icon_saved():
    img = new(92, 58)
    keep_region(stock("DolphinSaved_92x58.png"), img, (0, 24, 18, 41))
    A.big_book(img, 62, 30, w=24, h=14)
    A.square_and_compasses(img, 62, 1, 0.52, with_g=False)
    d = ImageDraw.Draw(img)
    for x in range(21, 34, 3):  # dotted line from the floppy to the book
        d.point((x, 33), fill=INK)
    d.line([(34, 31), (36, 33), (34, 35)], fill=INK)
    return img


def icon_success():
    img = new(91, 55)
    A.eye_in_triangle(img, 45, 32, 17, rays_phase=0)
    return img


def icon_done():
    img = new(80, 58)
    A.perfect_ashlar(img, 24, 28, s=26, k=10, top_dither=True)
    for sx, sy in [(14, 12), (68, 8), (10, 44), (72, 46)]:
        A.sparkle(img, sx, sy, 2)
    return img


def icon_wait():
    img = new(59, 54)
    A.hourglass(img, 29, 3, h=48, fill_t=0.45)
    return img


def icon_reading_success():
    img = new(59, 63)
    A.big_book(img, 29, 36, w=25, h=16)
    d = ImageDraw.Draw(img)
    for a in range(200, 341, 20):
        aa = math.radians(a)
        d.line([(29 + 12 * math.cos(aa), 34 + 12 * math.sin(aa)),
                (29 + 26 * math.cos(aa), 34 + 26 * math.sin(aa))], fill=INK)
    d.ellipse([17, 6, 41, 32], fill=CLR)
    A.square_and_compasses(img, 29, 5, 0.48, with_g=False)
    return img


def icon_ibutton():
    img = new(92, 55)
    A.square_and_compasses(img, 26, 1, 0.98)
    d = ImageDraw.Draw(img)
    # a key with sparkles
    d.ellipse([60, 14, 74, 28], outline=INK, width=2)
    d.line([(72, 26), (86, 44)], fill=INK, width=2)
    d.line([(80, 36), (76, 39)], fill=INK, width=2)
    d.line([(84, 41), (80, 44)], fill=INK, width=2)
    for sx, sy in [(56, 8), (84, 18), (62, 40)]:
        A.sparkle(img, sx, sy, 2)
    return img


def icon_warning(flip=False):
    img = new(45, 42)
    d = ImageDraw.Draw(img)
    pts = [(22, 2), (2, 39), (42, 39)]
    d.polygon(pts, outline=INK)
    d.polygon([(22, 7), (6, 36), (38, 36)], outline=INK)
    d.rectangle([21, 16, 23, 28], fill=INK)
    d.rectangle([21, 31, 23, 33], fill=INK)
    return ImageOps.mirror(img) if flip else img


def icon_cry():
    img = new(49, 54)
    A.eye_in_triangle(img, 24, 32, 21, closed_sad=True, tear=True)
    return img


def passport_face(mood):
    img = new(46, 49)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, 45, 48], radius=4, fill=INK)
    d.rounded_rectangle([2, 2, 43, 46], radius=3, fill=CLR)
    if mood == "happy":
        A.eye_in_triangle(img, 23, 28, 11, rays_phase=0, ray_scale=0.85)
    elif mood == "okay":
        A.eye_in_triangle(img, 23, 28, 15)
    else:
        A.eye_in_triangle(img, 23, 28, 15, closed_sad=True, tear=True)
    return img


def passport_bg():
    img = stock("passport_128x64.png")
    ImageDraw.Draw(img).rectangle([12, 52, 56, 59], fill=CLR)   # remove "MNTM-III"
    A.text(img, 15, 52, 'ACACIA')
    return img


def levelup_frames():
    frames = []
    tops = [64, 46, 30, 16, 6, 6, 6, 6, 6, 6, 6]
    for i, t in enumerate(tops):
        img = new()
        if i >= 5:
            d = ImageDraw.Draw(img)
            for k in range(18):
                a = 2 * math.pi * (k + (i % 2) * 0.5) / 18
                r0, r1 = 30, 70
                d.line([(64 + r0 * math.cos(a), 28 + r0 * math.sin(a)),
                        (64 + r1 * math.cos(a), 28 + r1 * math.sin(a))], fill=INK)
            d.rectangle([4, 53, 123, 63], fill=CLR)
        A.square_and_compasses(img, 64, t, 0.85)
        if i >= 6:
            A.ctext(img, 64, 55, 'YOU HAVE BEEN RAISED')
        frames.append(img)
    return frames


def icons():
    """(folder, filename, image) for static icons; animated ones handled separately."""
    return [
        ("Passport", "passport_128x64.png", passport_bg()),
        ("Passport", "passport_happy_46x49.png", passport_face("happy")),
        ("Passport", "passport_okay_46x49.png", passport_face("okay")),
        ("Passport", "passport_bad_46x49.png", passport_face("bad")),
        ("RFID", "RFIDDolphinReceive_97x61.png",
         emblem_icon((97, 61), 24, 6, 0.95, "RFIDDolphinReceive_97x61.png", (50, 0, 97, 24))),
        ("RFID", "RFIDDolphinSend_97x61.png",
         emblem_icon((97, 61), 24, 6, 0.95, "RFIDDolphinSend_97x61.png", (50, 0, 97, 24))),
        ("NFC", "NFC_dolphin_emulation_51x64.png",
         emblem_icon((51, 64), 21, 11, 0.9, "NFC_dolphin_emulation_51x64.png", (40, 0, 51, 11))),
        ("iButton", "iButtonDolphinVerySuccess_92x55.png", icon_ibutton()),
        ("Dolphin", "DolphinSaved_92x58.png", icon_saved()),
        ("Dolphin", "DolphinSuccess_91x55.png", icon_success()),
        ("Dolphin", "DolphinDone_80x58.png", icon_done()),
        ("Dolphin", "DolphinWait_59x54.png", icon_wait()),
        ("Dolphin", "DolphinReadingSuccess_59x63.png", icon_reading_success()),
        ("Dolphin", "WarningDolphin_45x42.png", icon_warning()),
        ("Dolphin", "WarningDolphinFlip_45x42.png", icon_warning(flip=True)),
        ("Settings", "dolph_cry_49x54.png", icon_cry()),
    ]


# =================================================================== previews
LCD_BG, LCD_FG = (255, 135, 20), (20, 12, 0)


def lcd(img, scale=4):
    rgb = Image.new('RGB', img.size, LCD_BG)
    rgb.paste(LCD_FG, mask=img.point(lambda v: 255 if v > 127 else 0))
    return rgb.resize((img.size[0] * scale, img.size[1] * scale), Image.NEAREST)


def save_gif(frames, fps, path):
    pal = [lcd(f).convert('P', palette=Image.ADAPTIVE, colors=2) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=int(1000 / fps), loop=0, disposal=1)


def icon_sheet(items, path):
    pad, scale = 12, 3
    cells = [lcd(img, scale) for _, _, img in items]
    cw = max(c.size[0] for c in cells) + pad
    ch = max(c.size[1] for c in cells) + pad
    cols = 4
    rows = math.ceil(len(cells) / cols)
    sheet = Image.new('RGB', (cols * cw + pad, rows * ch + pad), (32, 32, 32))
    for i, c in enumerate(cells):
        sheet.paste(c, (pad + (i % cols) * cw, pad + (i // cols) * ch))
    sheet.save(path)


# =================================================================== main
def main():
    if PACK.exists():
        shutil.rmtree(PACK)
    (PACK / "Anims").mkdir(parents=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)

    all_anims = anims()
    manifest = ["Filetype: Flipper Animation Manifest", "Version: 1", ""]
    for an in all_anims:
        n = an.write(PACK)
        manifest.append(an.manifest_entry())
        save_gif(an.passive, an.frame_rate, PREVIEW / f"{an.name}.gif")
        print(f"anim  {an.name:22s} {len(an.passive):3d} passive, {len(an.active)} active, {n} unique frames")
    (PACK / "Anims" / "manifest.txt").write_text("\n".join(manifest))

    items = icons()
    for folder, fname, img in items:
        dst = PACK / "Icons" / folder
        dst.mkdir(parents=True, exist_ok=True)
        A.to_png_1bit(img).save(dst / fname)
        print(f"icon  {folder}/{fname}")
    lv = PACK / "Icons" / "Animations" / "Levelup_128x64"
    lv.mkdir(parents=True)
    lvf = levelup_frames()
    for i, img in enumerate(lvf):
        A.to_png_1bit(img).save(lv / f"frame_{i:02d}.png")
    (lv / "frame_rate").write_text("2\n")
    print("icon  Animations/Levelup_128x64 (animated)")
    icon_sheet(items, PREVIEW / "icons.png")
    save_gif(lvf, 2, PREVIEW / "Levelup.gif")

    # pack with Momentum's own packer
    from asset_packer import pack
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    pack(SRC, DIST, logger=lambda m: None)
    packed = DIST / "Acacia"
    zpath = DIST / "Acacia-asset-pack.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(packed.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(DIST).as_posix())
    print(f"packed -> {packed.relative_to(ROOT)}  zip -> {zpath.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
