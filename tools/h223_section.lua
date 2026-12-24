-- ============================================================================
-- HARNESS 223 (round 225): the read-only context probe of the test build.
--   CX1 the probe on: the stat, ability and cost lines are written, the casts are the same as without it
--   CX2 the probe off (every older world): no CTX line
--   CX3 the read raises: no line but the cost line, no error, the casts are the same
--   RED control: H223_LIVE on docs/backups/round225/pre225_live.lua (no CTX line anywhere).
-- ============================================================================
function run_h223()
  local L223 = os.getenv("H223_LIVE") or LIVE
  local RED = (os.getenv("H223_LIVE") ~= nil)
  local EW = "wh3_dlc25_unit_abilities_whirlwind_of_death_ror"
  local CASTER = "wh2_dlc13_emp_cha_huntsmen_general_0"
  print("== HARNESS 223 - section 0zz72: the round-225 context probe ==")
  local A = "BattleAbilityList.At(0)."
  local M = 'UnitDetailsContext.StatContextFromKey("stat_melee_attack")'
  local function mk(wname, uid, on, raise)
    local W = make_world({ can_perform = true, units = { { name = CASTER, uid = uid, owns = { EW }, melee = true, dist = 5,
      width = 2, men_alive = 1, unit_class = "com", hp_frac = 1.0 } }, enemies = {},
      cards = { { id = tostring(uid), state = "active", vis = true } }, bar = { { id = "b1", key = EW } } })
    W.defaults_on = true
    W.perf_on = on
    print("== [live] " .. wname .. " ==")
    W.bm.get_player_alliance = function() return "OUR_ALLIANCE" end
    local ok = pcall(load_world, W, L223)
    check("[live] " .. wname .. ": the file loads", ok)
    if not ok then return nil end
    local plain = W.common.get_context_value
    W.common.get_context_value = function(t, id, f)
      if raise and f ~= "HealthPercent" then error("mock: refused", 0) end
      if f == "BattleAbilityList.Size" then return 1 end
      if f == A .. "SetupAbilityContext.RecordKey" then return EW end
      if f == A .. "RechargeTimeRemainingSecs" then return 12.5 end
      if f == A .. "RemainingUses" then return 2 end
      if f == M .. ".Value" then return 41 end
      if f == M .. ".ValueBase" then return 43 end
      return plain(t, id, f)
    end
    deploy_phases(W)
    W.conflict = true
    polln(W, 41)
    local casts = 0
    for _, x in ipairs(W.fires) do if x.key == EW then casts = casts + 1 end end
    return { stat = count_log(W, "CTX_STAT "), pair = count_log(W, "stat_melee_attack=41/43"), abil = count_log(W, "CTX_ABIL "),
      rech = count_log(W, "recharge=12.50"), cost = count_log(W, "CTX_COST "), expr = count_log(W, "CTX_EXPR "),
      casts = casts, W = W }
  end
  local off = mk("CX2. the probe off (the default)", 22300, nil, false)
  local on = mk("CX1. the probe on, 41 polls", 22310, true, false)
  local bad = mk("CX3. the probe on, every read raises", 22320, true, true)
  local function text(r)
    return r.expr .. " EXPR, " .. r.stat .. " STAT, " .. r.abil .. " ABIL, " .. r.cost .. " COST, " .. r.casts .. " cast(s)"
  end
  check("[live] CX2: " .. text(off) .. " (no CTX line)", off.expr + off.stat + off.abil + off.cost == 0 and off.casts >= 1)
  if RED then
    check("[live] CX1-RED: " .. text(on) .. " (the pre-225 file writes none)", on.expr + on.stat + on.abil + on.cost == 0)
  else
    check("[live] CX1: " .. text(on) .. ", value/base " .. on.pair .. ", recharge " .. on.rech .. ", same casts",
      on.expr > 20 and on.pair >= 1 and on.rech >= 2 and on.cost >= 1 and on.casts == off.casts)
    check("[live] CX3: " .. text(bad) .. ", same casts", bad.abil == 0 and bad.cost >= 1 and bad.casts == off.casts)
  end
  tally(off.W); tally(on.W); tally(bad.W)
end
