-- ============================================================================
-- HARNESS 219 (round 221, sign-off): THE LIBER MORTIS on ally_ground_melee_best (user: "A, best melee spot").
--   0zz68 the round-221 tokens in both files.
--   LM1 the caster out of melee, two of our units in melee 10 m apart, 60 and 70 m away -> ONE ground cast under the
--       closer one (RED: no cast, the old rule needs the caster himself in melee).
--   LM2 one unit of ours in melee -> no cast (never a lone unit).
--   LM3 two units in melee 40 m apart -> no cast (not under one 24 m area).
--   LM4 two groups in melee: the cheap pair close by, the valuable pair further -> the cast lands under the valuable pair.
--   LM5 the caster in melee with one unit in melee next to him -> ONE ground cast at the caster's feet (RED: the old
--       unit-form cast on himself).
--   LM6 the caster alone in melee -> no cast (RED: one).
--   LM7 the pair in melee 140 m away -> no cast (the 130 m cast bound).
--   LM8 one of the two is routing -> no cast.
--   LM9 the chosen unit drifts past the bound between the pick and the cast -> the re-check holds the cast.
--   LM10 nobody clicks: the entry starts armed (its old family did).
--   RED control: H219_LIVE / H219_ANN on docs/backups/round221/pre221_*.lua.
-- ============================================================================
function run_h219()
  local L219 = os.getenv("H219_LIVE") or LIVE
  local A219 = os.getenv("H219_ANN") or ANN
  local RED219 = (os.getenv("H219_LIVE") ~= nil) or (os.getenv("H219_ANN") ~= nil)
  local LM = "wh2_dlc09_lord_abilities_the_liber_mortis"
  local pre219 = checks
  local function cp(s, tok)
    local n, at = 0, 1
    while true do
      local i = raw_find(s, tok, at, true)
      if i == nil then return n end
      n = n + 1; at = i + #tok
    end
  end
  print("== HARNESS 219 - section 0zz68: the round-221 tokens ==")
  for _, f in ipairs({ { name = "live", path = L219 }, { name = "ann", path = A219 } }) do
    local s = read_file(f.path)
    local got = cp(s, '\t{ marker = "the_liber_mortis", name = "The Liber Mortis", trigger = "ally_ground_melee_best",\n')
      + cp(s, "\nfunction FOURTH.evaluate_ally_ground_melee_best(unit, routing)\n")
      + cp(s, "\tally_ground_melee_best = FOURTH.evaluate_ally_ground_melee_best,   -- ROUND 221\n")
      + cp(s, '\tally_ground_melee_best = "Fires where two or more of your units fight in melee, the most valuable group first",   -- ROUND 221\n')
      + cp(s, "\nFOURTH.MELEE_SPOT_MIN_UNITS = 2 ")
      + cp(s, '\t\tif FOURTH.ah_mode == "melee_spot" then\n\t\t\thp_ok = (FOURTH.ah_in_melee(chosen) == true)\n\t\tend\n')
      + cp(s, "\t\taura_real = 35,\n\t\tally_range_real = 150,\n\t\tstart_armed = true,   -- ROUND 221: its old family started armed\n")
    local old = cp(s, '\t{ marker = "the_liber_mortis", name = "The Liber Mortis", trigger = "melee_unwavering",\n')
    if RED219 then
      check("0zz68 " .. f.name .. " (RED): the pre-221 file has none of it, the entry rides melee_unwavering",
        got == 0 and old == 1)
    else
      check("0zz68 " .. f.name .. ": the entry, the evaluator, its wiring, its card, the minimum, the re-check, the fields ("
        .. got .. " of 7)", got == 7 and old == 0)
      check("0zz68 " .. f.name .. ": 277 entries on melee_unwavering, 1 on ally_ground_melee_best",
        cp(s, 'trigger = "melee_unwavering"') == 277 and cp(s, 'trigger = "ally_ground_melee_best"') == 1)
    end
  end
  local FILES = { { path = A219, tag = "[annotated] " }, { path = L219, tag = "[live] " } }
  local n_ok, n_all = 0, 0
  local function done(ok) n_all = n_all + 1; if ok then n_ok = n_ok + 1 end end
  local function verdict(TAG, id, text, ok)
    check(TAG .. id .. (RED219 and "-RED" or "") .. ": " .. text, ok)
    done(ok)
  end
  -- units[1] is the caster. values = { [uid] = strategic value }. no_click = the entry's own default decides.
  local function world(wname, units, PATH, TAG, values, no_click)
    local cards = {}
    for _, d in ipairs(units) do cards[#cards + 1] = { id = tostring(d.uid), state = "active", vis = true } end
    local W = make_world({ can_perform = true, units = units, cards = cards, bar = { { id = "b1", key = LM } } })
    W.defaults_on = (no_click == true)
    print("== " .. TAG .. wname .. " ==")
    local ok = pcall(load_world, W, PATH)
    check(TAG .. wname .. ": the file loads", ok)
    if not ok then tally(W); return nil end
    deploy_phases(W); ui(W)
    for uid, v in pairs(values or {}) do
      local u = unit_of(W, uid)
      if u ~= nil then u.strategic_value = function(self) return v end end
    end
    if not no_click then
      sel_event(W, units[1].uid, true); ui(W); ui(W)
      click(W, "zz_auto_badge_the_liber_mortis"); ui(W)
      sel_event(W, units[1].uid, false); ui(W)
    end
    W.conflict = true
    polln(W, 1)
    return W
  end
  local function arkhan(uid, melee)
    return { name = "wh2_dlc09_tmb_cha_arkhan_0", uid = uid, owns = { LM }, melee = (melee == true), health_percent = 100 }
  end
  -- an ally: its gap to the caster, and its gaps to the other allies (both directions are given by the caller)
  local function ally(uid, dist, melee, gaps, o)
    local a = { name = "wh2_dlc09_tmb_inf_tomb_guard_0", uid = uid, owns = {}, melee = (melee == true), health_percent = 100,
                dist = dist, dist_by_target = gaps or {} }
    for k, v in pairs(o or {}) do a[k] = v end
    return a
  end
  local function spot(W)
    local g = W.ground_fires[1]
    return (g ~= nil and g.pos ~= nil) and tostring(g.pos.marker) or "none"
  end
  local function counts(W) return #W.ground_fires .. " ground, " .. #W.fires .. " unit" end
  for _, f in ipairs(FILES) do
    local TAG, P = f.tag, f.path
    do
      local b = 22300
      local W = world("LM1. the caster out of melee, two units in melee 10 m apart",
        { arkhan(b, false), ally(b + 1, 60, true, { [b + 2] = 10 }), ally(b + 2, 70, true, { [b + 1] = 10 }) }, P, TAG)
      if W ~= nil then
        local good = (#W.ground_fires == 1 and #W.fires == 0 and spot(W) == "pos:" .. tostring(b + 1))
        if RED219 then good = (#W.ground_fires == 0 and #W.fires == 0) end
        verdict(TAG, "LM1a", counts(W) .. ", the spot " .. spot(W) .. " ("
          .. (RED219 and "RED: no cast" or "need ONE ground cast under the closer unit") .. ")", good)
        if not RED219 and TAG == "[live] " then
          verdict(TAG, "LM1b", "the reason names the group and the distance [live log]",
            count_log(W, "melee spot: an ally in melee, 2 of our units in melee within 24m (value 0), distance 60.0 of 130m - cast under the ally") >= 1)
        end
        tally(W)
      else
        done(false)
      end
    end
    if not RED219 then
      local b = 22320
      local W = world("LM2. one unit of ours in melee", { arkhan(b, false), ally(b + 1, 60, true), ally(b + 2, 62, false) }, P, TAG)
      if W ~= nil then
        verdict(TAG, "LM2a", counts(W) .. " (need none: never a lone unit)", #W.ground_fires == 0 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
      b = 22340
      W = world("LM3. two units in melee 40 m apart",
        { arkhan(b, false), ally(b + 1, 60, true, { [b + 2] = 40 }), ally(b + 2, 70, true, { [b + 1] = 40 }) }, P, TAG)
      if W ~= nil then
        verdict(TAG, "LM3a", counts(W) .. " (need none: 40 m is outside the 24 m area)", #W.ground_fires == 0 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
      b = 22360
      W = world("LM4. the cheap pair close by, the valuable pair further",
        { arkhan(b, false),
          ally(b + 1, 30, true, { [b + 2] = 8, [b + 3] = 60, [b + 4] = 60 }),
          ally(b + 2, 32, true, { [b + 1] = 8, [b + 3] = 60, [b + 4] = 60 }),
          ally(b + 3, 90, true, { [b + 1] = 60, [b + 2] = 60, [b + 4] = 5 }),
          ally(b + 4, 95, true, { [b + 1] = 60, [b + 2] = 60, [b + 3] = 5 }) }, P, TAG,
        { [b + 1] = 300, [b + 2] = 300, [b + 3] = 900, [b + 4] = 900 })
      if W ~= nil then
        verdict(TAG, "LM4a", counts(W) .. ", the spot " .. spot(W) .. " (need the valuable pair's closer unit)",
          #W.ground_fires == 1 and #W.fires == 0 and spot(W) == "pos:" .. tostring(b + 3))
        tally(W)
      else
        done(false)
      end
    end
    do
      local b = 22380
      local W = world("LM5. the caster in melee with one unit in melee next to him",
        { arkhan(b, true), ally(b + 1, 6, true) }, P, TAG)
      if W ~= nil then
        local good = (#W.ground_fires == 1 and #W.fires == 0 and spot(W) == "pos:" .. tostring(b))
        if RED219 then good = (#W.ground_fires == 0 and #W.fires == 1) end
        verdict(TAG, "LM5a", counts(W) .. ", the spot " .. spot(W) .. " ("
          .. (RED219 and "RED: the old unit-form cast on himself" or "need ONE ground cast at the caster's feet") .. ")", good)
        tally(W)
      else
        done(false)
      end
    end
    do
      local b = 22400
      local W = world("LM6. the caster alone in melee", { arkhan(b, true), ally(b + 1, 6, false) }, P, TAG)
      if W ~= nil then
        local good = (#W.ground_fires == 0 and #W.fires == 0)
        if RED219 then good = (#W.fires == 1) end
        verdict(TAG, "LM6a", counts(W) .. " (" .. (RED219 and "RED: one cast" or "need none") .. ")", good)
        tally(W)
      else
        done(false)
      end
    end
    if not RED219 then
      local b = 22420
      local W = world("LM7. the pair in melee 140 m away",
        { arkhan(b, false), ally(b + 1, 140, true, { [b + 2] = 10 }), ally(b + 2, 145, true, { [b + 1] = 10 }) }, P, TAG)
      if W ~= nil then
        verdict(TAG, "LM7a", counts(W) .. " (need none: the cast bound is 130 m)", #W.ground_fires == 0 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
      b = 22440
      W = world("LM8. one of the two is routing",
        { arkhan(b, false), ally(b + 1, 60, true, { [b + 2] = 10 }), ally(b + 2, 70, true, { [b + 1] = 10 }, { routing = true }) }, P, TAG)
      if W ~= nil then
        verdict(TAG, "LM8a", counts(W) .. " (need none: a routing unit never counts)", #W.ground_fires == 0 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
      b = 22460
      W = world("LM9. the chosen unit drifts past the bound before the cast",
        { arkhan(b, false), ally(b + 1, nil, true, nil, { dist_seq = { 60, 190 } }), ally(b + 2, 70, true, { [b + 1] = 10 }) }, P, TAG)
      if W ~= nil then
        verdict(TAG, "LM9a", counts(W) .. " (need none: the re-check holds the cast)", #W.ground_fires == 0 and #W.fires == 0)
        if TAG == "[live] " then
          verdict(TAG, "LM9b", "and says so [live log]", count_log(W, "the_liber_mortis SKIPPED: the chosen ALLY lapsed before the cast") >= 1)
        end
        tally(W)
      else
        done(false)
      end
      b = 22480
      W = world("LM10. nobody clicks: the entry starts armed",
        { arkhan(b, false), ally(b + 1, 60, true, { [b + 2] = 10 }), ally(b + 2, 70, true, { [b + 1] = 10 }) }, P, TAG, nil, true)
      if W ~= nil then
        verdict(TAG, "LM10a", counts(W) .. " (need ONE ground cast without a click)", #W.ground_fires == 1 and #W.fires == 0)
        tally(W)
      else
        done(false)
      end
    end
  end
  check("HARNESS 219: every world behaved - " .. n_ok .. "/" .. n_all, n_ok == n_all)
  print("== HARNESS 219 done: " .. (checks - pre219) .. " checks in this section ==")
end
