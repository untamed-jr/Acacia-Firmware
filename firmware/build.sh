#!/usr/bin/env bash
# Build Acacia Firmware: Momentum (tag in firmware/MOMENTUM_REF) + firmware/overlay
# + firmware/patches + the Acacia theme as an asset pack + the apps Momentum lacks from
# Unleashed and RogueMaster (commits in firmware/UNLEASHED_REF and firmware/ROGUEMASTER_REF).
#
#   bash firmware/build.sh prepare           reset the Momentum tree and apply Acacia
#   bash firmware/build.sh build             prepare, build the apps (dropping what fails),
#                                            then ./fbt updater_package and the apps report
#   bash firmware/build.sh save-patch NAME   save uncommitted work-tree changes as the next patch
#
# ACACIA_VERSION names the build: acacia-NNN for releases, acacia-dev (default) otherwise.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fw="$root/firmware"
work="$fw/work/momentum"
dist="$fw/dist"
repo_url="https://github.com/Next-Flip/Momentum-Firmware.git"
ref="$(tr -d '[:space:]' <"$fw/MOMENTUM_REF")"
version="${ACACIA_VERSION:-acacia-dev}"
sources="$fw/sources"

die() {
    echo "build.sh: $*" >&2; exit 1
}

[[ "$version" =~ ^acacia-([0-9]{3}|dev)$ ]] ||
    die "ACACIA_VERSION must be acacia-NNN or acacia-dev, got '$version'"

# fetch_source NAME URL: keep firmware/sources/NAME at the commit in firmware/NAME_REF,
# with only applications/ checked out and file contents fetched on demand.
fetch_source() {
    local name="$1" url="$2" dir="$sources/$1" want
    want="$(tr -d '[:space:]' <"$fw/$(echo "$name" | tr '[:lower:]' '[:upper:]')_REF")"
    if [ ! -d "$dir/.git" ]; then
        git init -q "$dir"
        git -C "$dir" remote add origin "$url"
        git -C "$dir" sparse-checkout set --no-cone '/applications/'
    fi
    if [ "$(git -C "$dir" rev-parse -q --verify HEAD 2>/dev/null)" != "$want" ]; then
        echo ">> fetching $name $want"
        git -C "$dir" fetch -q --depth 1 --filter=blob:none origin "$want"
        git -C "$dir" checkout -q -f --detach "$want"
    fi
    [ "$(git -C "$dir" rev-parse HEAD)" = "$want" ] || die "$name is not at $want"
}

prepare() {
    fetch_source unleashed "https://github.com/DarkFlippers/unleashed-firmware.git"
    fetch_source roguemaster "https://github.com/RogueMaster/flipperzero-firmware-wPlugins.git"

    if [ ! -d "$work/.git" ]; then
        echo ">> cloning Momentum $ref"
        mkdir -p "$(dirname "$work")"
        git clone --depth 1 --branch "$ref" --recurse-submodules --shallow-submodules \
            "$repo_url" "$work"
    else
        echo ">> resetting Momentum tree to $ref"
        git -C "$work" checkout -q -f --detach "$ref"
        git -C "$work" submodule update -q --init --recursive --force
        # The apps import moves folders inside submodules: reset those too.
        git -C "$work" submodule foreach -q --recursive 'git reset -q --hard && git clean -qffdx'
        # Back to the tag, but keep the fbt toolchain and build cache.
        git -C "$work" clean -q -ffdx -e /toolchain -e /build
    fi

    echo ">> copying overlay"
    cp -a "$fw/overlay/." "$work/"

    local patch
    for patch in "$fw"/patches/*.patch; do
        [ -e "$patch" ] || continue
        echo ">> applying $(basename "$patch")"
        git -C "$work" apply --index "$patch" || die "patch failed to apply: $(basename "$patch")"
    done

    echo ">> building Acacia theme pack"
    python3 "$root/theme/tools/build_pack.py" >/dev/null
    rm -rf "$work/assets/packs/Acacia"
    mkdir -p "$work/assets/packs"
    cp -a "$root/theme/source/Acacia" "$work/assets/packs/Acacia"

    echo ">> importing extra apps"
    python3 "$fw/tools/acacia_apps.py" import --momentum "$work" \
        --unleashed "$sources/unleashed" --roguemaster "$sources/roguemaster" \
        --blocklist "$fw/apps/blocklist.txt" --overrides "$fw/apps/overrides.txt"

    commit_tree
    echo ">> prepared $version"
}

# Commit the work tree (and the apps submodule, where the import replaced folders)
# and tag it, so the firmware version is the tag and not marked dirty.
commit_tree() {
    local ext="$work/applications/external"
    if [ -n "$(git -C "$ext" status --porcelain)" ]; then
        git -C "$ext" add -A
        git -C "$ext" -c user.name=acacia-build -c user.email=build@localhost \
            commit -q -m "Acacia: replaced duplicates"
    fi
    git -C "$work" add -A
    git -C "$work" -c user.name=acacia-build -c user.email=build@localhost \
        commit -q --allow-empty -m "Acacia $version on Momentum $ref"
    git -C "$work" tag -f "$version" >/dev/null
}

build() {
    prepare
    build_apps
    echo ">> ./fbt updater_package"
    (cd "$work" && DIST_SUFFIX="$version" WORKFLOW_BRANCH_OR_TAG="$version" ./fbt updater_package)

    git -C "$work" diff --quiet "$ref" -- targets/f7/api_symbols.csv ||
        die "the firmware API changed (targets/f7/api_symbols.csv); imported apps must not change it"

    # Imported apps live on the SD card and must not grow the firmware, which has only
    # ~50 bytes of flash to spare. A change to Acacia's own firmware code changes the size
    # too: then check the new size fits and write it to firmware/FIRMWARE_SIZE.
    local size expected
    size=$(stat -c %s "$work/build/f7-firmware-C/firmware.dfu")
    expected=$(tr -d '[:space:]' <"$fw/FIRMWARE_SIZE")
    [ "$size" = "$expected" ] ||
        die "firmware.dfu is $size bytes, firmware/FIRMWARE_SIZE says $expected; imported apps must not change the firmware"

    local out="$work/dist/f7-C"
    mkdir -p "$dist"
    cp "$out/flipper-z-f7-update-$version.tgz" "$dist/"
    rm -f "$dist/flipper-z-f7-update-$version.zip"
    (cd "$out" && zip -qr "$dist/flipper-z-f7-update-$version.zip" "f7-update-$version")
    echo ">> wrote $dist/flipper-z-f7-update-$version.{tgz,zip}"

    python3 "$fw/tools/acacia_apps.py" report --out "$dist/apps-report.md" \
        --tgz "$dist/flipper-z-f7-update-$version.tgz" ||
        die "the apps report failed a release gate (see above)"
    echo ">> wrote $dist/apps-report.md"
}

# Build every app with fbt carrying on past failures, drop imported apps that produced
# no .fap (falling back to the next-best copy), and repeat until nothing changes.
build_apps() {
    local round rc log="$fw/work/faps.log"
    # Each round can only drop copies that failed, so this ends; a group of N copies needs
    # up to N+1 rounds. The bound only guards against a bug.
    for round in $(seq 1 10); do
        echo ">> building apps (round $round)"
        python3 "$fw/tools/acacia_apps.py" clean-faps --build-dir "$work/build/f7-firmware-C"
        (cd "$work" && ./fbt -k faps) >"$log" 2>&1 || true
        rc=0
        python3 "$fw/tools/acacia_apps.py" prune --build-dir "$work/build/f7-firmware-C" --log "$log" || rc=$?
        if [ "$rc" = 0 ]; then
            commit_tree
            return
        fi
        [ "$rc" = 3 ] || die "acacia_apps.py prune stopped the build (see above and $log)"
    done
    die "imported apps were still being replaced after 10 build rounds (see $log)"
}

save_patch() {
    local name="${1:-}"
    [ -n "$name" ] || die "usage: build.sh save-patch NAME"
    [ -d "$work/.git" ] || die "no work tree; run prepare first"

    local diff
    diff="$(git -C "$work" diff HEAD)"
    [ -n "$diff" ] || die "nothing to save: no changes in $work"

    local last=0 patch num
    for patch in "$fw"/patches/[0-9][0-9][0-9][0-9]-*.patch; do
        [ -e "$patch" ] || continue
        num=$((10#$(basename "$patch" | cut -c1-4)))
        [ "$num" -gt "$last" ] && last=$num
    done
    mkdir -p "$fw/patches"
    local file
    file="$fw/patches/$(printf '%04d' $((last + 1)))-$name.patch"
    printf '%s\n' "$diff" >"$file"
    echo ">> wrote ${file#"$root"/}"
}

case "${1:-}" in
prepare) prepare ;;
build) build ;;
save-patch) save_patch "${2:-}" ;;
*) die "usage: build.sh prepare | build | save-patch NAME" ;;
esac
