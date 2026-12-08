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

| Level | Degree |
|---|---|
| 1 | Entered Apprentice |
| 2 | Fellowcraft |
| 3 | Master Mason |

### Choosing a path

The first time the Flipper reaches level 4, it shows a screen titled **Choose your path**, with two
buttons: **York Rite** and **Scottish Rite**. The choice is saved, and the degree names after level 3
follow it. You can change it later in Momentum Settings (see "Where things live").

Until a path is chosen, level 4 and above show as "Master Mason" with a hint to choose a path.

### York Rite path

| Level | Degree |
|---|---|
| 4 | Mark Master |
| 5 | Past Master |
| 6 | Most Excellent Master |
| 7 | Royal Arch Mason |
| 8 | Royal Master |
| 9 | Select Master |
| 10 | Super Excellent Master |
| 11 | Order of the Red Cross |
| 12 | Order of Malta |
| 13 | Order of the Temple |
| 14–63 | 14°–63°: joke degrees 1–50 (no 33° title; the number is the level) |

### Scottish Rite path (Southern Jurisdiction, which includes Los Angeles)

| Level | Degree |
|---|---|
| 4 | 4° Secret Master |
| 5 | 5° Perfect Master |
| 6 | 6° Intimate Secretary |
| 7 | 7° Provost and Judge |
| 8 | 8° Intendant of the Building |
| 9 | 9° Elu of the Nine |
| 10 | 10° Elu of the Fifteen |
| 11 | 11° Elu of the Twelve |
| 12 | 12° Master Architect |
| 13 | 13° Royal Arch of Solomon |
| 14 | 14° Perfect Elu |
| 15 | 15° Knight of the East |
| 16 | 16° Prince of Jerusalem |
| 17 | 17° Knight of the East and West |
| 18 | 18° Knight Rose Croix |
| 19 | 19° Pontiff |
| 20 | 20° Master of the Symbolic Lodge |
| 21 | 21° Noachite or Prussian Knight |
| 22 | 22° Knight of the Royal Axe |
| 23 | 23° Chief of the Tabernacle |
| 24 | 24° Prince of the Tabernacle |
| 25 | 25° Knight of the Brazen Serpent |
| 26 | 26° Prince of Mercy |
| 27 | 27° Knight Commander of the Temple |
| 28 | 28° Knight of the Sun |
| 29 | 29° Scottish Knight of St. Andrew |
| 30 | 30° Knight Kadosh |
| 31 | 31° Inspector Inquisitor |
| 32 | 32° Master of the Royal Secret |
| 33 | **33° Super Secret, Invite Only** (the joke stand-in for Inspector General Honorary) |
| 34–63 | 34°–63°: joke degrees 1–30 |

Both paths end at level 63. York uses all 50 joke degrees; Scottish uses the first 30.

Joke degrees are numbered by level on both paths: level 40 is 40° on either path. On the York path
that means the first joke degree is 14° Keeper of the Canned Green Beans, right after the Order of the Temple.

### Joke degrees (shared list, in order)

Taken from the running jokes Masons make about themselves on r/freemasonry and in Masonic humor
columns: the canned green beans at every lodge dinner, the goat that new members are told they will
ride, reading the minutes, voting on how to change a light bulb, Past Masters who say "that's not how
we did it", the Illuminati check that never arrives, "points in or out" ring posts, 2B1ASK1, rings
bought online by non-members, Shriner parade cars and pancake-breakfast world domination.
Joke 30 (where the Scottish path ends) and joke 50 (where the York path ends) are both green-bean
finales. None of them touch actual ritual.

1. Keeper of the Canned Green Beans
2. Knight of the Pancake Breakfast
3. Rider of the Goat
4. Reader of the Previous Minutes
5. Grand Balloter of the Light Bulb
6. Past Master of "Not How We Did It"
7. Still Waiting on the Illuminati Check
8. Keeper of "It's a Secret"
9. Grand Pancake Flipper
10. Grand Inquisitor of Points In or Out
11. Prince of the Spaghetti Dinner
12. Knight of the Secret Handshake
13. Chairman of World Domination (Tabled)
14. Grand Washer of Breakfast Dishes
15. Sublime Reheater of the Sausage
16. Keeper of the Coffee Pot
17. Bought the Ring on Amazon
18. Exalted Asker of 2B1ASK1
19. Grand Lizard Person, Retired
20. Volunteered for Senior Deacon Again
21. Knight of the Folding Chair
22. Most Excellent Debater of Dues
23. Guardian of the Thermostat
24. Knight of the Square and Compass Bumper Sticker
25. Knight of the Tiny Parade Car
26. Prince of the Unfinished Proficiency
27. Grand Treasurer of the Festive Board
28. Certified National Treasure Expert
29. Thrice Illustrious Latecomer
30. Supreme Grand Green Bean
31. Grand Steward of the Ice Machine
32. Knight of the Name Tag
33. Keeper of the Sacred Tupperware
34. Prince of the Parking Lot
35. Knight of the Long Toast
36. Grand Master of the Group Photo
37. Illustrious Finder of Reading Glasses
38. Most Venerable Early Bird
39. Grand Marshal of the Buffet Line
40. Knight of the Last Donut
41. Grand Herald of Announcements
42. Knight of the Raffle Ticket
43. Grand Custodian of the Coffee Filters
44. Exalted Keeper of the Spare Batteries
45. Most Patient Listener to Past Masters
46. Grand Archivist of Old Photos
47. Grand Commander of Casseroles
48. Knight of the Second Helping
49. Prince of the Perfect Parallel Park
50. Ultimate Grand Green Bean Emeritus

## What you see on the Flipper

**Profile screen.** The three text lines next to the sprig portrait become:

1. The Flipper's name, unchanged
2. The degree number: `3°` for Blue Lodge degrees, `18°` on the Scottish path, `York 7` for the real York
   degrees, and the level with a ° for every joke degree (`14°`, `40°`)
3. The degree name, scrolling sideways when it doesn't fit (the line holds about 11 characters)

The "Mood: Happy" line goes away. The sprig portrait already shows mood by blooming or wilting.
The XP bar and XP numbers stay as they are.

**Level-up.** After the existing level-up animation ("Raised a degree"), a short popup names the new
degree, for example "You are now: Royal Arch Mason". On the first level-up past 3, the
Choose your path screen appears instead.

**Idle animations.** The animation manifest's `Max level` goes from 30 to 63, so the screensavers
keep showing at every degree.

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

- Degree tables: a new `acacia_degrees.c`/`.h` in the dolphin service, holding the three tables
  above plus `acacia_degree_name(level, path)` and `acacia_degree_number(level, path)`
- Level count: extend `DOLPHIN_LEVELS` in `applications/services/dolphin/helpers/dolphin_state.c`
- The chosen path: saved with Momentum's settings (`momentum_settings`), so it survives updates and
  doesn't change the dolphin state file format
- Path setting: a new "Masonic path" option under Momentum Settings → Misc → Dolphin (Not chosen /
  York Rite / Scottish Rite)
- Profile screen: `applications/settings/dolphin_passport/passport.c`
- Choose your path screen and the degree popup: shown from the desktop after a level-up event

## Not part of this step

- Extra apps from Unleashed and RogueMaster (next step after this)
- Changing which screens use stock pictures (they stay stock)
