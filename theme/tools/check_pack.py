#!/usr/bin/env python3
"""Sanity-check a packed asset pack (default: theme/dist/Acacia) before it goes on an SD card.

Checks every manifest entry has its folder, meta.txt is consistent (frame counts, frame order,
bubble timing), and every .bm/.bmx/animated icon decodes to the right number of bytes.
"""

import pathlib
import re
import struct
import sys

import heatshrink2

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
errors = []


def err(msg):
    errors.append(msg)


def decode_bm(data, w, h, where):
    want = ((w + 7) // 8) * h
    if data[:1] == b"\x00":
        got = len(data) - 1
    elif data[:2] == b"\x01\x00":
        n = data[2] | (data[3] << 8)
        raw = heatshrink2.decompress(bytes(data[4 : 4 + n]), window_sz2=8, lookahead_sz2=4)
        got = len(raw)
    else:
        err(f"{where}: unknown .bm header {data[:2]!r}")
        return
    if got != want:
        err(f"{where}: decodes to {got} bytes, expected {want} for {w}x{h}")


def check_anim(d):
    meta = (d / "meta.txt").read_text()
    kv = dict(re.findall(r"^([A-Za-z ]+): (.*)$", meta, re.MULTILINE))
    w, h = int(kv["Width"]), int(kv["Height"])
    P, Ac, C = int(kv["Passive frames"]), int(kv["Active frames"]), int(kv["Active cycles"])
    order = [int(x) for x in kv["Frames order"].split()]
    if len(order) != P + Ac:
        err(f"{d.name}: frames order has {len(order)} entries, passive+active = {P + Ac}")
    frames = sorted(d.glob("frame_*.bm"))
    if max(order) >= len(frames):
        err(f"{d.name}: frames order references frame_{max(order)} but only {len(frames)} files")
    for f in frames:
        decode_bm(f.read_bytes(), w, h, f"{d.name}/{f.name}")
    end_max = P + Ac * C - 1
    for s, e in zip(re.findall(r"StartFrame: (\d+)", meta), re.findall(r"EndFrame: (\d+)", meta)):
        if not (0 <= int(s) <= int(e) <= end_max):
            err(f"{d.name}: bubble frames {s}-{e} outside 0-{end_max}")
    if int(kv.get("Bubble slots", 0)) and "Text:" not in meta:
        err(f"{d.name}: bubble slot without text")


def check_icons(icons):
    for f in icons.rglob("*.bmx"):
        data = f.read_bytes()
        w, h = struct.unpack("<II", data[:8])
        decode_bm(data[8:], w, h, str(f.relative_to(icons)))
    for meta in icons.rglob("meta"):
        w, h, _fps, n = struct.unpack("<IIII", meta.read_bytes())
        frames = sorted(meta.parent.glob("frame_*.bm"))
        if len(frames) != n:
            err(f"{meta.parent.name}: meta says {n} frames, found {len(frames)}")
        for f in frames:
            decode_bm(f.read_bytes(), w, h, f"{meta.parent.name}/{f.name}")


def main():
    pack = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "theme" / "dist" / "Acacia"
    names = re.findall(r"^Name: (.*)$", (pack / "Anims" / "manifest.txt").read_text(), re.MULTILINE)
    for n in names:
        if not (pack / "Anims" / n / "meta.txt").is_file():
            err(f"manifest lists {n} but Anims/{n}/meta.txt is missing")
        else:
            check_anim(pack / "Anims" / n)
    check_icons(pack / "Icons")
    if len(pack.name) >= 32:
        err("pack folder name must be under 32 characters")
    n_icons = len(list((pack / "Icons").rglob("*.bmx"))) + len(list((pack / "Icons").rglob("meta")))
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"OK: {len(names)} animations, {n_icons} icons in {pack}")


if __name__ == "__main__":
    main()
