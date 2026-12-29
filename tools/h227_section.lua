function run_h227()
  local L227 = os.getenv("H227_LIVE") or LIVE
  local A227 = os.getenv("H227_ANN") or ANN
  local RED = (os.getenv("H227_LIVE") ~= nil) or (os.getenv("H227_ANN") ~= nil)
  local CROWN = "wh_main_item_abilities_crown_of_command"
  local HERBS = "wh2_dlc16_spell_bound_earth_blood"
  local HERO = "wh2_dlc13_emp_cha_huntsmen_general_0"
  local INF = "wh_main_emp_inf_swordsmen"
  local FX = "ActiveEffectList(true).JoinString("
  print("== HARNESS 227 - section 0zz76: no doubled support cast (round 229) ==")

  -- casters: how many heroes own <key>. allies: { uid offset, fields }. fx[offset] = the effect keys the game lists on
  -- that unit (nil: the game answers nothing).
  local function world(f, base, wname, key, marker, casters, allies, fx, casterdef)
    local units, cards = {}, {}
    for i = 1, casters do
      local d = { name = HERO, uid = base + i, owns = { key }, melee = false, dist = 300, hp_frac = 1.0 }
      for k, v in pairs(casterdef or {}) do d[k] = v end
      units[#units + 1] = d
    end
    for _, a in ipairs(allies) do
      local d = { name = INF, uid = base + a[1], owns = {}, melee = false, dist = 300, hp_frac = 1.0 }
      for k, v in pairs(a[2]) do d[k] = v end
      units[#units + 1] = d
    end
    for _, d in ipairs(units) do cards[#cards + 1] = { id = tostring(d.uid), state = "active", vis = true } end
    local W = make_world({ can_perform = true, units = units, enemies = {}, cards = cards, bar = { { id = "b1", key = key } } })
    W.defaults_on = false
    print("== " .. f.tag .. wname .. " ==")
    local ok = pcall(load_world, W, f.path)
    check(f.tag .. wname .. ": the file loads", ok)
    if not ok then return nil end
    local plain = W.common.get_context_value
    W.common.get_context_value = function(t, id, field)
      if type(field) == "string" and field:sub(1, #FX) == FX then return fx[tonumber(id) - base] end
      return plain(t, id, field)
    end
    deploy_phases(W); ui(W)
    for i = 1, casters do
      sel_event(W, base + i, true); ui(W); ui(W)
      click(W, "zz_auto_badge_" .. marker); ui(W)
      sel_event(W, base + i, false); ui(W)
    end
    W.conflict = true
    return W
  end
  -- "caster>target caster>target", as offsets, for the orders of <key> so far
  local function orders(W, key, base)
    local t = {}
    for _, x in ipairs(W.fires) do
      if x.key == key then
        local to = nil
        pcall(function() to = x.target:unique_ui_id() end)
        t[#t + 1] = (x.uid - base) .. ">" .. (to and (tonumber(to) - base) or "?")
      end
    end
    return table.concat(t, " ")
  end

  for fi, f in ipairs({ { path = A227, tag = "[annotated] " }, { path = L227, tag = "[live] " } }) do
    local TAG, base = f.tag, 23700 + fi * 200
    local WAV1, WAV2 = { 11, { wavering = true, dist = 20 } }, { 12, { wavering = true, dist = 40 } }
    local function is(id, W, key, b, want, redwant)
      local got = orders(W, key, b)
      check(TAG .. id .. (RED and "-RED" or "") .. ": orders '" .. got .. "'", got == (RED and redwant or want))
      check(TAG .. id .. ": no UI error", W.ui_failures == 0)
      tally(W)
    end

    -- the field case: several heroes, one closest wavering unit
    local W = world(f, base, "SC1. three heroes, two wavering units", CROWN, "crown_of_command", 3, { WAV1, WAV2 }, {})
    if W ~= nil then polln(W, 5); is("SC1", W, CROWN, base, "1>11 2>12", "1>11 2>11 3>11") end

    W = world(f, base + 20, "SC2. the closest one already carries the effect", CROWN, "crown_of_command", 1, { WAV1, WAV2 },
      { [11] = "wh_other;" .. CROWN })
    if W ~= nil then polln(W, 5); is("SC2", W, CROWN, base + 20, "1>12", "1>11") end

    W = world(f, base + 40, "SC3. the only one carries it: wait", CROWN, "crown_of_command", 1, { WAV1 }, { [11] = CROWN })
    if W ~= nil then polln(W, 5); is("SC3", W, CROWN, base + 40, "", "1>11") end

    W = world(f, base + 60, "SC4. another ability's effect does not count", CROWN, "crown_of_command", 1, { WAV1 }, { [11] = "wh_other" })
    if W ~= nil then polln(W, 5); is("SC4", W, CROWN, base + 60, "1>11", "1>11") end

    -- the heals: the most wounded unit first, the second hero takes the next one, the third the caster's own wound
    W = world(f, base + 80, "SC5. two healers, two wounded units", HERBS, "earth_blood", 2,
      { { 11, { hp_frac = 0.3, dist = 20 } }, { 12, { hp_frac = 0.5, dist = 20 } } }, {})
    if W ~= nil then polln(W, 5); is("SC5", W, HERBS, base + 80, "1>11 2>12", "1>11 2>11") end

    W = world(f, base + 100, "SC6. a wounded hero under another hero's heal", HERBS, "earth_blood", 1,
      { { 12, { hp_frac = 0.5, dist = 20 } } }, { [1] = HERBS }, { hp_frac = 0.3 })
    if W ~= nil then polln(W, 5); is("SC6", W, HERBS, base + 100, "1>12", "1>1") end

    if not RED then
      -- the memory of an order ends: after ALLY_GIVEN_S (20 polls) the unit may be helped again
      W = world(f, base + 120, "SC7. the same unit again later", CROWN, "crown_of_command", 2, { WAV1 }, {})
      if W ~= nil then
        polln(W, 18)
        check(TAG .. "SC7a: one order in 18 polls ('" .. orders(W, CROWN, base + 120) .. "')", orders(W, CROWN, base + 120) == "1>11")
        polln(W, 8)
        local n = 0
        for _, x in ipairs(W.fires) do if x.key == CROWN then n = n + 1 end end
        check(TAG .. "SC7b: a second one after 20 polls (" .. n .. ")", n == 2)
        tally(W)
      end
    end
  end
end
