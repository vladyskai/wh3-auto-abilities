-- ============================================================================
-- HARNESS 221 (round 223, tuning, UI only): the badge style. Letters stay the default. In the symbol style a badge
--   shows the game's green tick for A and the game's red cross for M (the game's text picture tag).
--   0zz70 the round-223 tokens in both files.
--   BS1 no style file: the badge reads M, one click makes it A (as before).
--   BS2 the style file says "symbols": the badge shows the cross, one click makes it the tick. The mod's own state is
--       unchanged: the ability fires after the click exactly as with letters. (RED: the letters M and A.)
--   BS3 the style file says "letters", or holds something else: letters.
--   BS4 the hook smart_ability_autocast_set_style(true) in a running battle: the badge is repainted as a symbol with
--       no click, and (false) repaints the letter. (RED: no hook.)
--   MC7 the MCT page: a section "Badges", a second option, a checkbox "Tick and cross" (one line, no tooltip, default
--       off). Its finalize listener writes "symbols" / "letters" into the style file and calls the battle hook. The
--       reset control is still the first option. (RED: the page has one option.)
--   MC8 the file the page writes is the file the battle script reads: ticked -> a battle shows symbols.
--   RED control: H221_LIVE / H221_ANN on docs/backups/round223/pre223_*.lua, H221_MCT on pre223_mct.lua.
-- ============================================================================
function run_h221()
  local L221 = os.getenv("H221_LIVE") or LIVE
  local A221 = os.getenv("H221_ANN") or ANN
  local MCT = os.getenv("H221_MCT") or "C:/Users/vlady/Desktop/WH3_mod/mod_source/script/mct/settings/smart_ability_autocast.lua"
  local RED221 = (os.getenv("H221_LIVE") ~= nil) or (os.getenv("H221_ANN") ~= nil) or (os.getenv("H221_MCT") ~= nil)
  local HOS = "wh_main_spell_bound_hammer_of_sigmar"
  local PRIEST = "wh_dlc04_emp_cha_warrior_priest_0"
  local SQ = "wh_dlc07_brt_inf_foot_squires_0"
  local BADGE = "zz_auto_badge_hos"
  local SFILE = "smart_ability_autocast_style.txt"
  local RFILE = "h221_remember_test.txt"
  local TICK = "[[img:ui/skins/default/icon_check_green_22px.png]][[/img]]"
  local CROSS = "[[img:ui/skins/default/icon_cross_red_22px.png]][[/img]]"
  local pre221 = checks
  local function cp(s, tok)
    local n, at = 0, 1
    while true do
      local i = raw_find(s, tok, at, true)
      if i == nil then return n end
      n = n + 1; at = i + #tok
    end
  end
  local function slurp(p)
    local fh = io.open(p, "r")
    if fh == nil then return nil end
    local t = fh:read("*a")
    fh:close()
    return t
  end
  local function put(p, text)
    os.remove(p)
    if text == nil then return end
    local fh = io.open(p, "w"); fh:write(text); fh:close()
  end
  print("== HARNESS 221 - section 0zz70: the round-223 tokens ==")
  for _, f in ipairs({ { name = "live", path = L221 }, { name = "ann", path = A221 } }) do
    local s = read_file(f.path)
    local got = cp(s, "\nFOURTH.STYLE_FILE = \"smart_ability_autocast_style.txt\"\n")
      + cp(s, "\tA = \"" .. TICK .. "\",\n") + cp(s, "\tM = \"" .. CROSS .. "\",\n")
      + cp(s, "\nfunction FOURTH.badge_text(letter)\n") + cp(s, "\nfunction FOURTH.load_style()\n")
      + cp(s, "\nfunction smart_ability_autocast_set_style(symbols)\n") + cp(s, "\nfunction zz_badge_style(a_text, m_text)\n")
      + cp(s, "\tlocal ok_text = pcall(function() state.badge:SetText(FOURTH.badge_text(letter)) end)\n")
    local old = cp(s, "\tlocal ok_text = pcall(function() state.badge:SetText(letter) end)\n")
    if RED221 then
      check("0zz70 " .. f.name .. " (RED): the pre-223 file has none of it and writes the bare letter", got == 0 and old == 1)
    else
      check("0zz70 " .. f.name .. ": the style file, the two icons, the text function, the load, the hook, the console "
        .. "command and the one letter write (" .. got .. " of 8), the bare letter write gone (" .. old .. ")", got == 8 and old == 0)
    end
  end
  local FILES = { { path = A221, tag = "[annotated] " }, { path = L221, tag = "[live] " } }
  local n_ok, n_all = 0, 0
  local function verdict(TAG, id, text, ok)
    check(TAG .. id .. (RED221 and "-RED" or "") .. ": " .. text, ok)
    n_all = n_all + 1
    if ok then n_ok = n_ok + 1 end
  end
  -- one battle: a Warrior Priest in melee who owns Hammer of Sigmar (on M by default in a world without defaults).
  -- Returns the badge text before the click, after the click, the casts after the click, and the world.
  local function battle(TAG, P, wname, style_text, after)
    put(SFILE, style_text)
    put(RFILE, nil)
    smart_ability_autocast_set_style = nil
    local units = { { name = PRIEST, uid = 2301, owns = { HOS }, melee = true, dist = 5 } }
    local W = make_world({ can_perform = true, units = units, enemies = { { name = SQ, uid = 2306, melee = true, dist = 5 } },
      cards = { { id = "2301", state = "active", vis = true } }, bar = { { id = "b1", key = HOS } } })
    W.defaults_on = false
    W.remember_on = true
    W.remember_file = RFILE
    print("== " .. TAG .. wname .. " ==")
    local ok = pcall(load_world, W, P)
    check(TAG .. wname .. ": the file loads", ok)
    if not ok then tally(W); return nil end
    deploy_phases(W); ui(W)
    sel_event(W, 2301, true); ui(W); ui(W)
    local before = badge_text(W, BADGE)
    local mid = nil
    if after ~= nil then mid = after(W) end
    click(W, BADGE); ui(W); ui(W)
    local clicked = badge_text(W, BADGE)
    sel_event(W, 2301, false); ui(W)
    W.conflict = true
    polln(W, 4)
    local n = 0
    for _, x in ipairs(W.fires) do if x.key == HOS then n = n + 1 end end
    tally(W)
    put(RFILE, nil)
    return before, clicked, n, mid
  end
  -- the MCT page under a mock MCT. Returns the record and the captured listeners by name.
  local saved_get_mct, saved_core, saved_find = get_mct, core, find_uicomponent
  local function page(with_action)
    local rec = { options = {}, sections = {}, listeners = {} }
    local mod = {}
    function mod:set_title(t) rec.title = t end
    function mod:set_description(t) rec.desc = t end
    function mod:add_new_section(key, text) rec.sections[#rec.sections + 1] = { key = key, text = text } end
    function mod:get_key() return "smart_ability_autocast" end
    local function new_opt(key, kind)
      local o = { key = key, kind = kind }
      function o:set_text(t) o.text = t end
      function o:set_tooltip_text(t) o.tip = t end
      function o:set_button_text(t) o.button = t end
      function o:set_default_value(v) o.default = v end
      function o:set_is_global(v) o.global = v end
      function o:set_finalized_setting(v) o.finalized = v end
      function o:get_key() return key end
      function o:get_uic_with_key() return nil end
      rec.options[#rec.options + 1] = o
      return o
    end
    if with_action then
      function mod:add_new_action(key, text, cb) local o = new_opt(key, "action"); o.text = text; o.cb = cb; return o end
    end
    function mod:add_new_option(key, kind) return new_opt(key, kind) end
    local m = {}
    function m:register_mod(key) rec.registered = key; return mod end
    rec.mod = mod
    get_mct = function() return m end
    core = { add_listener = function(self, name, ev, cond, cb, persist) rec.listeners[name] = { ev = ev, cond = cond, cb = cb } end }
    find_uicomponent = function() return false end
    local chunk = loadfile(MCT)
    rec.ok = (chunk ~= nil) and pcall(chunk) or false
    get_mct, core, find_uicomponent = saved_get_mct, saved_core, saved_find
    return rec
  end
  local function finalize(rec, value)
    local lis = rec.listeners["smart_ability_autocast_style"]
    local opt = nil
    for _, o in ipairs(rec.options) do if o.key == "badge_symbols" then opt = o end end
    if lis == nil or opt == nil then return false end
    local ctx = { mod = function() return rec.mod end, option = function() return opt end, setting = function() return value end }
    if lis.ev ~= "MctOptionSettingFinalized" or not lis.cond(ctx) then return false end
    lis.cb(ctx)
    return true
  end
  -- MC7: the page
  print("== HARNESS 221 - MC7: the MCT page ==")
  for _, with_action in ipairs({ true, false }) do
    local name = with_action and "MCT with the button type" or "an older MCT"
    put(SFILE, nil)
    local hook = {}
    smart_ability_autocast_set_style = function(v) hook[#hook + 1] = v end
    local rec = page(with_action)
    local o1, o2, sec = rec.options[1], rec.options[2], rec.sections[2]
    local on = finalize(rec, true)
    local t_on = slurp(SFILE)
    local off = finalize(rec, false)
    local t_off = slurp(SFILE)
    smart_ability_autocast_set_style = nil
    if RED221 then
      check("MC7-RED (" .. name .. "): the pre-223 page has one option and no style listener (" .. #rec.options .. ")",
        rec.ok and #rec.options == 1 and not on and t_on == nil)
    else
      check("MC7a (" .. name .. "): the reset control is still first, the second option is a checkbox '" .. tostring(o2 and o2.text)
        .. "' in the section '" .. tostring(sec and sec.text) .. "', one line, no tooltip, off by default",
        rec.ok and #rec.options == 2 and o1 ~= nil and o1.key == "reset_remembered" and o2 ~= nil and o2.key == "badge_symbols"
        and o2.kind == "checkbox" and o2.text == "Tick and cross" and #o2.text <= 15 and o2.tip == nil and o2.default == false
        and o2.global == true and sec ~= nil and sec.key == "look" and sec.text == "Badges")
      check("MC7b (" .. name .. "): ticking writes 'symbols' and tells the battle (true), unticking writes 'letters' and tells it (false)",
        on and off and t_on == "symbols\n" and t_off == "letters\n" and #hook == 2 and hook[1] == true and hook[2] == false)
      local lr = rec.listeners["smart_ability_autocast_reset"]
      check("MC7c (" .. name .. "): the reset control does not answer to the style option, nor the style listener to the reset",
        (with_action and lr == nil) or (not with_action and lr ~= nil and not lr.cond({ mod = function() return rec.mod end,
          option = function() return o2 end, setting = function() return true end })))
    end
  end
  for _, f in ipairs(FILES) do
    local TAG, P = f.tag, f.path
    -- BS1
    local b, c, n = battle(TAG, P, "BS1 no style file", nil)
    verdict(TAG, "BS1", "no style file: the badge reads '" .. tostring(b) .. "', after one click '" .. tostring(c) .. "', "
      .. tostring(n) .. " cast(s)", b == "M" and c == "A" and n ~= nil and n >= 1)
    -- BS2
    b, c, n = battle(TAG, P, "BS2 the style file says symbols", "symbols\n")
    if RED221 then
      verdict(TAG, "BS2", "the pre-223 file ignores the style file: '" .. tostring(b) .. "' then '" .. tostring(c) .. "'", b == "M" and c == "A")
    else
      verdict(TAG, "BS2", "symbols: the badge shows the red cross, after one click the green tick, and the ability fires as before ("
        .. tostring(n) .. " cast(s))", b == CROSS and c == TICK and n ~= nil and n >= 1)
    end
    -- BS3
    b, c = battle(TAG, P, "BS3a the style file says letters", "letters\n")
    local b2, c2 = battle(TAG, P, "BS3b the style file holds something else", "symbols please\nsymbols\n")
    local b3, c3 = battle(TAG, P, "BS3c the style file is empty", "")
    verdict(TAG, "BS3", "'letters', an unknown first line and an empty file all give letters (" .. tostring(b) .. tostring(c)
      .. " " .. tostring(b2) .. tostring(c2) .. " " .. tostring(b3) .. tostring(c3) .. ")",
      b == "M" and c == "A" and b2 == "M" and c2 == "A" and b3 == "M" and c3 == "A")
    -- BS4
    local hooked = nil
    local mid
    b, c, n, mid = battle(TAG, P, "BS4 the hook in a running battle", nil, function(W)
      hooked = type(smart_ability_autocast_set_style) == "function"
      if not hooked then return nil end
      smart_ability_autocast_set_style(true); ui(W); ui(W)
      local s1 = badge_text(W, BADGE)
      smart_ability_autocast_set_style(false); ui(W); ui(W)
      local s2 = badge_text(W, BADGE)
      smart_ability_autocast_set_style(true); ui(W); ui(W)
      return { s1, s2 }
    end)
    if RED221 then
      verdict(TAG, "BS4", "the pre-223 file has no hook (" .. tostring(hooked) .. ")", hooked == false)
    else
      verdict(TAG, "BS4", "the hook repaints with no click: '" .. tostring(b) .. "' -> cross -> '" .. tostring(mid and mid[2])
        .. "' -> cross, then the click gives the tick",
        b == "M" and mid ~= nil and mid[1] == CROSS and mid[2] == "M" and c == TICK)
    end
    -- MC8: the page's file is the battle's file
    if not RED221 then
      put(SFILE, nil)
      local rec = page(true)
      finalize(rec, true)
      local written = slurp(SFILE)
      b, c = battle(TAG, P, "MC8 the page ticked, then a battle", written)
      verdict(TAG, "MC8", "the page's file ('" .. tostring(written and string.sub(written, 1, 7)) .. "') gives a battle with symbols",
        written == "symbols\n" and b == CROSS and c == TICK)
    end
  end
  put(SFILE, nil)
  smart_ability_autocast_set_style = nil
  print("== HARNESS 221 done: " .. (checks - pre221) .. " checks in this section, worlds " .. n_ok .. " of " .. n_all .. " ==")
end

