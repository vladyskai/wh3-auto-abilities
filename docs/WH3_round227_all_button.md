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

**Confirmed in game** (2026-12-24, a 40 v 40 skirmish run by Claude, no single unit selected first): the whole army was
selected in deployment, 3 seconds into the fight the button stood in its place with its tooltip, and one click switched
16 abilities on 9 units to automatic. A flaw showed up as well, fixed in round 228 (below).

**Not done.** The mod starts with the battle itself, so during deployment there is still no button.
No workbook (tuning round). The release pack was not rebuilt.

# Round 228: the button leaves with the selection (2026-12-24)

**Found** in the round-227 battle: the army selected in deployment was deselected, and the button stayed on screen until
the next selection.

**Cause.** The game had sent no selection message yet. The button then counts the last selected unit, and it did not look
at whether that unit's card still shows it as selected.

**Change.** In that situation the unit's own card decides. If the card shows "not selected", the button goes. A card that
cannot be read proves nothing, then the old rule holds. Nothing else changed.

**Proof.**
- Harness 226, section 0zz75 (AX1, AX2). RED on the round-227 files (the button stays), GREEN on both copies. Full suite
  8,904 checks, 0 failures. Every build gate passed, plus a new one. The cast trace matches apart from the 3 probe casts.
- In game, same battle again: shown with the carried-over selection, gone after clearing it, back when everyone is
  selected, gone again. No script error. Log: `archive/logs/battle_20261224_r227_r228_button.txt`.
- Test pack md5 `996c5f7eabf5943efa2cda4e1ca84640`, installed, unticked in the launcher.

**Not done.** No workbook (tuning round). The release pack was built on 2026-12-25 (md5 `ed39e84c97c16baa2a201cf5c2293f25`), uploaded by the user the same day.
