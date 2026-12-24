-- ============================================================================
-- HARNESS 226 (round 228): the arm-everything button when the selection is cleared before any selection event.
--   AX1 the unit cards say "selected" (no event ever came): the button is shown. The cards then say "active": it is gone.
--       Selected again on the cards: it is back.
--   AX2 the cards answer an unknown state: the last selected unit still counts, as before round 228
--   RED control: H226_LIVE and H226_ANN on docs/backups/round228/pre228_*.lua.
-- ============================================================================
function run_h226()
  local L226 = os.getenv("H226_LIVE") or LIVE
  local A226 = os.getenv("H226_ANN") or ANN
  local RED = (os.getenv("H226_LIVE") ~= nil) or (os.getenv("H226_ANN") ~= nil)
  local BH = "wh2_main_item_abilities_book_of_hoeth"
  local CASTER = "wh2_dlc13_emp_cha_huntsmen_general_0"
  local ALL = "zz_auto_badge_all"
  print("== HARNESS 226 - section 0zz75: the arm-everything button after the selection is cleared ==")
  for fi, f in ipairs({ { path = A226, tag = "[annotated] " }, { path = L226, tag = "[live] " } }) do
    local TAG, a, b = f.tag, 23300 + fi * 100 + 1, 23300 + fi * 100 + 2
    local W = make_world({ can_perform = true, bar = {},
      units = { { name = CASTER, uid = a, owns = { BH }, melee = false, dist = 300 },
                { name = CASTER, uid = b, owns = { BH }, melee = false, dist = 300 } },
      cards = { { id = tostring(a), state = "selected", vis = true }, { id = tostring(b), state = "selected", vis = true } } })
    W.defaults_on = false
    print("== " .. TAG .. "AX1. cleared before any selection event ==")
    local ok = pcall(load_world, W, f.path)
    check(TAG .. "AX1: the file loads", ok)
    if ok then
      local function shown() local r = W.badge_records[ALL]; return r ~= nil and r.visible == true and not r.destroyed end
      local function settle() for _ = 1, 4 do polln(W, 1); for _ = 1, 5 do ui(W) end end end
      local function cards(st) for _, u in ipairs({ a, b }) do W.card_comps[tostring(u)].state = st end end
      deploy_phases(W); settle()
      check(TAG .. "AX1a: shown while the cards say selected", shown())
      cards("active"); settle()
      check(TAG .. "AX1b" .. (RED and "-RED: it stays on screen" or ": gone once the cards say active"), shown() == RED)
      if not RED then
        cards("selected"); settle()
        check(TAG .. "AX1c: back when they are selected again", shown())
        W.card_comps[tostring(a)].state = "?"; W.card_comps[tostring(b)].state = "?"; settle()
        check(TAG .. "AX2: an unreadable card proves nothing, the last selected unit still counts", shown())
      end
      check(TAG .. "AX1d: no UI error", W.ui_failures == 0)
      tally(W)
    end
  end
end
