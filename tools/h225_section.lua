-- ============================================================================
-- HARNESS 225 (round 227): the arm-everything button without a wheel.
--   AW1 the first selection of the battle is a GROUP and no wheel is on screen: the button is there, at the user's spot
--       with its tooltip; one click arms every unit, both abilities fire
--   AW2 the same when the game sends no selection event and only the unit cards say "selected"
--   AW3 a selection that owns nothing of ours: no button and the panel is never asked for
--   AW4 the panel is asked for but building on it fails three times: no button yet, no fourth try; then one unit with a
--       wheel is selected: the button appears as before round 227
--   AW5 group first, then one unit with a wheel: still ONE button, and the unit's own letter appears
--   RED control: H225_LIVE and H225_ANN on docs/backups/round227/pre227_*.lua.
-- ============================================================================
function run_h225()
  local L225 = os.getenv("H225_LIVE") or LIVE
  local A225 = os.getenv("H225_ANN") or ANN
  local RED = (os.getenv("H225_LIVE") ~= nil) or (os.getenv("H225_ANN") ~= nil)
  local BH = "wh2_main_item_abilities_book_of_hoeth"
  local RF = "wh_main_weapon_abilities_runefang"
  local CASTER = "wh2_dlc13_emp_cha_huntsmen_general_0"
  local ALL = "zz_auto_badge_all"
  print("== HARNESS 225 - section 0zz74: the arm-everything button without a wheel ==")
  local FILES = { { path = A225, tag = "[annotated] " }, { path = L225, tag = "[live] " } }

  for fi, f in ipairs(FILES) do
    local TAG, base = f.tag, 23000 + fi * 100
    -- two owners with one ability each, a third unit with nothing; the bar only where a world shows a wheel
    local function world(wname, off, bar, card_state)
      local a, b, c = base + off, base + off + 1, base + off + 2
      local units = { { name = CASTER, uid = a, owns = { BH }, melee = false, dist = 300 },
                      { name = CASTER, uid = b, owns = { RF }, melee = true, dist = 300 },
                      { name = CASTER, uid = c, owns = {}, melee = false, dist = 300 } }
      local cards = {}
      for i, u in ipairs({ a, b, c }) do
        cards[i] = { id = tostring(u), state = (i < 3 and card_state) or "active", vis = true }
      end
      local W = make_world({ can_perform = true, units = units, cards = cards, bar = bar or {} })
      W.defaults_on = false
      print("== " .. TAG .. wname .. " ==")
      local ok = pcall(load_world, W, f.path)
      check(TAG .. wname .. ": the file loads", ok)
      if not ok then return nil end
      deploy_phases(W); ui(W)
      return W, a, b, c
    end
    local function shown(W)
      local r = W.badge_records[ALL]
      return r ~= nil and r.visible == true and not r.destroyed
    end
    local function n_fires(W, key)
      local n = 0
      for _, x in ipairs(W.fires) do if x.key == key then n = n + 1 end end
      return n
    end

    local W, a, b, c = world("AW1. a group first, no wheel on screen", 1)
    if W ~= nil then
      sel_group(W, { a, b, c }); ui(W); ui(W); ui(W)
      if RED then
        check(TAG .. "AW1-RED: the whole selection shows no button (built " .. tostring(W.all_badge_created or 0) .. ")", not shown(W))
      else
        local r = W.badge_records[ALL]
        check(TAG .. "AW1a: the button is shown, built once (" .. tostring(W.all_badge_created or 0) .. ")",
          shown(W) and W.all_badge_created == 1)
        check(TAG .. "AW1b: at the user's spot, bottom-centre, with its tooltip and icon", r ~= nil and r.offset[1] == -923
          and r.offset[2] == 0 and r.dock == 8 and r.tooltip ~= nil and r.images[0] == "ui/skins/default/icon_abilities.png")
        click(W, ALL); ui(W); ui(W)
        check(TAG .. "AW1c: the button looks pressed after the click", r ~= nil and r.state == "selected")
        for _, u in ipairs({ a, b, c }) do sel_event(W, u, false) end
        ui(W)
        check(TAG .. "AW1d: hidden when nothing is selected", not shown(W))
        W.conflict = true
        polln(W, 8)
        check(TAG .. "AW1e: one click armed both owners (Book of Hoeth " .. n_fires(W, BH) .. ", the Runefang " .. n_fires(W, RF) .. ")",
          n_fires(W, BH) >= 1 and n_fires(W, RF) >= 1)
      end
      check(TAG .. "AW1f: no UI error", W.ui_failures == 0)
      tally(W)
    end

    W, a, b, c = world("AW2. only the unit cards report the group", 11, nil, "selected")
    if W ~= nil then
      for _ = 1, 8 do ui(W) end
      check(TAG .. "AW2" .. (RED and "-RED" or "") .. ": shown " .. tostring(shown(W)), shown(W) == (not RED))
      tally(W)
    end

    W, a, b, c = world("AW3. the selection owns nothing of ours", 21)
    if W ~= nil then
      sel_event(W, c, true)
      for _ = 1, 6 do ui(W) end
      check(TAG .. "AW3: no button, the panel was asked for " .. tostring(W.panel_asks or 0) .. " time(s)",
        (W.all_badge_created or 0) == 0 and (W.panel_asks or 0) == 0)
      tally(W)
    end

    if not RED then
      W, a, b, c = world("AW4. the panel refuses, then a wheel teaches it", 31, { { id = "b1" } })
      if W ~= nil then
        -- no wheel from the start: the bar's button answers no key until W.ability_keys names one
        W.dock_fail_budget = 3
        sel_group(W, { a, b }); for _ = 1, 8 do ui(W) end
        check(TAG .. "AW4a: three tries (" .. tostring(W.all_badge_created or 0) .. "), none on screen",
          W.all_badge_created == 3 and not shown(W))
        W.dock_fail_budget = 0
        sel_event(W, b, false); ui(W)
        W.ability_keys["b1"] = BH
        sel_event(W, a, false); ui(W); sel_event(W, a, true)
        for _ = 1, 110 do ui(W) end
        check(TAG .. "AW4b: with one unit's wheel the button appears (built " .. tostring(W.all_badge_created or 0) .. ")",
          shown(W) and W.all_badge_created == 4)
        tally(W)
      end

      W, a, b, c = world("AW5. the group first, then one unit with a wheel", 41, { { id = "b1" } })
      if W ~= nil then
        sel_group(W, { a, b }); for _ = 1, 4 do ui(W) end
        check(TAG .. "AW5a: shown for the group", shown(W))
        sel_event(W, b, false); ui(W)
        W.ability_keys["b1"] = BH
        sel_event(W, a, false); ui(W); sel_event(W, a, true)
        for _ = 1, 110 do ui(W) end
        local letter = nil
        for name, r in pairs(W.badge_records) do if name ~= ALL and r.visible and r.text ~= nil then letter = r.text end end
        check(TAG .. "AW5b: one button (" .. tostring(W.all_badge_created or 0) .. ") and the unit's own letter (" .. tostring(letter) .. ")",
          shown(W) and W.all_badge_created == 1 and letter == "M")
        tally(W)
      end
    end
  end
end
