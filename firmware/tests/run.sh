#!/usr/bin/env bash
# Host-side unit tests for the pure-C Acacia degree logic (no Flipper headers).
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
helpers=firmware/overlay/applications/services/dolphin/helpers
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

cc -std=c11 -Wall -Wextra -Werror -I "$helpers" \
    firmware/tests/test_acacia.c "$helpers/acacia_degrees.c" -o "$tmp/test_acacia"
"$tmp/test_acacia"
