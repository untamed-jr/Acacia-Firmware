# Acacia Firmware

A Masonic-themed look for the Flipper Zero, built on [Momentum Firmware](https://github.com/Next-Flip/Momentum-Firmware).

The project has two stages:

1. **Acacia theme pack** (this release). It's a Momentum "asset pack" that swaps the dolphin's idle animations for Masonic screensavers. It also gives the profile screen an acacia-sprig portrait and gives level-ups a "Raised a degree" animation. The working screens (RFID, NFC, Saved and so on) keep their stock pictures. Nothing is flashed, so it's safe to try and easy to undo.
2. **Acacia Firmware** (next). A rebranded Momentum build with this pack built in as the default, plus extra apps from Unleashed and RogueMaster. Levels become Masonic degrees: Entered Apprentice, Fellowcraft and Master Mason, then the York Rite, then the Scottish Rite up to the 33°, then joke degrees from 34° on. That needs firmware changes, because the theme pack can only change pictures, not text.

## Screensavers

| | | |
|---|---|---|
| ![Sprig](docs/preview/Acacia_Sprig.gif)<br>**Sprig**: the Acacia logo, shown most often | ![Emblem](docs/preview/Acacia_Emblem.gif)<br>**Emblem**: the square and compasses with the wordmark | ![Temple](docs/preview/Acacia_Temple.gif)<br>**Temple**: pillars B and J, checkered floor, the eye in the East |
| ![The Approach](docs/preview/Lodge_Approach.gif)<br>**The Approach**: a walk across the floor to the altar | ![Perfect Ashlar](docs/preview/Perfect_Ashlar.gif)<br>**Perfect Ashlar**: rough stone becomes a perfect cube | ![Acacia Grows](docs/preview/Acacia_Grows.gif)<br>**The Acacia Grows**: evergreen, ever living |
| ![All-Seeing Eye](docs/preview/All_Seeing_Eye.gif)<br>**All-Seeing Eye** | ![Point Within a Circle](docs/preview/Point_Within_Circle.gif)<br>**Point Within a Circle** | ![Lesser Lights](docs/preview/Lesser_Lights.gif)<br>**Three Lesser Lights** |
| ![Beehive](docs/preview/Beehive.gif)<br>**Beehive**: industry | ![Level up](docs/preview/Levelup.gif)<br>**Level up**: the sprig grows and blooms, "Raised a degree" | |

Some screensavers show a speech bubble when they switch to their active part, such as "So mote it be", "Meet on the level" or "Let there be light".

## Profile screen

![Profile screen](docs/preview/icons.png)

The profile ("passport") screen says ACACIA, and its portrait is the acacia sprig. It's in bloom when your Flipper is happy, plain when it's okay, and wilting when it's angry. Every other screen keeps the stock Momentum pictures.

## Install the theme pack

You need **Momentum firmware** on your Flipper, because asset packs are a Momentum feature. Your saved cards (like your building's `.rfid` file) live on the SD card and aren't touched by any of this, but it never hurts to copy them to your computer first.

1. **Install Momentum** if you haven't already. Use the web updater at [momentum-fw.dev/update](https://momentum-fw.dev/update), or download the release and install it with qFlipper.
2. **Download the pack:** [`theme/dist/Acacia-asset-pack.zip`](theme/dist/Acacia-asset-pack.zip) (on GitHub, open the file and click **Download raw file**).
3. **Unzip it.** You'll get a folder called `Acacia`.
4. **Copy it to the Flipper.** In qFlipper, open the file manager and go to `SD Card/asset_packs/`. Create that folder if it's missing. Drag the `Acacia` folder in so you end up with `SD Card/asset_packs/Acacia/Anims` and `SD Card/asset_packs/Acacia/Icons`. You can also put the SD card in your computer and copy it there. **If you're updating from an earlier version, delete the old `Acacia` folder first**, so no leftover files from the old version stay behind.
5. **Turn it on.** On the Flipper, open **Momentum Settings → Interface → Graphics → Asset Pack** and choose **Acacia**. Back out, and the Flipper restarts with the new look.

To go back to normal, choose the default pack in the same menu.

## Build it yourself

The art is drawn by code. Change it in `theme/tools/` and rebuild:

```bash
pip install Pillow heatshrink2
```

```bash
python3 theme/tools/build_pack.py
```

```bash
python3 theme/tools/check_pack.py
```

| Path | What it is |
|---|---|
| `theme/tools/acacia_art.py` | Drawing kit: symbols, the lodge room, the walking figure, pixel font |
| `theme/tools/build_pack.py` | Draws every frame and icon, writes `meta.txt` and `manifest.txt`, packs, zips, renders previews |
| `theme/tools/check_pack.py` | Decodes every packed file the way the Flipper does and checks the animation settings |
| `theme/tools/asset_packer.py` | Momentum's own packer, vendored unchanged (GPL-3.0) |
| `theme/tools/stock/` | The stock Momentum profile-screen frame, which the Acacia version is based on |
| `theme/source/Acacia/` | Generated PNG sources. You can edit these by hand in any pixel editor, then run Momentum's packer on them |
| `theme/dist/` | The packed pack and the zip |
| `docs/preview/` | The GIFs and images on this page |

The Flipper screen is 128×64 and black and white. In the PNG sources, black is a lit pixel and white is background.

## Credits

Built on [Momentum Firmware](https://github.com/Next-Flip/Momentum-Firmware), which descends from the official Flipper Zero firmware. Ideas for later stages come from [Unleashed](https://github.com/DarkFlippers/unleashed-firmware) and [RogueMaster](https://github.com/RogueMaster/flipperzero-firmware-wPlugins). The vendored packer script and the stock profile-screen frame are GPL-3.0, from Momentum.
