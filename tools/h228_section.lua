function run_h228()
  local L228 = os.getenv("H228_LIVE") or LIVE
  local A228 = os.getenv("H228_ANN") or ANN
  local RED = (os.getenv("H228_LIVE") ~= nil) or (os.getenv("H228_ANN") ~= nil)
  local HERBS = "wh2_dlc16_spell_bound_earth_blood"
  local SKALM = "wh2_main_item_abilities_skalm"
  local WINE = "wh2_dlc16_item_abilities_berry_wine"
  local STAR = "wh2_dlc10_item_abilities_star_of_avelorn"
  local HERO = "wh2_dlc13_emp_cha_huntsmen_general_0"
  local INF = "wh_main_emp_inf_swordsmen"
  print("== HARNESS 228 - section 0zz77: a pure heal skips a unit with no healing left (round 230) ==")

  -- one hero with <key>, allies { uid offset, fields }, cap[offset] = what the game answers for the highest health the
  -- unit can still be healed to (nil: no answer)
  local function world(f, base, wname, key, marker, casterdef, allies, cap)
    local units, cards = { { name = HERO, uid = base + 1, owns = { key }, melee = false, dist = 300, hp_frac = 1.0 } }, {}
    for k, v in pairs(casterdef) do units[1][k] = v end
    for _, a in ipairs(allies) do
      local d = { name = INF, uid = base + a[1], owns = {}, melee = false, dist = 20, hp_frac = 1.0 }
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
      if field == "MaxHealthPercentCanReplenish" then return cap[tonumber(id) - base] end
      return plain(t, id, field)
    end
    deploy_phases(W); ui(W)
    sel_event(W, base + 1, true); ui(W); ui(W)
    click(W, "zz_auto_badge_" .. marker); ui(W)
    sel_event(W, base + 1, false); ui(W)
    W.conflict = true
    return W
  end
  -- the targets of the orders of <key>, as offsets ("g" for a ground order, "s" for an order without a target)
  local function orders(W, key, base)
    local t = {}
    for _, x in ipairs(W.fires) do
      if x.key == key then
        local to = nil
        pcall(function() to = x.target:unique_ui_id() end)
        t[#t + 1] = to and tostring(tonumber(to) - base) or "s"
      end
    end
    for _, x in ipairs(W.ground_fires or {}) do if x.key == key then t[#t + 1] = "g" end end
    return table.concat(t, " ")
  end

  for fi, f in ipairs({ { path = A228, tag = "[annotated] " }, { path = L228, tag = "[live] " } }) do
    local TAG, base = f.tag, 24700 + fi * 400
    local H30, H50 = { 11, { hp_frac = 0.3 } }, { 12, { hp_frac = 0.5 } }
    local function is(id, W, key, b, want, redwant)
      if W == nil then return end
      polln(W, 5)
      local got = orders(W, key, b)
      check(TAG .. id .. (RED and "-RED" or "") .. ": orders '" .. got .. "'", got == (RED and redwant or want))
      check(TAG .. id .. ": no UI error", W.ui_failures == 0)
      tally(W)
    end
    is("HL1", world(f, base, "HL1. the worst wounded unit is used up", HERBS, "earth_blood", {}, { H30, H50 },
      { [1] = 1.75, [11] = 0.3, [12] = 1 }), HERBS, base, "12", "11")
    is("HL2", world(f, base + 20, "HL2. healing left: nothing changes", HERBS, "earth_blood", {}, { H30, H50 },
      { [1] = 1.75, [11] = 0.6, [12] = 1 }), HERBS, base + 20, "11", "11")
    is("HL3", world(f, base + 40, "HL3. half a percent left counts as used up, nobody else hurt", HERBS, "earth_blood", {}, { H30 },
      { [1] = 1.75, [11] = 0.305 }), HERBS, base + 40, "", "11")
    is("HL4", world(f, base + 60, "HL4. the game answers nothing: the heal goes out", HERBS, "earth_blood", {}, { H30 }, {}),
      HERBS, base + 60, "11", "11")
    is("HL5", world(f, base + 80, "HL5. two percent left is enough", HERBS, "earth_blood", {}, { H30 },
      { [1] = 1.75, [11] = 0.32 }), HERBS, base + 80, "11", "11")
    -- the self heals
    is("HL6", world(f, base + 100, "HL6. a used-up hero keeps its potion", SKALM, "skalm", { hp_frac = 0.4 }, {},
      { [1] = 0.4 }), SKALM, base + 100, "", "1")
    is("HL7", world(f, base + 120, "HL7. a hero with healing left drinks it", SKALM, "skalm", { hp_frac = 0.4 }, {},
      { [1] = 0.9 }), SKALM, base + 120, "1", "1")
    -- a heal that also restores vigour is not a pure heal
    is("HL8", world(f, base + 140, "HL8. Berry Wine still goes out for its vigour", WINE, "berry_wine", {}, { H30 },
      { [1] = 1.75, [11] = 0.3 }), WINE, base + 140, "11", "11")
    -- the healing area on the ground
    is("HL9", world(f, base + 160, "HL9. Star of Avelorn, the only wounded unit is used up", STAR, "star_of_avelorn", {}, { H30 },
      { [1] = 1.75, [11] = 0.3 }), STAR, base + 160, "", "g")
    is("HL10", world(f, base + 180, "HL10. Star of Avelorn, healing left", STAR, "star_of_avelorn", {}, { H30 },
      { [1] = 1.75, [11] = 0.9 }), STAR, base + 180, "g", "g")
  end
end
