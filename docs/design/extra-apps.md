# Design: extra apps from Unleashed and RogueMaster

Status: draft for approval. Follows [degrees-and-firmware.md](degrees-and-firmware.md), whose
"Not part of this step" list named this step.

## What and why

Acacia Firmware should feel like a "super firmware": everything included, the way RogueMaster is
known for. Acacia is Momentum (`mntm-012`) plus the Acacia theme and the degree system. Momentum
already ships about 330 apps (its firmware tree plus its apps repo, `Next-Flip/Momentum-Apps`,
pinned as the `applications/external` submodule). Unleashed and RogueMaster ship apps Momentum
does not have. This step brings all of them in, with no duplicates.

Measured on 2026-12-09 (apps compared by app ID and by display name):

- **Unleashed** (`DarkFlippers/unleashed-firmware`, default branch) adds about 10 real apps:
  Remote Analyzer, Seed Capturer, Security+ PIN, Nice O-Code, Sub-GHz RAW Edit, T5577, SIM800,
  Snake and a few network demos. Its Bad USB and Clock are Momentum apps under other names.
- **RogueMaster** (`RogueMaster/flipperzero-firmware-wPlugins`, default branch) adds about 820
  apps, almost all under `applications/external`: 173 games, 139 tools, 113 GPIO, 70 NFC,
  63 infrared, 54 Sub-GHz, 45 ESP32, and smaller groups. 806 of them declare a `fap_version`
  and nearly all a `fap_weburl`. 26 share a display name with a Momentum app under a different
  ID (for example RogueMaster `4_in_a_row` and Momentum `4inrow`), and 4 pairs share a name
  inside RogueMaster itself.

## Goals

- Every app from Unleashed and RogueMaster that Momentum lacks is in the Acacia update package,
  so one flash installs everything.
- No duplicates: each app appears once in the Flipper's Apps menu. Where two copies exist, the
  better one ships (rule below).
- Adding apps needs no per-app work: the build brings in whatever compiles, drops what does not,
  and says what it did.
- Refreshing to newer Unleashed and RogueMaster apps is a one-line change, like `MOMENTUM_REF`.

## Non-goals

- Unleashed's and RogueMaster's firmware changes: built-in features, Sub-GHz settings, menu
  styles, protocol additions, services. Those live in firmware flash, which has 51 bytes free.
  Only apps that run from the SD card (FAPs) are in scope.
- Testing each of ~800 apps by hand. Apps that crash are handled by the blocklist when someone
  reports them.
- Changing Momentum's own apps beyond replacing a duplicate with a better copy.

## Anti-goals (would make this a failure even if it builds)

- **The firmware image grows.** These apps must cost zero bytes of firmware flash. The build
  checks `firmware.dfu` is the same size as without them.
- **Two entries for the same app** in the Apps menu.
- **Shipping tools that are illegal to use almost everywhere**: radio jammers (for example
  RogueMaster's "FZ nRF24 Jammer", whose description says it disrupts Bluetooth, Wi-Fi, drones and
  Zigbee). Excluded by the blocklist.
- **A release that silently loses apps**, or includes an app that failed to build.

## Approaches

The person chose A.

- **A. Automatic import with a compile filter and a blocklist (chosen).** Pin an Unleashed commit
  and a RogueMaster commit. The build copies in every app Momentum lacks, compiles all of them,
  drops the ones that fail, resolves duplicates by rule, and writes a report. Cost: about 820
  more apps, a bigger download, longer builds, and apps nobody has tested on Momentum.
- **B. Hand-picked allowlist** of 100–200 apps. Higher quality, but not "everything", and the
  list needs ongoing choosing. Rejected: works against the everything-included goal.
- **C. The same import shipped as a separate SD-card pack.** Leaner firmware package, but two
  downloads. Rejected: works against "one flash installs everything".

## Decided

1. **Sources are pinned** in two new one-line files next to `firmware/MOMENTUM_REF`:
   `firmware/UNLEASHED_REF` and `firmware/ROGUEMASTER_REF`, each a full commit SHA (neither repo
   has release tags that fit). `build.sh prepare` fetches them the way it fetches Momentum.
2. **What counts as an app:** a folder with an `application.fam` whose main app is
   `FlipperAppType.EXTERNAL` or `MENUEXTERNAL`, taken with its whole folder (plugins, assets and
   sub-apps inside it come along). Unleashed apps live in `applications/{main,system,examples}`,
   RogueMaster's in `applications/external` (plus a few in `system` and `main`).
3. **Duplicates** are two apps with the same app ID, or the same display name once lowercased
   with everything except letters and digits removed ("4 In A Row" = "4inarow"). Among
   duplicates, the better one is chosen in this order:
   1. One that compiles against Momentum beats one that does not.
   2. If they come from the same upstream project (same `fap_weburl`), the higher `fap_version`
      wins.
   3. Otherwise, or on a tie: Momentum's copy, then Unleashed's, then RogueMaster's. Momentum's
      apps are maintained for this firmware.
   4. A manual override file can name the winner for any group, for the cases the rule gets
      wrong. Replacing a Momentum app means its folder is removed from `applications/external`
      and the winner's folder takes its place.
4. **Compile filter:** an app that fails to compile or link against Momentum's API (the
   API 87.1 symbol table) is dropped, with its error, and the build carries on. A dropped app
   never fails the release.
5. **Blocklist:** a checked-in file listing app IDs to leave out, each with a one-line reason
   (jammer, crashes, duplicate the rule misses). It starts with every app whose name or
   description says it jams or disrupts radio signals.
6. **Report:** every build writes `firmware/dist/apps-report.md`: counts, every app added and
   from where, every duplicate group and its winner and why, every dropped app and why. Releases
   attach it next to the firmware.
7. **Delivery:** the apps go into the firmware update package (`resources.tar.gz`), sorted into
   the Apps menu by their own `fap_category`, as Momentum does.
8. **Docs:** README gets an "Apps" section (where they come from, the counts, how duplicates are
   handled, how to report a broken app, where the report is); CHANGELOG gets the entries; the
   device checklist gets checks for a few imported apps.
9. **Release:** ships as `acacia-003` once CI is green.
10. **Licensing:** RogueMaster, Unleashed and Momentum are GPL-3.0, as is Acacia. Each app keeps
    its own folder, so its license and credits files stay with it.

## Calls made while writing this up (the builder's questions)

These are my calls, settled without changing what gets built. Correct any of them.

- **The API stays frozen.** Imported apps link against the API Momentum already exports
  (`targets/f7/api_symbols.csv`, API 87.1). The build never adds exports: that would grow the
  firmware and change the API version. An app that needs a missing export fails to link and is
  dropped. The "zero bytes of flash" check is therefore: `api_symbols.csv` and everything outside
  the imported-apps folder are untouched by the import step, and the packager's existing C2-overlap
  check still passes. No second baseline build.
- **Momentum's own apps are never dropped.** They already build (CI is green), so rule 1 only
  ever drops imported copies. If a duplicate's Momentum folder also holds apps outside that
  duplicate group, Momentum's copy is kept rather than removing those other apps.
- **Same displayed name means duplicate, on purpose.** Two different apps both called "Clock" are
  two "Clock" entries in the menu, which is what "no duplicates" rules out. Merges the rule gets
  wrong are fixed in the override file. Reviewing the report is not a release gate.
- **"Dropped" means fbt could not build it**, for any reason: compile or link errors, a missing
  icon or asset, a clashing app ID inside an imported folder. Compiling is the whole bar for
  inclusion (that is approach A's trade-off). Runtime crashes go on the blocklist when reported.
- **No silent losses.** Every dropped or blocked app is in the report with its reason. As a guard
  against a systematic break (for example an API change), the build fails if more than 25% of
  imported candidates are dropped.
- **Size ceiling.** The build fails if the update `.tgz` exceeds 200 MB, well inside GitHub's
  limits, so an accidental huge import is caught. Expected size is far below that.
- **Blocklist scope is radio jammers only.** Matched by name or description containing "jam",
  "jammer" or "jamming", plus manual entries. Other tools of the kind Momentum already ships
  (BLE spam, the Wi-Fi Marauder companion) stay in, so Acacia draws the same line Momentum does
  plus no jammers.
- **Imported apps live in their own folder**, outside Momentum's `applications/external`
  submodule, and fbt is pointed at it. Replacing a Momentum app removes its folder from the
  working copy only, never from the submodule's history.
- **CI runs the full import on every push to main and every pull request**, since the build is
  the only test of it. Caching the fetched trees is the builder's choice.
- **Counts in the README and CHANGELOG** are filled in from the first full build's report.

## Constraints

- Firmware flash: 51 bytes free. Nothing in this step may add firmware code; the `.dfu` size
  must not change.
- The build stays reproducible from pinned refs, and runs on CI's `ubuntu-latest` with the
  cached fbt toolchain.
- The existing behaviour stays: patches, overlay, theme pack, degree system, `acacia-NNN`
  versions, host tests.

## Left to the builder

- How `build.sh` finds compile failures and removes them (for example a first `./fbt` pass that
  keeps going past errors, then a clean pass without the failures), and where the import step
  lives (`build.sh` or a helper script it calls).
- The format of the pin, blocklist and override files, and of the report.
- How to read `fap_version` and compare versions.
- Where imported apps sit in the Momentum tree, as long as fbt builds them as FAPs and nothing
  clashes with Momentum's own folders.
- Whether to cache the fetched Unleashed and RogueMaster trees in CI.
- The initial blocklist and override entries beyond the jammer rule.
