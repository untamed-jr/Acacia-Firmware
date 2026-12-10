<div align="center">

<img src="docs/preview/Acacia_Sprig.gif" width="512" alt="Acacia logo on the Flipper Zero screen">

# Acacia

**A Masonic firmware and theme for the Flipper Zero, built on Momentum.**

<!-- Keep the Momentum badge in step with firmware/MOMENTUM_REF -->

[![Latest release](https://img.shields.io/github/v/release/untamed-jr/Acacia-Firmware?label=release)](https://github.com/untamed-jr/Acacia-Firmware/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/untamed-jr/Acacia-Firmware/total)](https://github.com/untamed-jr/Acacia-Firmware/releases)
[![CI](https://github.com/untamed-jr/Acacia-Firmware/actions/workflows/ci.yml/badge.svg)](https://github.com/untamed-jr/Acacia-Firmware/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Platform: Flipper Zero](https://img.shields.io/badge/platform-Flipper_Zero-ff8200.svg)](https://flipperzero.one)
[![Based on Momentum mntm-012](https://img.shields.io/badge/based_on-Momentum_mntm--012-8a2be2.svg)](https://github.com/Next-Flip/Momentum-Firmware/releases/tag/mntm-012)

[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![code style: clang-format](https://img.shields.io/badge/code_style-clang--format-262d3a.svg)](https://clang.llvm.org/docs/ClangFormat.html)
[![code style: shfmt](https://img.shields.io/badge/code_style-shfmt-00add8.svg)](https://github.com/mvdan/sh)
[![linted with: ShellCheck](https://img.shields.io/badge/linted_with-ShellCheck-4eaa25.svg)](https://www.shellcheck.net)
[![code style: prettier](https://img.shields.io/badge/code_style-prettier-ff69b4.svg)](https://github.com/prettier/prettier)

[Download](https://github.com/untamed-jr/Acacia-Firmware/releases/latest) · [Install](#installation) · [Changelog](CHANGELOG.md) · [Roadmap](#roadmap)

</div>

---

Acacia replaces the Flipper Zero's dolphin with Masonic pixel art: idle screensavers, a themed profile screen and a level-up animation. It comes two ways:

- **Acacia Firmware**: [Momentum firmware](https://github.com/Next-Flip/Momentum-Firmware) with the theme built in, and Masonic degrees instead of dolphin levels. You flash it like any firmware update.
- **Asset pack only**: the theme for an existing Momentum install. You copy a folder to the SD card, nothing is flashed, and you can switch back at any time.

## Features

- **10 idle animations**, with the acacia sprig as the main logo
- **Speech bubbles** such as "So mote it be", "Meet on the level" and "Let there be light"
- **Profile screen** labelled ACACIA, with an acacia-sprig portrait that blooms or wilts with your Flipper's mood
- **Level-up animation:** the sprig grows and blooms, with "Raised a degree"
- **Stock pictures everywhere else.** The RFID, NFC, Sub-GHz and other working screens are unchanged.
- **Masonic degrees** (Acacia Firmware only): the profile screen shows your degree instead of a level, each level-up names the degree you were raised to, and after the 3rd degree you choose the York Rite or the Scottish Rite
- **Hundreds of extra apps** (Acacia Firmware only): the apps from Unleashed and RogueMaster that Momentum lacks, with no duplicates and no jammers

## Degrees (Acacia Firmware)

Levels become degrees, and there are 63 of them instead of Momentum's 30. Levels 1–30 need the same XP as on Momentum, so a Flipper below level 30 keeps its level when you upgrade. A Flipper already at Momentum's level 30 may start higher, because Momentum keeps counting XP past its top level; it gets no level-up for that jump, so pick your path under **Momentum Settings → Misc → Dolphin → Masonic Path**.

| Levels              | Degree                                                                                                                                                                              |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1–3                 | Entered Apprentice, Fellowcraft, Master Mason                                                                                                                                       |
| 4–13, York Rite     | Mark Master, Past Master, Most Excellent Master, Royal Arch Mason, Royal Master, Select Master, Super Excellent Master, Order of the Red Cross, Order of Malta, Order of the Temple |
| 4–32, Scottish Rite | 4° Secret Master through 32° Master of the Royal Secret (Southern Jurisdiction)                                                                                                     |
| 33, Scottish Rite   | 33° Super Secret, Invite Only                                                                                                                                                       |
| The rest, up to 63  | Joke degrees from Masonic running jokes, starting with Keeper of the Canned Green Beans                                                                                             |

The first time your Flipper reaches level 4, the level-up shows **Choose your path**: press **Left** for York Rite or **Right** for Scottish Rite. You can change it later under **Momentum Settings → Misc → Dolphin → Masonic Path**. The full lists are in the [design notes](docs/design/degrees-and-firmware.md).

## Apps (Acacia Firmware)

Acacia Firmware ships Momentum's own apps plus the apps from [Unleashed](https://github.com/DarkFlippers/unleashed-firmware) and [RogueMaster](https://github.com/RogueMaster/flipperzero-firmware-wPlugins) that Momentum doesn't already have and that build against it. The current build has **1,013 apps** on the SD card: 779 of them come from RogueMaster (775) and Unleashed (4), and 40 Momentum apps were swapped for a newer copy of the same app. They are external apps, so they live on the SD card and cost no firmware space.

- **No duplicates.** When two firmwares carry the same app (the same app ID or the same name), only one copy ships. Momentum's copy is kept when it is part of the firmware; otherwise the copy that builds wins, then the newer version of the same project, then Momentum, Unleashed and RogueMaster in that order. A few picks are made by hand in [`firmware/apps/overrides.txt`](firmware/apps/overrides.txt).
- **Every app is built against Momentum.** An app that doesn't compile is left out, and the next-best copy ships if there is one.
- **No jammers.** Apps whose name, description, app ID or folder says they jam or disrupt signals are left out, along with anything in [`firmware/apps/blocklist.txt`](firmware/apps/blocklist.txt).
- **Each release lists what shipped.** `acacia-NNN-apps-report.md` on the release page lists the imported apps, every duplicate pick and why, the apps that were left out, and the build error for each one that failed. An app that builds but calls firmware functions Momentum doesn't have is left out too, because it wouldn't open.

If an app crashes or misbehaves, [open an issue](https://github.com/untamed-jr/Acacia-Firmware/issues) naming it; it goes on the blocklist, or on the override list if another copy works better.

## Screenshots

|                                                                      |                                                                                         |                                                                               |
| :------------------------------------------------------------------: | :-------------------------------------------------------------------------------------: | :---------------------------------------------------------------------------: |
|     ![Sprig](docs/preview/Acacia_Sprig.gif)<br>Sprig (main logo)     |                   ![Emblem](docs/preview/Acacia_Emblem.gif)<br>Emblem                   |              ![Temple](docs/preview/Acacia_Temple.gif)<br>Temple              |
|   ![The Approach](docs/preview/Lodge_Approach.gif)<br>The Approach   |          ![Perfect Ashlar](docs/preview/Perfect_Ashlar.gif)<br>Perfect Ashlar           |    ![The Acacia Grows](docs/preview/Acacia_Grows.gif)<br>The Acacia Grows     |
| ![All-Seeing Eye](docs/preview/All_Seeing_Eye.gif)<br>All-Seeing Eye | ![Point Within a Circle](docs/preview/Point_Within_Circle.gif)<br>Point Within a Circle | ![Three Lesser Lights](docs/preview/Lesser_Lights.gif)<br>Three Lesser Lights |
|           ![Beehive](docs/preview/Beehive.gif)<br>Beehive            |                    ![Level up](docs/preview/Levelup.gif)<br>Level up                    |     ![Profile screen](docs/preview/icons.png)<br>Profile screen and moods     |

## Requirements

- A Flipper Zero with an SD card
- [qFlipper](https://flipperzero.one/update), or a way to copy files to the SD card
- For the asset pack only: [Momentum firmware](https://momentum-fw.dev/update). Asset packs are a Momentum feature and don't work on the official firmware.

## Installation

### Acacia Firmware

1. **Download** `flipper-z-f7-update-acacia-NNN.tgz` (for example `flipper-z-f7-update-acacia-002.tgz`) from the [latest release](https://github.com/untamed-jr/Acacia-Firmware/releases/latest).
2. **Flash it** with qFlipper: connect the Flipper, click **Install from file** and pick the `.tgz`. Without qFlipper, download the `.zip` instead, unzip it into `SD Card/update/`, then on the Flipper open **Archive → Browser → update → f7-update-acacia-NNN → update** and choose **Run in App**. Files on your SD card, such as saved RFID cards, are kept. Copying them to your computer first is still a good idea.
3. **Coming from Momentum?** Your XP, level and settings carry over, including the asset pack you picked. To switch to the Acacia theme, choose **Momentum Settings → Interface → Graphics → Asset Pack → Acacia**. On a fresh install Acacia is already selected.

To update, flash the newer release the same way. To go back to Momentum, flash Momentum with its [web updater](https://momentum-fw.dev/update).

### Asset pack only

1. **Install Momentum** with the [web updater](https://momentum-fw.dev/update) if it isn't already on your Flipper. Files on your SD card, such as saved RFID cards, are kept. Copying them to your computer first is still a good idea.
2. **Download** `acacia-NNN-asset-pack.zip` (for example `acacia-001-asset-pack.zip`) from the [latest release](https://github.com/untamed-jr/Acacia-Firmware/releases/latest) and unzip it. You'll get a folder named `Acacia`.
3. **Copy** the `Acacia` folder to `SD Card/asset_packs/` with qFlipper's file manager. Create `asset_packs` if it doesn't exist. The result should be `SD Card/asset_packs/Acacia/Anims` and `SD Card/asset_packs/Acacia/Icons`.
4. **Select it** on the Flipper: **Momentum Settings → Interface → Graphics → Asset Pack → Acacia**. Back out, and the Flipper restarts with the new theme.

### Updating

Delete `SD Card/asset_packs/Acacia`, then repeat steps 2–4 with the new release. Deleting the old folder first makes sure no files from the previous version are left behind.

### Uninstalling

Pick the default pack under **Momentum Settings → Interface → Graphics → Asset Pack**, then delete the `Acacia` folder.

## Building from source

### Firmware

You need Linux or macOS with git, Python 3 (with `Pillow` and `heatshrink2`) and `zip`. The first build downloads Momentum and its toolchain, and the apps folders of Unleashed and RogueMaster, which takes a while. Building all the apps takes about half an hour.

```bash
bash firmware/build.sh build
```

The update package lands in `firmware/dist/` as `flipper-z-f7-update-acacia-dev.tgz` and `.zip`, next to `apps-report.md`. Set `ACACIA_VERSION=acacia-NNN` to name a release build. The degree tables and the app import tool have host unit tests:

```bash
bash firmware/tests/run.sh
```

To change Momentum code, run `bash firmware/build.sh prepare`, edit files in `firmware/work/momentum/`, then save the change as the next patch with `bash firmware/build.sh save-patch <name>`. New files go under `firmware/overlay/` at the same path they have in Momentum.

### Theme pack

You need Python 3.10 or newer.

```bash
pip install Pillow heatshrink2
```

```bash
python3 theme/tools/build_pack.py
```

```bash
python3 theme/tools/check_pack.py
```

`build_pack.py` draws every frame, writes the animation metadata, packs everything with Momentum's own packer, and renders the previews in `docs/preview/`. The pack lands in `theme/dist/Acacia/`, and a zip of it in `theme/dist/Acacia-asset-pack.zip`. `check_pack.py` decodes every packed file the way the Flipper does and checks the animation settings.

### Project layout

```
theme/tools/acacia_art.py     Drawing kit: symbols, lodge room, walking figure, pixel font
theme/tools/build_pack.py     Builds the pack: frames, meta.txt, manifest.txt, packing, previews
theme/tools/check_pack.py     Verifies a packed pack
theme/tools/asset_packer.py   Momentum's asset packer, vendored unchanged
theme/tools/stock/            Stock Momentum profile-screen frame the Acacia version is based on
firmware/MOMENTUM_REF         The Momentum release Acacia Firmware is built on
firmware/FIRMWARE_SIZE        Expected size of firmware.dfu; the build stops if imported apps change it
firmware/UNLEASHED_REF        The Unleashed commit extra apps are taken from
firmware/ROGUEMASTER_REF      The RogueMaster commit extra apps are taken from
firmware/apps/                Blocklist and hand-picked duplicate winners for the imported apps
firmware/tools/acacia_apps.py Imports the extra apps, picks one copy per duplicate, drops apps that don't build, writes the apps report
firmware/build.sh             Fetches Momentum, applies Acacia's files and patches, builds the update package
firmware/overlay/             Acacia's own firmware files (degree tables), at their Momentum paths
firmware/patches/             Acacia's changes to Momentum files, one patch per feature
firmware/tests/               Host unit tests for the degree tables and the app import tool
docs/firmware-device-check.md Checklist to run on a Flipper after flashing a new build
docs/preview/                 Images and GIFs used in this README
.github/workflows/            CI build and the release pipeline
format.sh                     Formats and lints the repository (Ruff, clang-format, shfmt, ShellCheck, Prettier); --check is what CI runs
```

The Flipper screen is 128×64 pixels, one bit per pixel. All art is drawn in code, so changes are reviewable and every build is reproducible.

## Roadmap

**Acacia Firmware**: a rebranded Momentum build with the theme built in and a Masonic degree system:

- [x] 63 levels instead of Momentum's 30 (levels 1–30 need the same XP as on Momentum)
- [x] Masonic Path setting (Momentum Settings → Misc → Dolphin) to pick or change the York Rite or Scottish Rite path
- [x] Levels become degrees: Entered Apprentice, Fellowcraft, Master Mason
- [x] Degrees after the 3rd follow your path: York Rite 4–13 (Mark Master to Order of the Temple), or Scottish Rite 4°–32° (Secret Master to Master of the Royal Secret)
- [x] Scottish Rite 33° is "Super Secret, Invite Only"; after a path's real degrees come joke degrees up to 63° (York from 14°, Scottish from 34°)
- [x] Degree number and name on the profile screen, in place of the mood line
- [x] After the 3rd degree, the Flipper asks you to choose a path, **York Rite** or **Scottish Rite** (Southern Jurisdiction)
- [x] Degree name with each level-up
- [x] Extra apps from Unleashed and RogueMaster, with duplicates removed and jammers left out
- [x] Firmware releases (`.tgz` for qFlipper, `.zip` for an SD-card update) next to the theme pack

## Versioning and releases

Acacia numbers its releases the way Momentum (`mntm-012`) and Unleashed (`unlshd-097`) do: **`acacia-001`, `acacia-002`, `acacia-003`**, and so on. Each release is a git tag with a matching [GitHub Release](https://github.com/untamed-jr/Acacia-Firmware/releases). Builds that don't come from a release tag are development builds.

[`CHANGELOG.md`](CHANGELOG.md) always holds the notes for the **next** release, under `Added`, `Updated`, `Fixed` and `Removed`. Earlier notes live on the Releases page.

To publish a release:

1. Make sure `CHANGELOG.md` describes everything going out, and commit it to `main`.
2. On GitHub, open **Actions → Release → Run workflow**, type the next number (for example `acacia-002`) and click **Run workflow**. If you work from a terminal, you can instead tag the commit and push the tag:

   ```bash
   git tag acacia-002
   ```

   ```bash
   git push origin acacia-002
   ```

3. The [Release workflow](.github/workflows/release.yml) builds and verifies the theme pack, runs the firmware tests, builds Acacia Firmware named `acacia-002`, creates the tag if needed, then publishes the GitHub Release with `acacia-002-asset-pack.zip`, `flipper-z-f7-update-acacia-002.tgz` and `flipper-z-f7-update-acacia-002.zip` and `acacia-002-apps-report.md` attached and `CHANGELOG.md` as the notes.
4. Clear `CHANGELOG.md` back to its four empty headings for the next release.

## Contributing

Issues and pull requests are welcome. Before opening a pull request, run `build_pack.py` and `check_pack.py` (theme) or `firmware/tests/run.sh` and `firmware/build.sh build` (firmware), and add a line to `CHANGELOG.md` under the right heading. Code is formatted and linted automatically, and CI checks it: Python with [Ruff](https://docs.astral.sh/ruff/) (formatter and linter), C with clang-format (using Momentum's style, so Acacia's files match the code around them), shell scripts with [shfmt](https://github.com/mvdan/sh) and [ShellCheck](https://www.shellcheck.net), and Markdown, YAML and JSON with [Prettier](https://prettier.io). Install the pinned versions once (Prettier also needs Node.js):

```bash
pip install ruff==0.17.6 clang-format==18.1.8 shfmt-py==4.3.0 shellcheck-py==0.11.0.1
```

Then format and lint everything before you commit:

```bash
bash format.sh
```

## License

[GPL-3.0](LICENSE), the same license as Momentum firmware, whose asset packer and stock artwork this project includes.

## Acknowledgements

- [Momentum Firmware](https://github.com/Next-Flip/Momentum-Firmware), the base for Acacia and the asset pack system
- [Unleashed](https://github.com/DarkFlippers/unleashed-firmware) and [RogueMaster](https://github.com/RogueMaster/flipperzero-firmware-wPlugins), the sources of Acacia Firmware's extra apps, and the developers of each app
- [Flipper Devices](https://flipperzero.one), for the Flipper Zero and its open firmware

Acacia is an independent fan project. It isn't affiliated with or endorsed by any Masonic body, Flipper Devices, or the Momentum team.
