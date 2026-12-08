# Acacia Firmware: device check

Run this on a Flipper after flashing a new build (a release or a CI `acacia-dev` build). Each
check says what to do and what you should see. Levels and XP are set under **Momentum Settings →
Misc → Dolphin**:

- **Dolphin Level** jumps straight to a level, without a level-up.
- **Dolphin XP** sets an exact XP value. A value that lands exactly on a threshold makes the next
  level-up pending, so the desktop shows the new-mail animation. Press **Right** on it to play the
  level-up.
- **Masonic Path** picks Not chosen, York Rite or Scottish Rite.

XP thresholds used below: 300 (level 3 → 4), 1,350 (level 9 → 10).

1. **Version.** Open **Settings → About** and page to the firmware screen. It shows `acacia-dev`
   for a CI build, or the release name, such as `acacia-002`.
2. **Default pack.** On a fresh install (no `.momentum_settings.txt` in internal storage before flashing), the
   idle animations are Acacia's (the acacia sprig, the temple, the beehive) and **Momentum
   Settings → Interface → Graphics → Asset Pack** shows Acacia. On an upgrade from Momentum, the
   pack you had picked is still selected.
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
   "Super Excellent Master", wrapped inside the card.
7. **York label.** With York Rite and **Dolphin Level** 7, Passport line 2 reads `York 7` with no
   circle, and line 3 reads "Royal Arch Mason".
8. **Idle animations above level 30.** Select the stock **Momentum** pack under Asset Pack, set
   **Dolphin Level** to 40 and leave the Flipper on the desktop for 10 minutes. Animations keep
   changing, and the Flipper does not crash or reboot. Switch back to Acacia afterwards.
9. **Max level.** Set **Dolphin Level** to 63. Passport shows "Max Level!" under the degree name
   ("Ultimate Grand Green Bean Emeritus" on York Rite, "Supreme Grand Green Bean" on Scottish Rite).
10. **Old settings file.** In qFlipper's file manager, copy `Internal storage/.momentum_settings.txt`
    to your computer, delete its `acacia_path` line, copy it back and restart the Flipper. **Masonic Path** shows Not chosen and
    nothing else changed. Put `acacia_path: 7` in the file instead and restart: it loads as
    Scottish Rite (values are clamped to 0–2), and Passport shows a sensible degree.
