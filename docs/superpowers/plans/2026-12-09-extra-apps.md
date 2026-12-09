# Extra Apps from Unleashed and RogueMaster Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship every app from Unleashed and RogueMaster that Momentum lacks inside the Acacia update package, with no duplicates, no radio jammers, nothing that fails to build, and a report of every decision.

**Architecture:** A host-tested Python tool, `firmware/tools/acacia_apps.py`, holds all the decisions: it reads app manifests, groups duplicates, picks winners, applies the blocklist and overrides, prunes apps that failed to build, and writes the report. `firmware/build.sh` fetches the two pinned source trees, calls the tool to copy winners into the Momentum tree's `applications_user/`, builds the apps with fbt in keep-going mode, prunes failures (falling back to the next-best copy), and then builds the update package.

**Tech Stack:** Python 3 standard library only (`unittest`, `re`, `json`, `dataclasses`, `pathlib`, `shutil`), bash, fbt/SCons, GitHub Actions.

**Spec:** `docs/design/extra-apps.md`

## Global Constraints

- Sources pinned by full commit SHA in `firmware/UNLEASHED_REF` (repo `https://github.com/DarkFlippers/unleashed-firmware.git`) and `firmware/ROGUEMASTER_REF` (repo `https://github.com/RogueMaster/flipperzero-firmware-wPlugins.git`). Use the default branch's HEAD on the day the task runs; never a branch name.
- Only folders whose `application.fam` holds an app of type `EXTERNAL` or `MENUEXTERNAL` are candidates. Unleashed: `applications/{main,system,examples}/*`. RogueMaster: `applications/{external,main,system}/*`. The whole folder is copied.
- Duplicates: the same app ID, or the same display name after lowercasing and removing every character that isn't a letter or digit.
- Winner order: (1) builds beats doesn't build; (2) same normalized `fap_weburl` → higher `fap_version`; (3) otherwise or on a tie: momentum, then unleashed, then roguemaster; (4) the overrides file beats all of these.
- Momentum's own apps are never dropped. A Momentum copy can only be replaced if its folder is directly under `applications/external` and every app in that folder is in the same duplicate group; otherwise Momentum's copy wins.
- The blocklist always includes every candidate whose name or `fap_description` matches `\b(jam|jammer|jamming)\b`, case-insensitive.
- The API is frozen: `targets/f7/api_symbols.csv` must be unchanged after the build, and the packager's C2-overlap check must pass. Nothing outside `applications_user/` and the replaced folders under `applications/external/` may change.
- The build fails if more than 25% of imported candidates are dropped for build failures, or if the update `.tgz` exceeds 200 MB (209,715,200 bytes).
- Every build writes `firmware/dist/apps-report.md`. Releases attach it.
- Release name for this step: `acacia-003`. README and CHANGELOG are updated in the task that changes what users get (standing user instruction).
- Commits are authored as `untamed-jr <126912135+untamed-jr@users.noreply.github.com>` with the Co-Authored-By and Claude-Session trailers. Push to `claude/upbeat-edison-e1n2za` and to `main` at the end of each task.

## Review Focus

1. **An imported winner fails to build while a Momentum copy of the same app exists:** Momentum's folder must come back, and the app must still ship. Pinned by `test_fallback_restores_momentum` in Task 1 and the restore step in Task 3.
2. **One folder defines several apps** (a main app plus plugins or sub-apps): all of its app IDs and names join duplicate grouping, and the folder moves or is dropped as a unit. Pinned by `test_multi_app_folder_groups_all_ids` in Task 1.
3. **Two sources have folders with the same name** (both Unleashed and RogueMaster have `snake_game`): destination folders must never collide. Pinned by `test_destination_folders_are_unique` in Task 1.
4. **Version strings that aren't plain numbers** ("1.2b", "v2", missing): comparison must fall through to source order instead of crashing or guessing. Pinned by `test_unparseable_versions_fall_back_to_source_order` in Task 1.
5. **A build where a whole category breaks at once** (for example an API change makes 400 apps fail): the build must stop, not ship a release missing half its apps. Pinned by `test_drop_ratio_gate` in Task 1 and the gate in Task 3.

---

### Task 1: App catalog logic, tested on the host

**Files:**

- Create: `firmware/tools/acacia_apps.py`
- Create: `firmware/tests/test_acacia_apps.py`
- Modify: `firmware/tests/run.sh` (also run `python3 -m unittest discover -s firmware/tests -p 'test_*.py'`)

**Interfaces (Produces, used by Tasks 2–3):**

- `SOURCES = ("momentum", "unleashed", "roguemaster")`, the tie-break order.
- `@dataclass(frozen=True) class AppInfo: appid: str; apptype: str; name: str; version: tuple[int, ...] | None; weburl: str; description: str`
- `@dataclass class Candidate: source: str; folder: Path; apps: list[AppInfo]` with `main` property = first app of type EXTERNAL/MENUEXTERNAL, and `dest_name` property = `"{prefix}_{rel}"` where prefix is `unl`/`rm` and `rel` is the folder's path under `applications/` with `/` replaced by `_` (Momentum candidates keep their own folder name).
- `parse_manifest(text: str) -> list[AppInfo]`: regex over `App(` blocks; never executes the file. Reads `appid`, `apptype` (the word after `FlipperAppType.`), `name`, `fap_version` (string `"1.2"` or tuple `(1, 2)`), `fap_weburl`, `fap_description`.
- `norm_name(name: str) -> str`, `norm_url(url: str) -> str` (lowercase, `http:`→`https:`, strip trailing `/` and `.git`), `parse_version(raw) -> tuple[int, ...] | None` (None unless every dot-separated part is digits).
- `is_jammer(app: AppInfo) -> bool`
- `scan(root: Path, source: str, subdirs: list[str]) -> list[Candidate]`
- `group_duplicates(cands: list[Candidate]) -> list[list[Candidate]]`: union-find over every app ID and every normalized display name in each folder.
- `rank(group, failed: set[str], overrides: dict[str, str]) -> list[Candidate]`: best first. `failed` holds `"{source}:{main appid}"` keys; `overrides` maps any app ID in the group to `"{source}:{appid}"`.
- `load_list(path: Path) -> dict[str, str]`: blocklist and overrides format, one entry per line, `#` starts a comment. Blocklist line: `source:appid  # reason` (`*` as source matches all). Overrides line: `appid = source:appid`.
- `drop_ratio_ok(imported: int, dropped: int, limit: float = 0.25) -> bool`
- CLI, all subcommands reading and writing the state file `firmware/work/acacia-apps.json`:
  - `import --momentum DIR --unleashed DIR --roguemaster DIR --blocklist FILE --overrides FILE`
  - `prune --build-dir DIR --log FILE`, exit code 0 when nothing changed, 3 when it changed the tree (another build round is needed)
  - `report --out FILE --tgz FILE`, exit code 1 when a gate fails

- [ ] **Step 1: Write the failing tests** in `firmware/tests/test_acacia_apps.py` (`unittest`; build fake trees with `tempfile.TemporaryDirectory`, each folder holding a small `application.fam`):
  - `test_parse_manifest_reads_fields`: a fam with two `App(` blocks yields two `AppInfo`; `fap_version="1.2"` and `fap_version=(1, 2)` both give `(1, 2)`.
  - `test_norm_name`: `norm_name("4 In A Row") == norm_name("4-in-a-row") == "4inarow"`.
  - `test_parse_version`: `"1.10"` → `(1, 10)`, and `(1, 10) > (1, 9)`; `"1.2b"`, `"v2"`, `""` → `None`.
  - `test_is_jammer`: "FZ nRF24 Jammer" → True; a description "jamming Wi-Fi" → True; "Jamboree" → False; "Pyjama" → False.
  - `test_groups_by_appid_and_by_name`: momentum `4inrow` "4 In A Row" and roguemaster `4_in_a_row` "4 In A Row" share one group; an unrelated app is alone.
  - `test_multi_app_folder_groups_all_ids`: a roguemaster folder with apps `a` and plugin `a_plugin`, and a momentum folder with app `a_plugin`, end up in one group.
  - `test_rank_same_weburl_higher_version_wins`: same `fap_weburl` (one with `.git` and a trailing `/`), roguemaster `(2, 0)` beats momentum `(1, 5)`.
  - `test_unparseable_versions_fall_back_to_source_order`: same weburl, versions `"1.2b"` and `"3"` → momentum first.
  - `test_rank_different_projects_source_order`: different weburls → momentum, unleashed, roguemaster.
  - `test_failed_ranks_last`: the roguemaster winner's key in `failed` → momentum first.
  - `test_override_wins`: `{"4inrow": "roguemaster:4_in_a_row"}` puts roguemaster first even against a higher momentum version.
  - `test_momentum_not_replaceable_outside_external`: a momentum app under `applications/system` always ranks first.
  - `test_momentum_not_replaceable_when_folder_has_other_apps`: a momentum folder holding the group's app plus an app from no other group ranks first.
  - `test_destination_folders_are_unique`: unleashed `system/snake_game` and roguemaster `external/snake_game` give `unl_system_snake_game` and `rm_external_snake_game`.
  - `test_fallback_restores_momentum`: run `import` on fake trees where roguemaster wins over a momentum app under `applications/external`, then `prune` with a fake build dir lacking the roguemaster `.fap`; the momentum folder exists again, the roguemaster folder is gone, the state file records the failure, and the exit code is 3.
  - `test_drop_ratio_gate`: `drop_ratio_ok(100, 25)` is True, `drop_ratio_ok(100, 26)` is False.
  - `test_blocklist_and_jammer_rule`: a blocklisted `*:foo` and a jammer are not imported, and both are recorded with reasons.

- [ ] **Step 2: Run the tests and watch them fail.** `bash firmware/tests/run.sh`. Expected: the C tests pass, then `ModuleNotFoundError: No module named 'acacia_apps'` (tests import it by adding `firmware/tools` to `sys.path`).

- [ ] **Step 3: Implement `firmware/tools/acacia_apps.py`** with the interfaces above. Momentum candidates come from every folder fbt scans, `applications/{services,main,settings,system,debug,external,examples,drivers}/*`, and apps of every type count for duplicate matching, so a built-in Momentum app also beats an imported copy. `import` copies each group's best candidate that is not Momentum into `<momentum>/applications_user/<dest_name>` (`shutil.copytree`), and when that winner replaces a Momentum folder, moves the Momentum folder to `<momentum>/../acacia-apps-held/<folder name>`. `prune` treats an imported app as built when its `<main appid>.fap` exists under `<build-dir>/.extapps/` (confirm this location on the first real build in Task 3 and adjust if fbt writes elsewhere); for each failure, records the error lines from `--log` that mention the folder, adds the key to `failed`, re-ranks its group and swaps folders to the new best (moving a held Momentum folder back). The state JSON keeps, per group: candidates (source, folder, app IDs, versions), winner, reason, and failures with error text.

- [ ] **Step 4: Run the tests.** `bash firmware/tests/run.sh`. Expected: `OK: all checks passed`, then `OK` from unittest with 17 tests.

- [ ] **Step 5: Commit** with the message "Firmware: app catalog tool for importing extra apps, with host tests". Push to the branch and to main.

### Task 2: Fetch the pinned sources and import winners in `prepare`

**Files:**

- Create: `firmware/UNLEASHED_REF`, `firmware/ROGUEMASTER_REF` (one full SHA each)
- Create: `firmware/apps/blocklist.txt` (header comment explaining the format; no entries yet, since the jammer rule is built in), `firmware/apps/overrides.txt` (header only)
- Modify: `firmware/build.sh`
- Modify: `.gitignore` (add `firmware/sources/`)

**Interfaces:**

- Consumes: the `import` subcommand from Task 1.
- Produces: after `bash firmware/build.sh prepare`, the Momentum work tree holds the imported folders in `applications_user/`, and `firmware/work/acacia-apps.json` exists. The tree is committed and tagged as before, so the version stays clean.

- [ ] **Step 1: Pin the refs.** Write the HEAD SHAs: `git ls-remote https://github.com/DarkFlippers/unleashed-firmware.git HEAD` and the same for RogueMaster.
- [ ] **Step 2: Fetch the sources in `build.sh`.** Add `fetch_source NAME URL REF`. It keeps `firmware/sources/NAME` as a partial clone (`--filter=blob:none --no-checkout`), fetches `REF` with `--depth 1`, and sets a non-cone sparse checkout of `/applications/` only, without submodules. Re-running with the same ref does no network work beyond the fetch. Run it for both sources at the start of `prepare`.
- [ ] **Step 3: Import in `prepare`.** After the patches and the theme pack, and before the commit: clear `firmware/work/acacia-apps-held`, then run `python3 firmware/tools/acacia_apps.py import` with the Momentum tree, both sources, and the two list files. The existing `git clean` already resets `applications_user/` and the `applications/external` submodule's working copy on the next prepare; check that it does (`git -C "$work" submodule foreach --recursive git clean -ffdx` plus `git checkout -f` if not).
- [ ] **Step 4: Run it.** `bash firmware/build.sh prepare`. Expected: it ends `prepared acacia-dev`; `ls firmware/work/momentum/applications_user | wc -l` is about 830; `git -C firmware/work/momentum show --stat HEAD -- targets/f7/api_symbols.csv` lists nothing; a second `prepare` gives the same folder list.
- [ ] **Step 5: Commit** with the message "Firmware: fetch Unleashed and RogueMaster at pinned commits and import their apps". Push to the branch and to main.

### Task 3: Build filter, fallbacks, gates and the report

**Files:**

- Modify: `firmware/build.sh` (`build`)

**Interfaces:**

- Consumes: `prune` and `report` from Task 1; `prepare` from Task 2.
- Produces: `firmware/dist/apps-report.md`, next to the `.tgz` and `.zip`.

- [ ] **Step 1: Build rounds.** In `build`, after `prepare`: run `./fbt -k faps` with output captured to `firmware/work/faps.log` (a failure here is expected and not fatal), then `acacia_apps.py prune --build-dir build/f7-firmware-C --log firmware/work/faps.log`. Repeat while `prune` exits 3, at most 3 rounds; a fourth would mean fallbacks keep failing, so stop with an error naming the groups. Then commit the pruned tree and re-tag (`git -c ... commit`, `git tag -f`), so the version is not marked dirty, and run `./fbt updater_package` as today. This run must not be `-k`.
- [ ] **Step 2: Gates and report.** After packaging: fail if `git -C "$work" diff --quiet "$ref" -- targets/f7/api_symbols.csv` reports a change. Then run `acacia_apps.py report --out firmware/dist/apps-report.md --tgz firmware/dist/flipper-z-f7-update-$version.tgz`, which also applies the 25% and 200 MB gates (exit 1 → the build fails). The report lists, in order: totals (Momentum apps, imported, replaced Momentum apps, dropped, blocked); duplicate groups with the winner and the rule that picked it; dropped apps with their first error line; blocked apps with their reason.
- [ ] **Step 3: Run the full build.** `bash firmware/build.sh build`. Expected:
  - It succeeds, and `firmware.dfu` is 880,589 bytes, the same as before this plan.
  - `tar tzf` of `resources.tar.gz` inside the `.tgz` shows `apps/` entries for imported apps (spot-check one RogueMaster game and one Unleashed Sub-GHz app).
  - The report has no jammer among imported apps.
  - Record the build time and the `.tgz` size in the commit body.
- [ ] **Step 4: Tune the lists from the report.** For each duplicate group the rule got visibly wrong (for example a "Plus" variant losing to an older plain version), add an `overrides.txt` line. Also look for duplicates the name rule cannot see, and blocklist the imported copy with the reason "duplicate of <Momentum app>": for example, Unleashed's "Bad USB" is Momentum's built-in "Bad KB" under another name. Add `blocklist.txt` lines for any app the report or the upstream issue trackers show as known-broken on Momentum, each with a reason. Rerun `build`, and check that the report reflects every entry.
- [ ] **Step 5: Commit** with the message "Firmware: build extra apps, drop what fails, report every decision". Push to the branch and to main.

### Task 4: CI and release

**Files:**

- Modify: `.github/workflows/ci.yml` (`firmware` job), `.github/workflows/release.yml`

**Interfaces:**

- Consumes: `firmware/dist/apps-report.md` from Task 3.

- [ ] **Step 1: CI.** In the `firmware` job, add `firmware/dist/apps-report.md` to the uploaded artifact (it is already in `firmware/dist/*`; confirm). Add an `actions/cache@v4` for `firmware/sources` keyed on `hashFiles('firmware/UNLEASHED_REF', 'firmware/ROGUEMASTER_REF')`. Set `timeout-minutes: 120` on the job.
- [ ] **Step 2: Release.** Use the same sources cache, and add `firmware/dist/apps-report.md` to the `gh release create` file list (rename it to `acacia-NNN-apps-report.md` when copying). Before building, fail early if the release exists: `gh release view "$TAG"` succeeding means stop.
- [ ] **Step 3: Push and check CI** with `gh api "repos/untamed-jr/Acacia-Firmware/actions/runs?head_sha=<sha>"`. Expected: `build`, `host-tests` and `firmware` all succeed, and the `firmware` artifact holds the report.
- [ ] **Step 4: Commit** with the message "CI: build and publish the extra-apps report". Push to the branch and to main.

### Task 5: Docs and the acacia-003 release

**Files:**

- Modify: `README.md`, `CHANGELOG.md`, `docs/firmware-device-check.md`

- [ ] **Step 1: README.** Add an "Apps" section after "Degrees", with numbers from the CI report:
  - where the apps come from, with the totals
  - how duplicates are resolved
  - that jammers are left out
  - where each release's apps report is
  - how to report a broken app: open an issue naming the app, and it goes on the blocklist
    Add the pin files and `firmware/tools/`, `firmware/apps/` to the project layout. Under building from source, say the first build also fetches Unleashed and RogueMaster. Mark the roadmap item "Extra apps from Unleashed and RogueMaster" done.
- [ ] **Step 2: CHANGELOG.** "Added": the app counts by source, and the apps report attached to each release. "Updated": any Momentum apps replaced by newer copies, with their names from the report.
- [ ] **Step 3: Device checklist.** Add checks that open:
  - one imported game
  - one Unleashed Sub-GHz app (Remote Analyzer)
  - one replaced Momentum app (if any)
  - the Apps menu, to check a category has no two entries with the same name
- [ ] **Step 4: Commit** with the message "Docs: extra apps from Unleashed and RogueMaster". Push to the branch and to main, wait for green CI, then run the Release workflow with `acacia-003`. Check that the release has four files (asset pack, `.tgz`, `.zip`, apps report) and that the downloaded `.tgz` is named `acacia-003` inside. Then reset `CHANGELOG.md` to its four empty headings, and commit and push.
