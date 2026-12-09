#!/usr/bin/env bash
# Host-side unit tests: the pure-C Acacia degree logic (no Flipper headers) and
# the Python extra-apps import tool.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
helpers=firmware/overlay/applications/services/dolphin/helpers
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

cc -std=c11 -Wall -Wextra -Werror -I "$helpers" \
    firmware/tests/test_acacia.c "$helpers/acacia_degrees.c" -o "$tmp/test_acacia"
"$tmp/test_acacia"

# Host-side unit tests for the extra-apps import tool.
python3 -m unittest discover -s firmware/tests -p 'test_*.py'
