# Acacia Firmware: device check

Run this on a Flipper after flashing a new build (a release or a CI `acacia-dev` build). Each
check says what to do and what you should see. Levels and XP are set under **Momentum Settings →
Misc → Dolphin**:

- **Dolphin Level** jumps straight to a level, without a level-up.
- **Dolphin XP** changes XP by 1 per press (OK opens a number pad for an exact value). XP that lands
  exactly on a threshold makes the next level-up pending, so the desktop shows the new-mail
  animation; press **Right** on it to play the level-up. The quick recipe for a pending level-up:
  set **Dolphin Level** to the level you want the level-up to reach, then press **Left** once on
  **Dolphin XP**. That drops XP onto the threshold one level below.
- **Masonic Path** picks Not chosen, York Rite or Scottish Rite.

XP thresholds used below: 300 (level 3 → 4), 1,350 (level 9 → 10).

1. **Version.** Open **Settings → About** and page to the firmware screen. It shows `acacia-dev`
   for a CI build, or the release name, such as `acacia-002`.
2. **Default pack.** On a fresh install (an SD card with no `.int/.momentum_settings.txt` on it),
   the idle animations are Acacia's (the acacia sprig, the temple, the beehive) and **Momentum
   Settings → Interface → Graphics → Asset Pack** shows Acacia. On an upgrade from Momentum, the
   pack you had picked is still selected, including **Default**.
   - Pick **Default** under Asset Pack and restart the Flipper: Default is still selected and the
     stock dolphin animations play. Pick Acacia again afterwards.
3. **Blue Lodge.** Set **Dolphin Level** to 3, then open **Settings → Passport**. Line 2 reads `3`
   followed by a small drawn degree circle, and line 3 reads "Master Mason". The mood line is gone,
   and the portrait still changes with mood.
4. **Choose your path.** Set **Masonic Path** to Not chosen and **Dolphin XP** to 300. Back out to
   the desktop, wait for the new-mail animation and press **Right**. After the level-up animation, a
   card titled "Choose your path" appears with **York** on the left and **Scottish** on the right.
   - Press **OK**, then **Back**, **Up** and **Down**, opening and closing whatever they open. Each
     time you return to the desktop, the Choose your path card is still there.
   - Press **Right**: the card does not close, it shows "You are now: Secret Master". (Press
     **Left** instead to see "You are now: Mark Master".)
   - Press **Right** again: the card closes and idle animations resume.
   - **Masonic Path** now shows the path you picked, and Passport shows level 4's degree.
5. **Scottish 33°.** Set **Masonic Path** to Scottish Rite and **Dolphin Level** to 33. Passport
   shows `33` with the circle and "Super Secret, Invite Only".
6. **Long names.** Set **Masonic Path** to York Rite and **Dolphin Level** to 37. Passport line 3
   scrolls "Knight of the Square and Compass Bumper Sticker" without cutting it off. Then set
   **Dolphin XP** to 1,350 on York Rite and play the level-up: the card reads "You are now:" and
   "Super Excellent Master". Then set **Dolphin Level** to 37, press **Left** once on **Dolphin XP**
   (20,142) and play the level-up: the card shows "Knight of the Square and Compass Bumper
   Sticker" on lines that break between words, never inside one.
7. **York label.** With York Rite and **Dolphin Level** 7, Passport line 2 reads `York 7` with no
   circle, and line 3 reads "Royal Arch Mason".
8. **Idle animations above level 30.** Select the stock **Momentum** pack under Asset Pack, set
   **Dolphin Level** to 40 and leave the Flipper on the desktop for 10 minutes. Animations keep
   changing, and the Flipper does not crash or reboot. Switch back to Acacia afterwards.
9. **Max level.** Set **Dolphin Level** to 63. Passport shows "Max Level!" under the degree name
   ("Ultimate Grand Green Bean Emeritus" on York Rite, "Supreme Grand Green Bean" on Scottish Rite).
10. **Old settings file.** The settings live on the SD card at `SD Card/.int/.momentum_settings.txt`
    (the Flipper's `/int` storage is redirected there). Copy it to your computer with qFlipper,
    delete its `acacia_path` line, copy it back and restart the Flipper. **Masonic Path** shows Not
    chosen and nothing else changed. Put `acacia_path: 7` in the file instead and restart: it loads as
    Scottish Rite (values are clamped to 0–2), and Passport shows a sensible degree.
11. **Imported game.** Open **Apps → Games → Tetris Modern** (from RogueMaster). It starts, the
    pieces fall and respond to the buttons, and **Back** exits to the Games list.
12. **Unleashed Sub-GHz app.** Open **Apps → Sub-GHz → Seed Capturer** (from Unleashed). Its first
    screen opens without an error, and **Back** exits.
13. **Replaced Momentum app.** Open **Apps → Tools → Calculator** (a newer copy from RogueMaster
    replaces Momentum's). It opens and `2+2` gives `4`.
14. **No duplicate names.** Scroll through **Apps → Games** and **Apps → Sub-GHz**. No name appears
    twice in either list.
