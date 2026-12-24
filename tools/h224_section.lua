-- ============================================================================
-- HARNESS 224 (round 226): the game's own answer instead of the counted timer and the armour table.
--   The world's engine model: an accepted order starts after <lag> polls, winds up <wind> polls, loses a use, then
--   recharges <rech> polls. can_perform_special_ability answers true all the time, as in the field.
--   LR1 a 3-use ability (90 s in the table) whose live recharge is 100 polls: the second order goes out at the live
--       end, not at the table's 360 polls
--   LR2 the game says "recharging" from the start (the player cast it): no order
--   LR3 the engine swallows every order (the live state never moves): one order per LIVE_SETTLE_S, no faster
--   LR4 nothing readable: the counted timer as before (1 order in 120 polls, 2 in 370)
--   LR5 a wind-up ability with a one-second gap before the recharge: one order per cast, no order into the gap
--   LR6 the game says no without a reason: the old checks decide (an order), one log line
--   LR7 no wind-up, no recharge and 3 uses: the uses go out one after the other, then none
--   LC1 Mad Cap Mushrooms: another ability recharging by the game's answer (a cast by hand): it fires
--   LA1 armour 15 in the table, 90 live: Volley of High Arrows (armour rule 50) fires
--   LA2 armour 90 in the table, 20 live: it holds
--   LA3 no live answer: the table decides (fires at armour 90)
--   RED control: H224_LIVE and H224_ANN on docs/backups/round226/pre226_*.lua.
-- ============================================================================
function run_h224()
  local L224 = os.getenv("H224_LIVE") or LIVE
  local A224 = os.getenv("H224_ANN") or ANN
  local RED = (os.getenv("H224_LIVE") ~= nil) or (os.getenv("H224_ANN") ~= nil)
  local NURG = "wh3_main_lord_abilities_nurgling_tide"
  local DOOM = "wh3_dlc29_item_abilities_doom_glaive"   -- 3 uses, 120 s in the table, no wind-up
  local ROAR = "wh2_dlc17_unit_abilities_primeval_roar"
  local MCM = "wh_main_hero_abilities_mad_cap_mushrooms"
  local VO = "wh2_main_character_abilities_volley_of_high_arrows"
  local CASTER = "wh2_dlc13_emp_cha_huntsmen_general_0"
  local GG = "wh_main_vmp_inf_grave_guard_0"
  local TI = "wh_dlc04_vmp_inf_tithe_0"
  print("== HARNESS 224 - section 0zz73: the round-226 live reads ==")
  local FILES = { { path = A224, tag = "[annotated] " }, { path = L224, tag = "[live] " } }

  -- st: key -> { uses, rech (polls left), can, active, wind (polls left), lag }, answered in the game's text form
  local function text_of(st)
    local parts = {}
    for k, s in pairs(st) do
      local can = s.can
      if can == nil then can = not (s.rech > 0 or s.uses == 0) end
      parts[#parts + 1] = k .. "=" .. s.uses .. "/" .. string.format("%.2f", s.rech * 0.4) .. "/" .. tostring(can)
        .. "/" .. tostring(s.active == true) .. "/" .. (s.wind > 0 and string.format("%.2f", s.wind * 0.4) or "-1.00")
    end
    return table.concat(parts, ";")
  end

  local function world(wname, f, units, enemies, st, marker, stats)
    local cards, bar = {}, {}
    for _, d in ipairs(units) do cards[#cards + 1] = { id = tostring(d.uid), state = "active", vis = true } end
    for i, k in ipairs(units[1].owns) do bar[i] = { id = "b" .. i, key = k } end
    local W = make_world({ can_perform = true, units = units, enemies = enemies or {}, cards = cards, bar = bar })
    print("== " .. f.tag .. wname .. " ==")
    W.bm.get_player_alliance = function() return "OUR_ALLIANCE" end
    local ok = pcall(load_world, W, f.path)
    check(f.tag .. wname .. ": the file loads", ok)
    if not ok then return nil end
    local plain = W.common.get_context_value
    W.common.get_context_value = function(t, id, field)
      if st ~= nil and tonumber(id) == units[1].uid and field:sub(1, 29) == "BattleAbilityList.JoinString(" then return text_of(st) end
      local s = stats and stats[tonumber(id)]
      if s ~= nil and field == 'UnitDetailsContext.StatContextFromKey("stat_armour").Value' then return s[1] end
      if s ~= nil and field == "HealthValue" then return s[2] end
      return plain(t, id, field)
    end
    deploy_phases(W); ui(W)
    for i = 1, #(W.enemy_entries or {}) do
      local pr = W.enemy_entries[i]
      if pr ~= nil and pr.unit ~= nil then
        pr.unit.is_visible_to_alliance = function() return true end
        pr.unit.strategic_value = function() return 850 end
      end
    end
    sel_event(W, units[1].uid, true); ui(W); ui(W)
    click(W, "zz_auto_badge_" .. marker); ui(W)
    sel_event(W, units[1].uid, false); ui(W)
    W.conflict = true
    return W
  end

  -- one poll, then the engine: an order starts after m.lag polls, winds up m.wind, spends a use, recharges m.rech
  local function step(W, key, s, m, run)
    local before = #W.fires
    polln(W, 1)
    if s == nil or m == nil then return end
    if s.wind > 0 then
      s.wind = s.wind - 1
      if s.wind == 0 then run.gap = m.gap or 0 end
    elseif run.gap ~= nil then
      if run.gap == 0 then run.gap = nil; s.rech = m.rech else run.gap = run.gap - 1 end
    elseif run.lag ~= nil then
      run.lag = run.lag - 1
      if run.lag <= 0 then
        run.lag = nil
        if s.uses > 0 then s.uses = s.uses - 1 end
        if m.wind > 0 then s.wind = m.wind else s.rech = m.rech end
      end
    elseif s.rech > 0 then
      s.rech = s.rech - 1
    end
    if #W.fires > before and W.fires[#W.fires].key == key and not m.swallow then run.lag = run.lag or m.lag end
  end
  local function orders(W, key)
    local t = {}
    for _, x in ipairs(W.fires) do if x.key == key then t[#t + 1] = x.tick end end
    return t
  end
  local function row(uses, rech, can) return { uses = uses, rech = rech or 0, wind = 0, can = can } end
  local function melee(uid, keys) return { { name = CASTER, uid = uid, owns = keys, melee = true, dist = 5, width = 2,
    men_alive = 1, unit_class = "com", hp_frac = 1.0 } } end

  for fi, f in ipairs(FILES) do
    local TAG, base = f.tag, 22400 + fi * 200
    local function run_world(wname, off, key, marker, s, m, n)
      local W = world(wname, f, melee(base + off, { key }), nil, s and { [key] = s } or nil, marker)
      if W == nil then return {}, nil end
      local run = {}
      for _ = 1, n do step(W, key, s, m, run) end
      local t = orders(W, key)
      return t, W
    end
    local function show(t) return #t .. " order(s) at polls " .. table.concat(t, ",") end

    local t, W = run_world("LR1. live recharge 100 polls, the table says 360", 1, NURG, "nurgling_tide", row(3), { lag = 2, wind = 0, rech = 100 }, 260)
    local g1, g2 = (t[2] or 0) - (t[1] or 0), (t[3] or 0) - (t[2] or 0)
    if RED then check(TAG .. "LR1-RED: " .. show(t) .. " (the counted timer still holds it)", #t == 1)
    else check(TAG .. "LR1: " .. show(t), #t == 3 and g1 >= 100 and g1 <= 115 and g2 >= 100 and g2 <= 115) end
    if W ~= nil then
      if TAG == "[live] " and not RED then
        check(TAG .. "LR1b: the log says how much longer the counted timer would have held it",
          count_log(W, "LIVE: nurgling_tide on unit " .. (base + 1) .. " is ready, the counted timer would hold it") == 2)
      end
      tally(W)
    end

    t, W = run_world("LR2. the game says recharging from the start", 2, NURG, "nurgling_tide", row(3, 1000), { lag = 2, wind = 0, rech = 1000 }, 60)
    check(TAG .. "LR2" .. (RED and "-RED" or "") .. ": " .. show(t), #t == (RED and 1 or 0))
    if W ~= nil then tally(W) end

    t, W = run_world("LR3. the engine swallows the orders", 3, NURG, "nurgling_tide", row(3), { swallow = true, lag = 0, wind = 0, rech = 0 }, 62)
    if RED then check(TAG .. "LR3-RED: " .. show(t), #t == 1)
    else
      local ok = #t >= 3
      for i = 2, #t do if t[i] - t[i - 1] < 20 then ok = false end end
      check(TAG .. "LR3: " .. show(t) .. " (one per 5 s = 20 polls)", ok)
    end
    if W ~= nil then tally(W) end

    t, W = run_world("LR4. nothing readable: the counted timer", 4, NURG, "nurgling_tide", nil, nil, 370)
    check(TAG .. "LR4: " .. show(t), #t == 2 and t[2] - t[1] >= 360)
    if W ~= nil then tally(W) end

    if not RED then
      t, W = run_world("LR5. a wind-up, a gap, then the recharge", 5, ROAR, "primeval_roar", row(-1), { lag = 9, wind = 11, gap = 4, rech = 80 }, 230)
      check(TAG .. "LR5: " .. show(t), #t >= 2 and #t <= 3 and t[2] - t[1] >= 104 and t[2] - t[1] <= 122)
      if W ~= nil then tally(W) end

      t, W = run_world("LR6. a 'no' without a reason", 6, NURG, "nurgling_tide", row(3, 0, false), nil, 40)
      check(TAG .. "LR6: " .. show(t), #t == 1)
      if W ~= nil then
        if TAG == "[live] " then check(TAG .. "LR6b: said once in the log", count_log(W, "cannot be cast, with no recharge") == 1) end
        tally(W)
      end

      t, W = run_world("LR7. three uses, no wind-up, no recharge", 7, DOOM, "doom_glaive", row(3), { lag = 2, wind = 0, rech = 0 }, 80)
      check(TAG .. "LR7: " .. show(t), #t == 3 and t[3] - t[1] <= 40)
      if W ~= nil then tally(W) end
    end

    -- LC1: another ability of the caster recharges, cast by the player
    W = world("LC1. another ability recharging by the game's answer", f, melee(base + 11, { MCM, NURG }), nil,
      { [MCM] = row(-1), [NURG] = row(2, 200) }, "mad_cap_mushrooms")
    if W ~= nil then
      polln(W, 6)
      t = orders(W, MCM)
      check(TAG .. "LC1" .. (RED and "-RED" or "") .. ": " .. show(t), #t == (RED and 0 or 1))
      tally(W)
    end

    local function arrows(wname, off, etype, live, want_green, want_red)
      local uid = base + off
      local units = { { name = CASTER, uid = uid, owns = { VO }, melee = false, dist = 100, pos = { 0, 0, 0 }, width = 2,
        men_alive = 1, unit_class = "com" } }
      local foe = { { uid = uid + 5, name = etype, melee = false, pos = { 0, 0, 150 }, width = 29.4, men_alive = 120,
        initial_men = 120, unit_class = "inf_mel" } }
      local X = world(wname, f, units, foe, nil, "character_abilities_volley_of_high_arrows", live and { [uid + 5] = live } or nil)
      if X == nil then return end
      polln(X, 4)
      local n = #orders(X, VO)
      local want = RED and want_red or want_green
      check(TAG .. wname:sub(1, 3) .. (RED and "-RED" or "") .. ": " .. n .. " order(s), want " .. want, n == want)
      tally(X)
    end
    arrows("LA1. armour 15 in the table, 90 live", 20, TI, { 90, 7200 }, 1, 0)
    arrows("LA2. armour 90 in the table, 20 live", 40, GG, { 20, 9840 }, 0, 1)
    arrows("LA3. no live answer: the table's armour 90", 60, GG, nil, 1, 1)
  end
end
