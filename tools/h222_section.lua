-- ============================================================================
-- HARNESS 222 (round 224, the game patch of 2026-12-08, Steam build 27229048): the derived tables follow the new
--   game data. No trigger and no roster change.
--   0zz71 in both files: the charge-hold rows of The Withering and The Enfeebling Foe (Chaos Dwarf bound copies,
--         1 use -> 2 uses), Bloodthirst's lock 77 -> 85 s (effect 17 -> 25 s), the two new lock rows, the two
--         Thanquol on Boneripper variants in the Moulder set, the Assassin and the Eshin Sorcerer in the contact set,
--         the Bloodthirster's and the Lammasu's new hit points in the blob tables.
--   RED control: H222_LIVE / H222_ANN on docs/backups/round224/pre224_*.lua (none of it there, the old values there).
-- ============================================================================
function run_h222()
  local L222 = os.getenv("H222_LIVE") or LIVE
  local A222 = os.getenv("H222_ANN") or ANN
  local RED222 = (os.getenv("H222_LIVE") ~= nil) or (os.getenv("H222_ANN") ~= nil)
  local function cp(s, tok)
    local n, at = 0, 1
    while true do
      local i = raw_find(s, tok, at, true)
      if i == nil then return n end
      n = n + 1; at = i + #tok
    end
  end
  print("== HARNESS 222 - section 0zz71: the tables of the 2026-12-08 game patch ==")
  local NEW = {
    "\t\t[\"wh3_dlc23_spell_bound_the_withering\"] = 90,\n",
    "\t\t[\"wh3_dlc23_spell_bound_enfeebling_foe\"] = 60,\n",
    " wh3_main_lord_abilities_bloodthirst=85",
    "wh3_dlc23_spell_bound_the_withering=130",
    "wh3_dlc23_spell_bound_enfeebling_foe=77",
    "wh3_dlc29_skv_cha_thanquol_boneripper_warpfire_braziers",
    "wh3_dlc29_skv_cha_thanquol_boneripper_warpfire_projectors",
    "wh3_main_kho_mon_bloodthirster_0=70,8132",
    "wh3_dlc23_chd_mon_lammasu=45,6348",
  }
  local OLD = {
    " wh3_main_lord_abilities_bloodthirst=77",
    "wh3_main_kho_mon_bloodthirster_0=70,7732",
    "wh3_dlc23_chd_mon_lammasu=45,6048",
  }
  for _, f in ipairs({ { name = "live", path = L222 }, { name = "ann", path = A222 } }) do
    local s = read_file(f.path)
    local got, old = 0, 0
    for _, t in ipairs(NEW) do if cp(s, t) > 0 then got = got + 1 end end   -- present or not (a unit sits in several tables)
    for _, t in ipairs(OLD) do if cp(s, t) > 0 then old = old + 1 end end
    -- the contact set is one text line: count its units and look for the two new ones inside it
    local c0 = raw_find(s, "FOURTH.CONTACT_TEXT = \"", 1, true)
    local c1 = raw_find(s, "\"\n", c0 + 23, true)
    local line = string.sub(s, c0, c1)
    local units = cp(line, ";") + 1
    local two = cp(line, "wh2_main_skv_cha_assassin;") + cp(line, "wh2_dlc14_skv_cha_eshin_sorcerer_0;")
    if RED222 then
      -- 2 of the 9: the two Thanquol units are already named in other unit tables of the pre-patch file
      check("0zz71 " .. f.name .. " (RED): the pre-patch file has 2 of the 9 new tokens (" .. got .. "), the old values ("
        .. old .. " of 3), 503 contact units (" .. units .. ") without the two (" .. two .. ")",
        got == 2 and old == 3 and units == 503 and two == 0)
    else
      check("0zz71 " .. f.name .. ": the new rows (" .. got .. " of 9), no old value (" .. old .. "), 505 contact units ("
        .. units .. ") with the Assassin and the Eshin Sorcerer (" .. two .. " of 2)",
        got == 9 and old == 0 and units == 505 and two == 2)
    end
  end
end
