#!/usr/bin/env bash
# Formats and lints the whole repository, or with --check only reports what needs fixing (CI runs that).
#
#   Python      Ruff format and Ruff lint   (ruff.toml)
#   C           clang-format    (.clang-format, copied from Momentum so Acacia's files match its code)
#   Shell       shfmt (4-space indent) and ShellCheck
#   Markdown,   Prettier        (.prettierrc.json, .prettierignore)
#   YAML, JSON
#
# The formatters are pinned; install them with:
#   pip install ruff==0.17.6 clang-format==18.1.8 shfmt-py==4.3.0 shellcheck-py==0.11.0.1
# Prettier runs through npx, so it needs Node.js.
set -euo pipefail
cd "$(dirname "$0")"

check=0
[ "${1:-}" = "--check" ] && check=1

c_files=$(git ls-files '*.c' '*.h')
sh_files=$(git ls-files '*.sh')

if [ "$check" = 1 ]; then
    python3 -m ruff format --check .
    python3 -m ruff check .
    # shellcheck disable=SC2086
    clang-format --dry-run --Werror $c_files
    # shellcheck disable=SC2086
    shfmt -i 4 -d $sh_files
    # shellcheck disable=SC2086
    shellcheck $sh_files
    npx --yes prettier@3.10.2 --check .
else
    python3 -m ruff check --fix .
    python3 -m ruff format .
    # shellcheck disable=SC2086
    clang-format -i $c_files
    # shellcheck disable=SC2086
    shfmt -i 4 -w $sh_files
    # shellcheck disable=SC2086
    shellcheck $sh_files
    npx --yes prettier@3.10.2 --write .
fi
