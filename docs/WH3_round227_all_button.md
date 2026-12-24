# Round 227: the arm-everything button without a wheel (2026-12-24)

**Request.** User, 2026-12-24, on the finding "the button that arms everything only appears after you have selected a
single unit with one of our abilities": "Please fix."

**Cause.** The button sits on the game's main battle panel (`hud_battle`). The mod learned that panel only while building
an ability badge, by walking up from an ability button. A selection without a wheel (the whole army, or units that share
no ability) shows no ability button, so the panel stayed unknown and the button was not built.

**Change.** When a selected unit owns an ability of ours and the panel is not known yet, the mod asks the game for the
panel by name (`FOURTH.hud_panel`). If building on it fails, it is forgotten and tried again, three times at most. An
ability badge can still teach the panel as before, with its own tries. Nothing else changed: same place, look, tooltip
and click. No trigger, roster or cast change.

**Proof.**
- Harness 225, section 0zz74 (AW1 to AW5). RED on the pre-round files: a group selected first shows no button.
- GREEN on both copies, full suite 8,892 checks, 0 failures.
- One edit to the mock: the button's own question for the panel is counted apart from the HUD walks.
- Every build gate passed, plus a new one. The release script is regenerated, its cast trace matches apart from the 3
  probe casts.
- Test pack md5 `c62834a1669a2c0a1e864e3e2989db74`, installed, unticked in the launcher.

**Not done.** NOT SEEN IN GAME yet. The mod starts with the battle itself, so during deployment there is still no
button. Whether a selection made during deployment is recognised the moment the battle starts was not checked in game.
No workbook (tuning round). The release pack was not rebuilt.
