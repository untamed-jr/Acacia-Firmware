### Added:
- **Acacia Firmware**: Momentum `mntm-012` with the Acacia theme built in. Each release has `flipper-z-f7-update-acacia-NNN.tgz` (for qFlipper's Install from file) and `.zip` (for an SD-card update) next to the asset pack
- Firmware builds and host unit tests on every push, and a device checklist in `docs/firmware-device-check.md`
- Masonic degrees instead of dolphin levels: Entered Apprentice, Fellowcraft and Master Mason, then York Rite or Scottish Rite degrees, then joke degrees up to 63° (such as "Keeper of the Canned Green Beans")
- Profile screen shows the degree number (for example `3°`, or `York 7` for York Rite degrees, which have no number) and the degree name, which scrolls when it is too long
- After each level-up animation, a card names your new degree ("You are now: Mark Master")
- The first time you reach level 4, a **Choose your path** card appears: press Left for York Rite or Right for Scottish Rite. OK, Back, Up and Down leave it waiting until you pick
- **Masonic Path** setting under Momentum Settings → Misc → Dolphin: Not chosen, York Rite or Scottish Rite
- 63 levels instead of Momentum's 30. Levels 1–30 need the same XP as on Momentum, so a Flipper below level 30 keeps its level; one already at level 30 may start higher, because Momentum keeps counting XP past its top level. Level 63 needs 68,541 XP

### Updated:
- Acacia is the default asset pack on a fresh firmware install. A pack you already picked is kept

### Fixed:
- Idle animations keep playing above level 30 (asset packs only list animations up to level 30)

### Removed:
- The mood line on the profile screen (the portrait still shows the mood)
