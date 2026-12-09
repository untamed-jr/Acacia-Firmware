# Acacia Firmware: Degree System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build Acacia Firmware: Momentum `mntm-012` plus the Acacia theme as the default pack, with Masonic degrees instead of dolphin levels (path choice after the 3rd degree, York or Scottish names, joke degrees after the real ones, level cap 63). The build runs in CI and every `acacia-NNN` release ships it.

**Architecture:** This repo never vendors Momentum. `firmware/build.sh` clones Momentum at the tag in `firmware/MOMENTUM_REF`, copies whole new files from `firmware/overlay/` (same paths as in Momentum), applies `firmware/patches/*.patch` in order (changes to Momentum's existing files only), drops the generated theme into `assets/packs/Acacia`, tags the tree `acacia-NNN` and runs `./fbt updater_package`. The degree logic is plain C with no Flipper headers, so it is unit-tested with the host `cc` in CI. Device-facing code (desktop, passport, settings) is checked by a full firmware build in CI plus an on-device checklist.

**Tech Stack:** C (Flipper firmware, fbt/SCons, toolchain fetched by `./fbt`), bash, Python 3.12 (existing theme tools), GitHub Actions.

**Spec:** `docs/design/degrees-and-firmware.md`

## Global Constraints

- Base: Momentum tag `mntm-012` (commit `e1784e7418d8b074e971983ceb6fef0f37e52ae4`), from `https://github.com/Next-Flip/Momentum-Firmware.git`.
- Versions are `acacia-NNN` (three digits) for releases and `acacia-dev` for everything else. Never semantic versions.
- Max level is 63. `DOLPHIN_LEVELS` has 62 entries: Momentum's 29 unchanged, then each step 25 XP bigger than the last (Momentum's last step is 1,349). The last entry is 68541.
- Degree names, the joke list and its order are copied verbatim from the spec's tables. Joke degrees come only after a path's real degrees: York 14°–63° uses jokes 1–50, Scottish 34°–63° uses jokes 1–30, and Scottish 33° is "Super Secret, Invite Only".
- The path setting values are 0 = not chosen, 1 = York Rite, 2 = Scottish Rite. Default is 0.
- New fields go at the end of `MomentumSettings`, so the existing layout doesn't move.
- The default asset pack for fresh installs is `Acacia`. Momentum's own bundled packs stay.
- Stock icons stay on every function screen. No new art in this plan.
- The firmware fonts have no `°` glyph, so the degree mark is drawn as a 3×3 circle, never as a character in a string.
- Commits are authored as `untamed-jr <126912135+untamed-jr@users.noreply.github.com>` with the Co-Authored-By and Claude-Session trailers. Push to `claude/upbeat-edison-e1n2za` and to `main` at the end of each task.

## Review Focus

1. **Upgrading from Momentum with XP and settings already saved:** the level must not change (the first 29 thresholds are identical), a saved `asset_pack` must be kept, and a missing `acacia_path` key loads as "not chosen". Pinned by the threshold test in Task 1 and the settings-file check in Task 4.
2. **Any asset pack at a level above 30:** Momentum divides by the total animation weight, which is 0 when no animation's `Max level` covers the current level, so the Flipper would crash. Every pack says `Max level: 30`. Pinned by the selection clamp and its device check in Task 3.
3. **The longest names (up to 47 characters, e.g. "Knight of the Square and Compass Bumper Sticker"):** they must scroll on the profile screen and wrap in the popup, never get cut off. Pinned by the name-length test in Task 1 and the device checks in Tasks 5–6.
4. **Out-of-range inputs:** level 0, a level above 63, and a hand-edited settings file with a path of 7 must all show a sensible degree, never crash. Pinned by the clamp tests in Task 1. The settings loader already clamps the stored value to 0–2.
5. **Leaving the Choose your path screen without picking (OK, Back, Up, Down):** the level-up is already counted, the screen comes back on return to the desktop, and only Left or Right picks a path. Pinned by the device check in Task 6.

---

### Task 1: Degree tables and level thresholds, tested on the host

**Files:**

- Create: `firmware/overlay/applications/services/dolphin/helpers/acacia_degrees.h`
- Create: `firmware/overlay/applications/services/dolphin/helpers/acacia_degrees.c`
- Create: `firmware/overlay/applications/services/dolphin/helpers/acacia_levels.h`
- Create: `firmware/tests/test_acacia.c`
- Create: `firmware/tests/run.sh`
- Modify: `.github/workflows/ci.yml` (add a `host-tests` job)

**Interfaces:**

- Produces (`acacia_degrees.h`, includes only `<stdbool.h> <stddef.h> <stdint.h>`):
  - `typedef enum { AcaciaPathNone = 0, AcaciaPathYork = 1, AcaciaPathScottish = 2, AcaciaPathCount } AcaciaPath;`
  - `#define ACACIA_LEVEL_MAX 63` and `#define ACACIA_NAME_MAX_LEN 48`
  - `const char* acacia_degree_name(uint8_t level, AcaciaPath path);` returns a static string, never NULL
  - `bool acacia_degree_label(uint8_t level, AcaciaPath path, char* out, size_t out_size);` writes the line-2 text with `snprintf` and returns true when a degree mark should be drawn after it
- Produces (`acacia_levels.h`): `#define ACACIA_DOLPHIN_LEVELS { 100, 200, ..., 68541 }`, an initializer list of 62 values
- Rules both functions follow:
  - Level 0 counts as 1. A level above 63 counts as 63. A path of `AcaciaPathCount` or more counts as `AcaciaPathNone`.
  - Levels 1–3 on any path: the Blue Lodge names, labelled `"1"`, `"2"`, `"3"` with a mark.
  - Not chosen and level 4 or above: the name is `"Master Mason (choose a path)"`, labelled `"3"` with a mark.
  - York 4–13: the spec's York names, labelled `"York 4"` … `"York 13"` with no mark. York 14–63: jokes 1–50, labelled `"14"` … `"63"` with a mark.
  - Scottish 4–32: the spec's names without the `N°` prefix. Scottish 33: `"Super Secret, Invite Only"`. Scottish 34–63: jokes 1–30. All labelled with the number and a mark.

- [ ] **Step 1: Write the failing test** `firmware/tests/test_acacia.c`, a plain C program. A `CHECK(cond)` macro prints file:line and counts failures, and `main` returns non-zero if any failed. It includes `acacia_degrees.h` and `acacia_levels.h`. Assertions:

```c
CHECK(AcaciaPathCount == 3);
STR(acacia_degree_name(1, AcaciaPathNone), "Entered Apprentice");
STR(acacia_degree_name(2, AcaciaPathYork), "Fellowcraft");
STR(acacia_degree_name(3, AcaciaPathScottish), "Master Mason");
STR(acacia_degree_name(4, AcaciaPathNone), "Master Mason (choose a path)");
STR(acacia_degree_name(4, AcaciaPathYork), "Mark Master");
STR(acacia_degree_name(13, AcaciaPathYork), "Order of the Temple");
STR(acacia_degree_name(14, AcaciaPathYork), "Keeper of the Canned Green Beans");
STR(acacia_degree_name(33, AcaciaPathYork), "Volunteered for Senior Deacon Again");
STR(acacia_degree_name(63, AcaciaPathYork), "Ultimate Grand Green Bean Emeritus");
STR(acacia_degree_name(4, AcaciaPathScottish), "Secret Master");
STR(acacia_degree_name(32, AcaciaPathScottish), "Master of the Royal Secret");
STR(acacia_degree_name(33, AcaciaPathScottish), "Super Secret, Invite Only");
STR(acacia_degree_name(34, AcaciaPathScottish), "Keeper of the Canned Green Beans");
STR(acacia_degree_name(63, AcaciaPathScottish), "Supreme Grand Green Bean");
// clamps
STR(acacia_degree_name(0, AcaciaPathYork), "Entered Apprentice");
STR(acacia_degree_name(200, AcaciaPathYork), "Ultimate Grand Green Bean Emeritus");
STR(acacia_degree_name(5, (AcaciaPath)7), "Master Mason (choose a path)");
// labels: LABEL(level, path, expected_text, expected_mark)
LABEL(3, AcaciaPathNone, "3", true);
LABEL(10, AcaciaPathNone, "3", true);
LABEL(7, AcaciaPathYork, "York 7", false);
LABEL(14, AcaciaPathYork, "14", true);
LABEL(18, AcaciaPathScottish, "18", true);
LABEL(63, AcaciaPathScottish, "63", true);
// a small buffer truncates safely: out_size 2 for "14" gives "1"
// every level 1..63 on all three paths: name non-empty and strlen <= ACACIA_NAME_MAX_LEN
// thresholds: 62 entries; the first 29 equal Momentum's
//   {100,200,300,450,600,750,950,1150,1350,1600,1850,2100,2400,2700,3000,3350,3700,4050,
//    4450,4850,5250,5700,6150,6600,7100,7600,8100,8650,9999};
//   entry[i] - entry[i-1] == 1349 + 25*(i-28) for i = 29..61; entry[61] == 68541
```

- [ ] **Step 2: Write `firmware/tests/run.sh` and watch it fail.** The script runs `cc -std=c11 -Wall -Wextra -Werror -I firmware/overlay/applications/services/dolphin/helpers firmware/tests/test_acacia.c firmware/overlay/applications/services/dolphin/helpers/acacia_degrees.c -o "$tmp/test_acacia" && "$tmp/test_acacia"`, using `set -euo pipefail` and a `mktemp -d` build directory. Run `bash firmware/tests/run.sh`. Expected: it fails to compile because `acacia_degrees.h` doesn't exist yet.

- [ ] **Step 3: Write the header, `acacia_degrees.c` and `acacia_levels.h`.** Keep three static `const char* const` tables (York 4–13, Scottish 4–32, and the 50 jokes), copied from the spec, plus the Blue Lodge three. Index arithmetic follows the rules above. Generate the 62 threshold values with the step rule and write them as literals.

- [ ] **Step 4: Run the tests.** `bash firmware/tests/run.sh`. Expected: `OK: all checks passed`, exit 0.

- [ ] **Step 5: Add the CI job.** In `ci.yml`, add a `host-tests` job on `ubuntu-latest` that runs `bash firmware/tests/run.sh`. Leave the existing theme job as it is.

- [ ] **Step 6: Commit** `firmware/overlay firmware/tests .github/workflows/ci.yml` with the message "Firmware: degree tables and level thresholds with host tests". Push to the branch and to main, then check that CI is green.

### Task 2: Build script that produces an Acacia update package

**Files:**

- Create: `firmware/MOMENTUM_REF` (one line: `mntm-012`)
- Create: `firmware/build.sh`
- Create: `firmware/patches/0001-acacia-default-pack.patch`
- Modify: `.gitignore` (add `firmware/work/`, `firmware/dist/`)

**Interfaces:**

- Consumes: the overlay files from Task 1, and `theme/tools/build_pack.py` (writes `theme/source/Acacia`).
- Produces: `firmware/build.sh <command>`, using env `ACACIA_VERSION` (default `acacia-dev`, must match `^acacia-([0-9]{3}|dev)$`):
  - `prepare`: makes `firmware/work/momentum` an exact copy of the tag. It clones with `--depth 1 --branch <ref> --recurse-submodules --shallow-submodules` the first time. Later runs use `git checkout -f --detach <ref>`, `git submodule update --init --recursive` and `git clean -ffdx -e toolchain -e build`, so the tree is back to the tag but the fbt toolchain survives. Then it copies `firmware/overlay/.` over the tree, applies each `firmware/patches/*.patch` in name order with `git apply --index` (stopping on the first failure and naming the patch), runs `build_pack.py` and copies `theme/source/Acacia` to `assets/packs/Acacia`. Finally it commits everything as `acacia-build <build@localhost>` and runs `git tag -f "$ACACIA_VERSION"`, so `scripts/version.py` and `fbt_options.py` both pick up the name.
  - `build`: runs `prepare`, then `DIST_SUFFIX="$ACACIA_VERSION" WORKFLOW_BRANCH_OR_TAG="$ACACIA_VERSION" ./fbt updater_package`. It copies `dist/f7-C/flipper-z-f7-update-$ACACIA_VERSION.tgz` to `firmware/dist/` and zips the matching `f7-update-$ACACIA_VERSION` folder to `firmware/dist/flipper-z-f7-update-$ACACIA_VERSION.zip`.
  - `save-patch <name>`: writes the uncommitted changes in `firmware/work/momentum` (`git diff HEAD`) to `firmware/patches/NNNN-<name>.patch`, using the next free number, and refuses an empty diff.

- [ ] **Step 1: Write `MOMENTUM_REF`, `build.sh` and the `.gitignore` entries.** Then run `bash firmware/build.sh prepare`. Expected: it ends with the tag `acacia-dev`, and `git -C firmware/work/momentum show --stat HEAD` lists the three overlay files and `assets/packs/Acacia/...`.

- [ ] **Step 2: Make the first patch.** In `firmware/work/momentum/lib/momentum/settings.c`, change `.asset_pack = "", // Default` to `.asset_pack = "Acacia", // Default`. Run `bash firmware/build.sh save-patch acacia-default-pack`. Expected: `firmware/patches/0001-acacia-default-pack.patch` exists and touches only that line.

- [ ] **Step 3: Build.** Run `bash firmware/build.sh build` (the first run downloads the toolchain and takes a while). Expected:
  - `firmware/dist/flipper-z-f7-update-acacia-dev.tgz` and `.zip` exist.
  - `find firmware/work/momentum/build -name version.inc.h | xargs grep -l 'acacia-dev'` prints at least one file.
  - `tar tzf` on the tgz lists `resources.tar.gz`, and that archive contains `asset_packs/Acacia/`.

- [ ] **Step 4: Rerun `prepare`** and check that it is idempotent: no errors, and the patches still apply on a reset tree.

- [ ] **Step 5: Commit** `firmware/MOMENTUM_REF firmware/build.sh firmware/patches .gitignore` with the message "Firmware: build script and Acacia as the default asset pack". Push to the branch and to main.

### Task 3: Level cap 63, and idle animations at every level

**Files:**

- Create (via save-patch): `firmware/patches/0002-degree-levels.patch`, which modifies:
  - `applications/services/dolphin/helpers/dolphin_state.c` (the `DOLPHIN_LEVELS` definition)
  - `applications/services/desktop/animations/animation_manager.c` (`animation_manager_is_valid_idle_animation`)

**Interfaces:**

- Consumes: `ACACIA_DOLPHIN_LEVELS` from Task 1.
- Produces: `DOLPHIN_LEVEL_COUNT == 62`, so max level is 63. Everything that already uses `DOLPHIN_LEVEL_COUNT + 1` (passport "Max Level!", the level-up check, Momentum Settings' "Dolphin Level" list) follows automatically.

- [ ] **Step 1:** Run `bash firmware/build.sh prepare`. In the work tree, make `dolphin_state.c` `#include "acacia_levels.h"` and define `const uint32_t DOLPHIN_LEVELS[] = ACACIA_DOLPHIN_LEVELS;`.
- [ ] **Step 2:** In `animation_manager_is_valid_idle_animation`, compare the manifest's `min_level`/`max_level` against `MIN(stats->level, ACACIA_ANIM_LEVEL_CAP)`, with `#define ACACIA_ANIM_LEVEL_CAP 30` placed above the function and a one-line comment saying why (every pack's manifest stops at 30, and zero valid animations makes `whole_weight` 0).
- [ ] **Step 3:** Run `bash firmware/build.sh save-patch degree-levels`, then `bash firmware/build.sh build`. Expected: the build succeeds and the patch touches only those two files.
- [ ] **Step 4: Commit** with the message "Firmware: 63 levels, idle animations keep working above level 30". Push to the branch and to main.

### Task 4: The Masonic path setting

**Files:**

- Create (via save-patch): `firmware/patches/0003-masonic-path-setting.patch`, which modifies:
  - `lib/momentum/settings.h` (add `uint8_t acacia_path;` as the last field of `MomentumSettings`, with the comment `// AcaciaPath: 0 not chosen, 1 York Rite, 2 Scottish Rite`)
  - `lib/momentum/settings.c` (default `.acacia_path = 0`; add the table entry `{setting_uint(acacia_path, 0, 2)}` at the end)
  - `applications/main/momentum_app/scenes/momentum_app_scene_misc_dolphin.c` (new item)

**Interfaces:**

- Produces: `momentum_settings.acacia_path`, read by Tasks 5 and 6 and cast to `AcaciaPath`.
- Settings item: label `"Masonic Path"`, three values `"Not chosen"`, `"York Rite"`, `"Scottish Rite"`. It goes after "Butthurt Timer" and follows that item's pattern: on change, set `momentum_settings.acacia_path` and `app->save_settings = true`. Add `VarItemListIndexMasonicPath` to the enum, last.

- [ ] **Step 1:** Run `prepare`, then make the three edits.
- [ ] **Step 2:** Run `save-patch masonic-path-setting`, then `build`. Expected: the build succeeds, and the fbt API check reports no symbol changes (no new exported functions, only a struct field at the end).
- [ ] **Step 3: Check loading an old settings file.** Read `momentum_settings_load` and confirm that a missing key keeps the default and that a value outside 0–2 is clamped (the uint case does `CLAMP`). Write the result in the commit body.
- [ ] **Step 4: Commit** with the message "Firmware: Masonic Path setting under Momentum Settings > Misc > Dolphin". Push to the branch and to main.

### Task 5: Profile screen shows the degree

**Files:**

- Create (via save-patch): `firmware/patches/0004-passport-degrees.patch`, which modifies:
  - `applications/settings/dolphin_passport/passport.c`
  - `applications/settings/dolphin_passport/mock_imports/mock_dolphin_state.c` (add `#include <applications/services/dolphin/helpers/acacia_degrees.c>`, the same trick it already uses for `dolphin_state.c`, because Passport is an external app)

**Interfaces:**

- Consumes: `acacia_degree_name`, `acacia_degree_label` (Task 1), `momentum_settings.acacia_path` (Task 4).
- Screen (existing coordinates):
  - Line 1 at (59, 10) is the Flipper name, unchanged.
  - Line 2 at (59, 22) is the label. When the label function returns true, draw `canvas_draw_circle(canvas, 59 + canvas_string_width(canvas, label) + 2, 16, 1)`.
  - Line 3 is the name, drawn with `elements_scrollable_text_line(canvas, 59, 34, 64, name, ctx->scroll, false)`.
  - The "Mood:" line and `mood_str` are removed. The portrait choice by butthurt stays.
- Scrolling: add `FuriTimer* scroll_timer` (periodic, 500 ms, increments `ctx->scroll` and calls `view_port_update`) and a `FuriString* name` to `PassportContext`. Fill `name` once on start. Stop and free both before `free(ctx)`.

- [ ] **Step 1:** Run `prepare`, make the edits, `save-patch passport-degrees`, then `build`. Expected: the build succeeds.
- [ ] **Step 2: Commit** with the message "Firmware: profile screen shows degree number and scrolling name". Push to the branch and to main.

### Task 6: Level-up popup and the Choose your path screen

**Files:**

- Create (via save-patch): `firmware/patches/0005-levelup-degree-popup.patch`, which modifies:
  - `applications/services/desktop/animations/views/one_shot_animation_view.h` and `.c`
  - `applications/services/desktop/animations/animation_manager.c`

**Interfaces:**

- Produces in `one_shot_animation_view.h`:
  - `typedef void (*OneShotChoiceCallback)(void* context, bool right);`
  - `void one_shot_view_set_caption(OneShotView* view, const char* title, const char* text);` After the animation finishes (`block_input` goes false), the view draws a card instead of the last frames: a white screen, `title` bold-centred at y 12, and `text` wrapped with `elements_text_box(canvas, 4, 18, 120, 34, AlignCenter, AlignCenter, text, false)`. The strings must be static (degree names are).
  - `void one_shot_view_set_choice(OneShotView* view, OneShotChoiceCallback cb, void* context);` After the animation, the card shows the title `"Choose your path"`, `elements_button_left(canvas, "York")` and `elements_button_right(canvas, "Scottish")`. Left calls `cb(context, false)` and Right calls `cb(context, true)`, both consumed. While a choice is pending, Right does not dismiss. Calling `set_caption` clears the choice.
- Animation manager:
  - In the `levelup_pending` branch of `animation_manager_interact_process`, read `dolphin_stats` before `dolphin_upgrade_level` (the upgrade is async). Store `new_level = stats.level + 1` in a new `uint8_t levelup_new_level` field of `AnimationManager`.
  - After `animation_manager_switch_to_one_shot_view`: if `new_level >= 4` and `momentum_settings.acacia_path == AcaciaPathNone`, call `set_choice`. Otherwise call `set_caption(view, "You are now:", acacia_degree_name(new_level, path))`.
  - The choice callback sets `momentum_settings.acacia_path` (York for left, Scottish for right), calls `momentum_settings_save()`, then calls `set_caption` with the degree on the new path. Right after that closes the card through the existing `levelup_active` path.

- [ ] **Step 1:** Run `prepare`, make the edits, `save-patch levelup-degree-popup`, then `build`. Expected: the build succeeds.
- [ ] **Step 2: Commit** with the message "Firmware: degree popup and Choose your path after level-up". Push to the branch and to main.

### Task 7: CI, releases, docs, and the on-device check

**Files:**

- Modify: `.github/workflows/ci.yml` (add a `firmware` job)
- Modify: `.github/workflows/release.yml` (build and attach firmware)
- Modify: `README.md` (install and update firmware; roadmap item done)
- Modify: `CHANGELOG.md` (an "### Added:" entry for the degree system and firmware builds)
- Create: `docs/firmware-device-check.md`

**Interfaces:**

- Consumes: `firmware/build.sh build` and its outputs in `firmware/dist/` (Task 2).

- [ ] **Step 1: CI.** Add a `firmware` job on `ubuntu-latest` (`needs: host-tests`): checkout, Python 3.12, `pip install Pillow heatshrink2`, `ACACIA_VERSION=acacia-dev bash firmware/build.sh build`, then upload `firmware/dist/*` as an artifact. Cache `firmware/work/momentum/toolchain` keyed on `firmware/MOMENTUM_REF`.
- [ ] **Step 2: Release.** In `release.yml`, after the tag check, run `ACACIA_VERSION="$TAG" bash firmware/build.sh build`. Add `firmware/dist/flipper-z-f7-update-$TAG.tgz` and `.zip` to the `gh release create` file list, next to the asset pack zip.
- [ ] **Step 3: Docs.**
  - README: install with qFlipper (Install from file, using the `.tgz`) or the web updater, plus a note that an existing Momentum user keeps their chosen asset pack (pick Acacia in Momentum Settings → Interface → Graphics).
  - README: describe the degree ladder, and point to Momentum Settings → Misc → Dolphin → Masonic Path for changing the path.
  - CHANGELOG: add the Added entries.
- [ ] **Step 4: Write `docs/firmware-device-check.md`**, a numbered checklist for the user after flashing. Each check says what to do and what should appear:
  1. About shows `acacia-dev` (or the release name).
  2. The default pack is Acacia on a fresh install.
  3. Set Dolphin Level to 3 in Momentum Settings, then check the profile screen shows `3°` and "Master Mason".
  4. Earn or set XP to reach level 4: Choose your path appears. Press OK and Back first and confirm it stays; then press Left and see "You are now: Mark Master".
  5. Set Masonic Path to Scottish and level to 33: "Super Secret, Invite Only".
  6. Set level 47 on York: the name scrolls and the popup wraps.
  7. At level 40 with the stock Momentum pack selected, idle animations keep cycling for 10 minutes with no crash.
  8. Set level 63: "Max Level!".
- [ ] **Step 5: Push and check CI.** Push to the branch and to main. Confirm both CI jobs are green with `gh api repos/untamed-jr/Acacia-Firmware/actions/runs?branch=main&per_page=1`. Ask the user to run Actions → Release with the next free `acacia-NNN` and then work through the device checklist.
