### Added:

- SIM800 from Unleashed, for 1,013 apps. It didn't build before because Momentum's build tool rejected an Unleashed-only manifest setting; imports now leave that setting out.
- Linting in CI: Ruff checks the Python tools for mistakes and ShellCheck checks the shell scripts. Small issues it found are fixed; none changed what the tools do.
- README badges for downloads, the Flipper Zero platform, the Momentum version Acacia is built on, and each code check.

### Updated:

- Nothing yet

### Fixed:

- The build now stops if imported apps would change the firmware's size, keeps trying until every app has been sorted (up to 10 rounds), and checks every app in an imported folder rather than only the main one.
- The app import ignores commented-out lines in manifests, keeps plugin names out of duplicate matching, treats version 1 and 1.0 as equal, and no longer stops on a broken link in a source folder.
- CI keeps the build logs and the apps report when a firmware build fails.

### Removed:

- Nothing yet
