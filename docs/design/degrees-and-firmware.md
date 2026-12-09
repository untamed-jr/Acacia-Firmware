# Design: Acacia Firmware and the degree system

Status: **approved** (York joke degrees are numbered; joke names reworked around Masonic running jokes, per review)

## What and why

Acacia Firmware is Momentum firmware with the Acacia theme built in, and with the Flipper's levels
turned into Masonic degrees. Leveling up should feel like progressing through the lodge: the three
Blue Lodge degrees, then a path you choose (York Rite or Scottish Rite), then joke degrees once the
real ones run out.

The theme pack (acacia-001) can't do this, because level text and level count live in firmware code.

## The degree ladder

### Everyone: levels 1–3

| Level | Degree             |
| ----- | ------------------ |
| 1     | Entered Apprentice |
| 2     | Fellowcraft        |
| 3     | Master Mason       |

### Choosing a path

The first time the Flipper reaches level 4, it shows a screen titled **Choose your path**, with two
buttons: **York Rite** and **Scottish Rite**. The choice is saved, and the degree names after level 3
follow it. You can change it later in Momentum Settings (see "Where things live").

Until a path is chosen, level 4 and above show as "Master Mason" with a hint to choose a path.

### York Rite path

| Level | Degree                                                                                     |
| ----- | ------------------------------------------------------------------------------------------ |
| 4     | Mark Master                                                                                |
| 5     | Past Master                                                                                |
| 6     | Most Excellent Master                                                                      |
| 7     | Royal Arch Mason                                                                           |
| 8     | Royal Master                                                                               |
| 9     | Select Master                                                                              |
| 10    | Super Excellent Master                                                                     |
| 11    | Order of the Red Cross                                                                     |
| 12    | Order of Malta                                                                             |
| 13    | Order of the Temple                                                                        |
| 14–63 | 14°–63°: joke degrees, starting with 14° Keeper of the Canned Green Beans (no special 33°) |

### Scottish Rite path (Southern Jurisdiction, which includes Los Angeles)

| Level | Degree                                                                               |
| ----- | ------------------------------------------------------------------------------------ |
| 4     | 4° Secret Master                                                                     |
| 5     | 5° Perfect Master                                                                    |
| 6     | 6° Intimate Secretary                                                                |
| 7     | 7° Provost and Judge                                                                 |
| 8     | 8° Intendant of the Building                                                         |
| 9     | 9° Elu of the Nine                                                                   |
| 10    | 10° Elu of the Fifteen                                                               |
| 11    | 11° Elu of the Twelve                                                                |
| 12    | 12° Master Architect                                                                 |
| 13    | 13° Royal Arch of Solomon                                                            |
| 14    | 14° Perfect Elu                                                                      |
| 15    | 15° Knight of the East                                                               |
| 16    | 16° Prince of Jerusalem                                                              |
| 17    | 17° Knight of the East and West                                                      |
| 18    | 18° Knight Rose Croix                                                                |
| 19    | 19° Pontiff                                                                          |
| 20    | 20° Master of the Symbolic Lodge                                                     |
| 21    | 21° Noachite or Prussian Knight                                                      |
| 22    | 22° Knight of the Royal Axe                                                          |
| 23    | 23° Chief of the Tabernacle                                                          |
| 24    | 24° Prince of the Tabernacle                                                         |
| 25    | 25° Knight of the Brazen Serpent                                                     |
| 26    | 26° Prince of Mercy                                                                  |
| 27    | 27° Knight Commander of the Temple                                                   |
| 28    | 28° Knight of the Sun                                                                |
| 29    | 29° Scottish Knight of St. Andrew                                                    |
| 30    | 30° Knight Kadosh                                                                    |
| 31    | 31° Inspector Inquisitor                                                             |
| 32    | 32° Master of the Royal Secret                                                       |
| 33    | **33° Super Secret, Invite Only** (the joke stand-in for Inspector General Honorary) |
| 34–63 | 34°–63°: joke degrees, starting with 34° Keeper of the Canned Green Beans            |

Both paths end at level 63. Joke degrees only come after a path's real degrees: York gets 50 of
them (14°–63°), Scottish gets 30 (34°–63°).

### Joke degrees (only after the real degrees end)

Taken from the running jokes Masons make about themselves on r/freemasonry and in Masonic humor
columns: the canned green beans at every lodge dinner, the goat that new members are told they will
ride, reading the minutes, voting on how to change a light bulb, Past Masters who say "that's not how
we did it", the Illuminati check that never arrives, "points in or out" ring posts, 2B1ASK1, rings
bought online by non-members, Shriner parade cars and pancake-breakfast world domination.
Both paths end at 63° on a green-bean finale. None of them touch actual ritual.

The joke names run in the same order on both paths and start right after that path's last real
degree: York goes from 13° Order of the Temple to 14° Keeper of the Canned Green Beans, and Scottish
goes from 32° Master of the Royal Secret through 33° Super Secret, Invite Only to 34° Keeper of the
Canned Green Beans. Scottish runs out of levels at 63°, so it gets the first 30 names.

| York path | Scottish path | Joke degree                                           |
| --------- | ------------- | ----------------------------------------------------- |
| 14°       | 34°           | Keeper of the Canned Green Beans                      |
| 15°       | 35°           | Knight of the Pancake Breakfast                       |
| 16°       | 36°           | Rider of the Goat                                     |
| 17°       | 37°           | Reader of the Previous Minutes                        |
| 18°       | 38°           | Grand Balloter of the Light Bulb                      |
| 19°       | 39°           | Past Master of "Not How We Did It"                    |
| 20°       | 40°           | Still Waiting on the Illuminati Check                 |
| 21°       | 41°           | Keeper of "It's a Secret"                             |
| 22°       | 42°           | Grand Pancake Flipper                                 |
| 23°       | 43°           | Grand Inquisitor of Points In or Out                  |
| 24°       | 44°           | Prince of the Spaghetti Dinner                        |
| 25°       | 45°           | Knight of the Secret Handshake                        |
| 26°       | 46°           | Chairman of World Domination (Tabled)                 |
| 27°       | 47°           | Grand Washer of Breakfast Dishes                      |
| 28°       | 48°           | Sublime Reheater of the Sausage                       |
| 29°       | 49°           | Keeper of the Coffee Pot                              |
| 30°       | 50°           | Bought the Ring on Amazon                             |
| 31°       | 51°           | Exalted Asker of 2B1ASK1                              |
| 32°       | 52°           | Grand Lizard Person, Retired                          |
| 33°       | 53°           | Volunteered for Senior Deacon Again                   |
| 34°       | 54°           | Knight of the Folding Chair                           |
| 35°       | 55°           | Most Excellent Debater of Dues                        |
| 36°       | 56°           | Guardian of the Thermostat                            |
| 37°       | 57°           | Knight of the Square and Compass Bumper Sticker       |
| 38°       | 58°           | Knight of the Tiny Parade Car                         |
| 39°       | 59°           | Prince of the Unfinished Proficiency                  |
| 40°       | 60°           | Grand Treasurer of the Festive Board                  |
| 41°       | 61°           | Certified National Treasure Expert                    |
| 42°       | 62°           | Thrice Illustrious Latecomer                          |
| 43°       | 63°           | Supreme Grand Green Bean (last Scottish degree)       |
| 44°       | –             | Grand Steward of the Ice Machine                      |
| 45°       | –             | Knight of the Name Tag                                |
| 46°       | –             | Keeper of the Sacred Tupperware                       |
| 47°       | –             | Prince of the Parking Lot                             |
| 48°       | –             | Knight of the Long Toast                              |
| 49°       | –             | Grand Master of the Group Photo                       |
| 50°       | –             | Illustrious Finder of Reading Glasses                 |
| 51°       | –             | Most Venerable Early Bird                             |
| 52°       | –             | Grand Marshal of the Buffet Line                      |
| 53°       | –             | Knight of the Last Donut                              |
| 54°       | –             | Grand Herald of Announcements                         |
| 55°       | –             | Knight of the Raffle Ticket                           |
| 56°       | –             | Grand Custodian of the Coffee Filters                 |
| 57°       | –             | Exalted Keeper of the Spare Batteries                 |
| 58°       | –             | Most Patient Listener to Past Masters                 |
| 59°       | –             | Grand Archivist of Old Photos                         |
| 60°       | –             | Grand Commander of Casseroles                         |
| 61°       | –             | Knight of the Second Helping                          |
| 62°       | –             | Prince of the Perfect Parallel Park                   |
| 63°       | –             | Ultimate Grand Green Bean Emeritus (last York degree) |

## What you see on the Flipper

**Profile screen.** The three text lines next to the sprig portrait become:

1. The Flipper's name, unchanged
2. The degree number: `3°` for Blue Lodge degrees, `18°` on the Scottish path, `York 7` for the real York
   degrees, and the level with a ° for every joke degree (`14°`, `40°`)
3. The degree name, scrolling sideways when it doesn't fit (the line holds about 11 characters)

The "Mood: Happy" line goes away. The sprig portrait already shows mood by blooming or wilting.
The XP bar and XP numbers stay as they are.

**Level-up.** After the existing level-up animation ("Raised a degree"), a short popup names the new
degree, for example "You are now: Royal Arch Mason". Right closes it, the same button that closes the
level-up screen today. When a level-up reaches 4 or higher and no path is chosen yet, the
Choose your path screen appears instead: Left picks York Rite, Right picks Scottish Rite, and then
the popup names the new degree on that path.

**Idle animations.** Every asset pack written for Momentum, Acacia's included, lists its
animations for levels 1–30. When Momentum picks an idle animation it skips the ones outside the
current level, and if none are left it crashes. So Acacia picks animations as if the level were at
most 30: every pack keeps working at every degree, and the theme pack's manifest stays at
`Max level: 30`. (Changed during planning; this replaces raising `Max level` to 63, which would
have left every other pack crashing above level 30.)

## Leveling speed

Momentum reaches its top level (30) at 9,999 XP. Acacia keeps Momentum's thresholds for levels 1–29
unchanged, so existing Flippers keep their level, then continues the curve to level 63. Each
step is 25 XP bigger than the last (Momentum's last step is 1,349 XP), putting level 63 at about 68,500 XP. XP is earned by using apps and is
capped per day, so the higher degrees take a long time on purpose.

## How the firmware is built

**Approach: a small set of patches on top of a pinned Momentum release.** This repo doesn't copy
Momentum's code. It stores:

- `firmware/MOMENTUM_REF`: the Momentum release Acacia is built on (starting with `mntm-012`)
- `firmware/patches/`: Acacia's changes to Momentum, one patch file per feature
- `firmware/build.sh`: fetches Momentum at that release, applies the patches, puts the theme pack
  in place as the default asset pack, sets the firmware name and version to `acacia-NNN`, and runs
  Momentum's own build (`./fbt updater_package`)

GitHub Actions runs `build.sh` for every release, and the release gets the firmware files next to
the theme pack zip: `flipper-z-f7-update-acacia-NNN.tgz` for qFlipper and the web updater, and the
`.zip`.

Why patches instead of a full copy of Momentum: the repo stays small and readable, Acacia's own
changes are easy to see, and moving to a newer Momentum release is a one-line change plus
re-checking the patches. A full fork would bring along 30,000+ files and years of history that
aren't ours.

**Where things live (for the builder):**

- New files are kept whole under `firmware/overlay/` (same paths as in Momentum) and copied in;
  `firmware/patches/` only holds changes to Momentum's existing files
- Degree tables: a new `acacia_degrees.c`/`.h` in `applications/services/dolphin/helpers/`, holding
  the three tables above plus `acacia_degree_name(level, path)` and
  `acacia_degree_label(level, path, ...)` (the line-2 text). They use plain C only, so they are
  tested on a normal computer in CI
- Level count: `DOLPHIN_LEVELS` in `applications/services/dolphin/helpers/dolphin_state.c` takes its
  62 thresholds from a new `acacia_levels.h` next to it
- The chosen path: saved with Momentum's settings (`momentum_settings`), so it survives updates and
  doesn't change the dolphin state file format
- Path setting: a new "Masonic path" option under Momentum Settings → Misc → Dolphin (Not chosen /
  York Rite / Scottish Rite)
- Profile screen: `applications/settings/dolphin_passport/passport.c`
- Choose your path screen and the degree popup: shown from the desktop after a level-up event

## Not part of this step

- Extra apps from Unleashed and RogueMaster (next step after this)
- Changing which screens use stock pictures (they stay stock)
