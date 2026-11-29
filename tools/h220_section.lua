-- ============================================================================
-- HARNESS 220 (round 222, sign-off): THE LOOK-ALIKES OF THE LIBER MORTIS (user: "Yes, check them", "Yes, build them").
--   0zz69 the round-222 tokens in both files.
--   SP1-SP5 each of the five placeable areas (Shield of the Old Ones, Supreme Shield, Gaze of Khaine, Lord of Grand
--       Cathay, Breath of Hatred): the caster out of melee, two of our units in melee 10 m apart, 60 and 70 m away ->
--       ONE ground cast under the closer one (RED: no cast).
--   SP6 the pair 90 m away: Gaze of Khaine (100 m real: bound 80) holds, the Shield (150 m real: bound 130) casts.
--   SP7 the Shield's caster alone in melee -> no cast (RED: one).
--   SP8 nobody clicks: the Shield starts armed, Gaze of Khaine (a risky entry) does not.
--   ST1 Staff of Damnation: the caster idle, an ally in melee 20 m away -> ONE unit cast on the ally (RED: none).
--   ST2 Staff: the caster (1,500) and an ally (900) in melee -> on the caster (GREEN and RED).
--   ST3 Staff: the ally in melee 190 m away (200 m real: bound 180) -> no cast.
--   MR1 Mantra of Righteousness: the caster idle, a Tiger Warrior ally in melee -> on the ally (RED: none).
--   MR2 Mantra: the ally in melee is no Tiger Warrior -> no cast (the game's target rule).
--   MR3 the Mantra's card names the rule.
--   CD1 Change or Die!: the caster idle, an ally in melee 20 m away -> ONE cast (RED: none).
--   CD2 Change or Die!: the ally in melee 40 m away (35 m area: 24) -> no cast.
--   CD3 Change or Die!: the caster itself in melee -> ONE cast (GREEN and RED).
--   RED control: H220_LIVE / H220_ANN on docs/backups/round222/pre222_*.lua.
-- ============================================================================
function run_h220()
  local L220 = os.getenv("H220_LIVE") or LIVE
  local A220 = os.getenv("H220_ANN") or ANN
  local RED220 = (os.getenv("H220_LIVE") ~= nil) or (os.getenv("H220_ANN") ~= nil)
  local SPOTS = {
    { id = "SP1", marker = "shield_of_the_old_ones", key = "wh2_main_character_abilities_shield_of_the_old_ones", real = 150 },
    { id = "SP2", marker = "supreme_shield_of_the_old_ones", key = "wh2_dlc12_character_abilities_supreme_shield_of_the_old_ones", real = 150 },
    { id = "SP3", marker = "gaze_of_khaine", key = "wh2_dlc10_lord_abilities_gaze_of_khaine", real = 100 },
    { id = "SP4", marker = "lord_of_grand_cathay", key = "wh3_dlc24_lord_abilities_lord_of_grand_cathay", real = 100 },
    { id = "SP5", marker = "breath_of_hatred", key = "wh3_dlc23_character_abilities_breath_of_hatred", real = 100 },
  }
  local SD = "wh_main_spell_bound_staff_of_damnation"
  local MR = "wh3_cp1_character_abilities_offense_prayer"
  local CD = "wh3_dlc24_character_abilities_change_or_die"
  local CASTER = "wh2_dlc13_emp_cha_huntsmen_general_0"
  local SWD = "wh_main_emp_inf_swordsmen"
  local TIGER = "wh3_cp1_cth_inf_iron_claw_guandao"
  local pre220 = checks
  local function cp(s, tok)
    local n, at = 0, 1
    while true do
      local i = raw_find(s, tok, at, true)
      if i == nil then return n end
      n = n + 1; at = i + #tok
    end
  end
  print("== HARNESS 220 - section 0zz69: the round-222 tokens ==")
  for _, f in ipairs({ { name = "live", path = L220 }, { name = "ann", path = A220 } }) do
    local s = read_file(f.path)
    local moved, old = 0, 0
    for _, e in ipairs(SPOTS) do
      moved = moved + cp(s, '\t{ marker = "' .. e.marker .. '", name = "')
        * cp(s, 'trigger = "ally_ground_melee_best",\n\t\tbadge = "zz_auto_badge_' .. e.marker .. '",\n')
      old = old + cp(s, 'trigger = "melee_unwavering",\n\t\tbadge = "zz_auto_badge_' .. e.marker .. '",\n')
    end
    local armed = cp(s, "\t\tstart_armed = true,   -- ROUND 222: its old family started armed (the best melee spot)\n")
    local arms = cp(s, "\t\tally_value_arm = true,   -- ROUND 222: the ally arm (the most valuable unit in melee)\n")
    local cod = cp(s, '\t{ marker = "change_or_die", name = "Change or Die!", trigger = "melee_or_wavering_aura",\n')
    local rule = cp(s, "\tability.atarget = (FOURTH.CARD_ALLY_FAMILY[ability.trigger] or ability.ally_value_arm ~= nil)\n")
    if RED220 then
      check("0zz69 " .. f.name .. " (RED): the pre-222 file has none of it, the five ride melee_unwavering",
        moved == 0 and old == 5 and armed == 0 and arms == 0 and cod == 0 and rule == 0)
    else
      check("0zz69 " .. f.name .. ": five entries moved (" .. moved .. "), still armed (" .. armed .. "), two ally arms (" .. arms
        .. "), Change or Die! (" .. cod .. "), the target rule on the ally arm (" .. rule .. ")",
        moved == 5 and old == 0 and armed == 5 and arms == 2 and cod == 1 and rule == 1)
      check("0zz69 " .. f.name .. ": 271 entries on melee_unwavering, 6 on ally_ground_melee_best, 4 on melee_or_wavering_aura",
        cp(s, 'trigger = "melee_unwavering"') == 271 and cp(s, 'trigger = "ally_ground_melee_best"') == 6
        and cp(s, 'trigger = "melee_or_wavering_aura"') == 4)
    end
  end
  local FILES = { { path = A220, tag = "[annotated] " }, { path = L220, tag = "[live] " } }
  local n_ok, n_all = 0, 0
  local function done(ok) n_all = n_all + 1; if ok then n_ok = n_ok + 1 end end
  local function verdict(TAG, id, text, ok)
    check(TAG .. id .. (RED220 and "-RED" or "") .. ": " .. text, ok)
    done(ok)
  end
  -- units[1] is the caster. values = { [uid] = strategic value }. no_click = the entry's own default decides.
  local function world(wname, units, key, marker, PATH, TAG, values, no_click, polls)
    local cards = {}
    for _, d in ipairs(units) do cards[#cards + 1] = { id = tostring(d.uid), state = "active", vis = true } end
    local W = make_world({ can_perform = true, units = units, cards = cards, bar = { { id = "b1", key = key } } })
    W.defaults_on = (no_click == true)
    print("== " .. TAG .. wname .. " ==")
    OH77.cap = nil
    local ok = pcall(load_world, W, PATH)
    check(TAG .. wname .. ": the file loads", ok)
    if not ok then tally(W); return nil end
    W.cap = OH77.cap
    deploy_phases(W); ui(W)
    for uid, v in pairs(values or {}) do
      local u = unit_of(W, uid)
      if u ~= nil then u.strategic_value = function(self) return v end end
    end
    if not no_click then
      sel_event(W, units[1].uid, true); ui(W); ui(W)
      click(W, "zz_auto_badge_" .. marker); ui(W)
      sel_event(W, units[1].uid, false); ui(W)
    end
    W.conflict = true
    polln(W, polls or 1)
    return W
  end
  local function hero(uid, key, o)
    local c = { name = CASTER, uid = uid, owns = { key }, melee = false, dist = 30, width = 2, men_alive = 1,
                unit_class = "com", hp_frac = 1.0, health_percent = 100 }
    for k, v in pairs(o or {}) do c[k] = v end
    return c
  end
  -- an ally: its gap to the caster, and its gaps to the other allies (both directions are given by the caller)
  local function ally(uid, dist, melee, gaps, o)
    local a = { name = SWD, uid = uid, owns = {}, melee = (melee == true), health_percent = 100, men_alive = 120,
                initial_men = 120, unit_class = "inf_mel", dist = dist, dist_by_target = gaps or {} }
    for k, v in pairs(o or {}) do a[k] = v end
    return a
  end
  local function spot(W)
    local g = W.ground_fires[1]
    return (g ~= nil and g.pos ~= nil) and tostring(g.pos.marker) or "none"
  end
  local function target(W)
    local x, id = W.fires[1], "none"
    if x ~= nil and x.target ~= nil then pcall(function() id = tostring(x.target:unique_ui_id()) end) end
    return id
  end
  local function counts(W) return #W.ground_fires .. " ground, " .. #W.fires .. " unit" end
  local function pair(b, d) return ally(b + 1, d, true, { [b + 2] = 10 }), ally(b + 2, d + 10, true, { [b + 1] = 10 }) end
  for _, f in ipairs(FILES) do
    local TAG, P = f.tag, f.path
    -- SP1-SP5: every placeable area, the caster idle, a pair of ours in melee 60 / 70 m away
    for i, e in ipairs(SPOTS) do
      local b = 22500 + 20 * i
      local a1, a2 = pair(b, 60)
      local W = world(e.id .. ". " .. e.marker .. ": the caster out of melee, two units in melee 10 m apart",
        { hero(b, e.key), a1, a2 }, e.key, e.marker, P, TAG)
      if W ~= nil then
        local good = (#W.ground_fires == 1 and #W.fires == 0 and spot(W) == "pos:" .. tostring(b + 1))
        if RED220 then good = (#W.ground_fires == 0 and #W.fires == 0) end
        verdict(TAG, e.id .. "a", counts(W) .. ", the spot " .. spot(W) .. " ("
          .. (RED220 and "RED: no cast" or "need ONE ground cast under the closer unit") .. ")", good)
        tally(W)
      else
        done(false)
      end
    end
    if not RED220 then
      -- SP6: the same pair 90 m away
      local b = 22700
      local a1, a2 = pair(b, 90)
      local W = world("SP6. Gaze of Khaine, the pair in melee 90 m away", { hero(b, SPOTS[3].key), a1, a2 },
        SPOTS[3].key, SPOTS[3].marker, P, TAG)
      if W ~= nil then
        verdict(TAG, "SP6a", counts(W) .. " (need none: 100 m real, the bound is 80 m)", #W.ground_fires == 0 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
      b = 22720
      a1, a2 = pair(b, 90)
      W = world("SP6. Shield of the Old Ones, the pair in melee 90 m away", { hero(b, SPOTS[1].key), a1, a2 },
        SPOTS[1].key, SPOTS[1].marker, P, TAG)
      if W ~= nil then
        verdict(TAG, "SP6b", counts(W) .. " (need ONE ground cast: 150 m real, the bound is 130 m)",
          #W.ground_fires == 1 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
    end
    do
      local b = 22740
      local W = world("SP7. Shield of the Old Ones, the caster alone in melee",
        { hero(b, SPOTS[1].key, { melee = true, dist = 5 }), ally(b + 1, 6, false) }, SPOTS[1].key, SPOTS[1].marker, P, TAG)
      if W ~= nil then
        local good = (#W.ground_fires == 0 and #W.fires == 0)
        if RED220 then good = (#W.ground_fires + #W.fires == 1) end
        verdict(TAG, "SP7a", counts(W) .. " (" .. (RED220 and "RED: one cast" or "need none") .. ")", good)
        tally(W)
      else
        done(false)
      end
    end
    if not RED220 then
      local b = 22760
      local a1, a2 = pair(b, 60)
      local W = world("SP8. nobody clicks: Shield of the Old Ones starts armed", { hero(b, SPOTS[1].key), a1, a2 },
        SPOTS[1].key, SPOTS[1].marker, P, TAG, nil, true)
      if W ~= nil then
        verdict(TAG, "SP8a", counts(W) .. " (need ONE ground cast without a click)", #W.ground_fires == 1 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
      b = 22780
      a1, a2 = pair(b, 60)
      W = world("SP8. nobody clicks: Gaze of Khaine (a risky entry) stays on M", { hero(b, SPOTS[3].key), a1, a2 },
        SPOTS[3].key, SPOTS[3].marker, P, TAG, nil, true)
      if W ~= nil then
        verdict(TAG, "SP8b", counts(W) .. " (need none without a click)", #W.ground_fires == 0 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
    end
    -- the ally arm: Staff of Damnation
    do
      local b = 22800
      local W = world("ST1. Staff of Damnation: the caster idle, an ally in melee 20 m away",
        { hero(b, SD, { dist = 20 }), ally(b + 1, 20, true) }, SD, "staff_of_damnation", P, TAG,
        { [b] = 1500, [b + 1] = 900 }, false, 4)
      if W ~= nil then
        local good = (#W.fires == 1 and #W.ground_fires == 0 and target(W) == tostring(b + 1))
        if RED220 then good = (#W.fires == 0 and #W.ground_fires == 0) end
        verdict(TAG, "ST1a", counts(W) .. ", the target " .. target(W) .. " ("
          .. (RED220 and "RED: no cast" or "need ONE unit cast on the ally") .. ")", good)
        tally(W)
      else
        done(false)
      end
      b = 22820
      W = world("ST2. Staff of Damnation: the caster (1,500) and an ally (900) in melee",
        { hero(b, SD, { melee = true, dist = 5 }), ally(b + 1, 20, true) }, SD, "staff_of_damnation", P, TAG,
        { [b] = 1500, [b + 1] = 900 }, false, 4)
      if W ~= nil then
        verdict(TAG, "ST2a", counts(W) .. ", the target " .. target(W) .. " (need ONE unit cast on the caster)",
          #W.fires == 1 and #W.ground_fires == 0 and target(W) == tostring(b))
        tally(W)
      else
        done(false)
      end
    end
    if not RED220 then
      local b = 22840
      local W = world("ST3. Staff of Damnation: the ally in melee 190 m away",
        { hero(b, SD, { dist = 20 }), ally(b + 1, 190, true) }, SD, "staff_of_damnation", P, TAG, nil, false, 4)
      if W ~= nil then
        verdict(TAG, "ST3a", counts(W) .. " (need none: 200 m real, the bound is 180 m)", #W.fires == 0 and #W.ground_fires == 0)
        tally(W)
      else
        done(false)
      end
    end
    -- the ally arm: Mantra of Righteousness (the game's rule: a Tiger Warrior target)
    do
      local b = 22860
      local W = world("MR1. Mantra of Righteousness: the caster idle, a Tiger Warrior ally in melee 20 m away",
        { hero(b, MR, { dist = 20 }), ally(b + 1, 20, true, nil, { name = TIGER }) }, MR, "offense_prayer", P, TAG, nil, false, 4)
      if W ~= nil then
        local good = (#W.fires == 1 and #W.ground_fires == 0 and target(W) == tostring(b + 1))
        if RED220 then good = (#W.fires == 0 and #W.ground_fires == 0) end
        verdict(TAG, "MR1a", counts(W) .. ", the target " .. target(W) .. " ("
          .. (RED220 and "RED: no cast" or "need ONE unit cast on the Tiger Warriors") .. ")", good)
        if not RED220 then
          local card = nil
          for _, e in ipairs(W.cap or {}) do if e.marker == "offense_prayer" then card = tostring(e.card) end end
          verdict(TAG, "MR3a", "the card: " .. tostring(card),
            card == "Fires in melee unless wavering, or on a more valuable ally in melee; Tiger Warrior allies only")
        end
        tally(W)
      else
        done(false)
      end
    end
    if not RED220 then
      local b = 22880
      local W = world("MR2. Mantra of Righteousness: the ally in melee is no Tiger Warrior",
        { hero(b, MR, { dist = 20 }), ally(b + 1, 20, true) }, MR, "offense_prayer", P, TAG, nil, false, 4)
      if W ~= nil then
        verdict(TAG, "MR2a", counts(W) .. " (need none: the game only lets it target Tiger Warriors)",
          #W.fires == 0 and #W.ground_fires == 0)
        tally(W)
      else
        done(false)
      end
    end
    -- Change or Die! on melee_or_wavering_aura
    do
      local b = 22900
      local W = world("CD1. Change or Die!: the caster idle, an ally in melee 20 m away",
        { hero(b, CD, { dist = 20 }), ally(b + 1, 20, true) }, CD, "change_or_die", P, TAG, nil, false, 4)
      if W ~= nil then
        local n = #W.fires + #W.ground_fires
        verdict(TAG, "CD1a", counts(W) .. " (" .. (RED220 and "RED: no cast" or "need ONE cast") .. ")",
          (RED220 and n == 0) or (not RED220 and n == 1))
        tally(W)
      else
        done(false)
      end
      b = 22920
      W = world("CD3. Change or Die!: the caster itself in melee",
        { hero(b, CD, { melee = true, dist = 5 }), ally(b + 1, 60, false) }, CD, "change_or_die", P, TAG, nil, false, 4)
      if W ~= nil then
        verdict(TAG, "CD3a", counts(W) .. " (need ONE cast)", #W.fires + #W.ground_fires == 1)
        tally(W)
      else
        done(false)
      end
    end
    if not RED220 then
      local b = 22940
      local W = world("CD2. Change or Die!: the ally in melee 40 m away",
        { hero(b, CD, { dist = 20 }), ally(b + 1, 40, true) }, CD, "change_or_die", P, TAG, nil, false, 4)
      if W ~= nil then
        verdict(TAG, "CD2a", counts(W) .. " (need none: 70% of its 35 m area is 24 m)", #W.fires + #W.ground_fires == 0)
        tally(W)
      else
        done(false)
      end
    end
  end
  check("HARNESS 220: every world behaved - " .. n_ok .. "/" .. n_all, n_ok == n_all)
  print("== HARNESS 220 done: " .. (checks - pre220) .. " checks in this section ==")
end
