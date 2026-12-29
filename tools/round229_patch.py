#!/usr/bin/env python3
"""Round 229: no doubled support casts. An ability ordered at one of our own units skips a unit that already carries its
effect or that another hero has just been ordered to cast it on, and takes the next one. Both copies, the same text.
The live copy also gets a read-only healing-limit probe (HEAL and EFFECT log lines, cut from the release).
Always patches from the pre-round backups in docs/backups/round229."""
import os
import shutil

ROOT = r"C:\Users\vlady\Desktop\WH3_mod"
LIVE = ROOT + r"\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = ROOT + r"\docs\WH3_auto_ability_annotated.lua"
BAK = ROOT + r"\docs\backups\round229"

BLOCK = '''-- ============================================================================
-- ROUND 229 - NO DOUBLED SUPPORT CAST (user 2026-12-30: "It would be a good improvement. Build it."). Field: in one
-- battle eight heroes cast Cold-Blooded on the same unit within a second and the game kept ONE effect.
--   FOURTH.ally_free(u)   may the CURRENT entry be cast on this unit of ours? No, while the unit carries an effect of
--                         one of the entry's keys (the game's own effect list), and no, for ALLY_GIVEN_S counted
--                         seconds (and the entry's wind-up) after another cast of the same entry was ordered at it.
-- Every picker that chooses one of our units asks it, so the next best unit is taken, or nothing is cast.
-- An unreadable effect list proves nothing: only the mod's own orders count then.
-- ============================================================================
FOURTH.ALLY_GIVEN_S = 5
FOURTH.EFFECT_KEYS_EXPR = 'ActiveEffectList(true).JoinString(AbilityContext.RecordKey, ";")'
FOURTH.ally_given = {}      -- unit id -> { marker -> the poll until which our last order on it counts }
FOURTH.effect_cache = {}    -- unit id -> { tick, set of ability keys whose effect is on the unit }
function FOURTH.effects_on(id)
	local c = FOURTH.effect_cache[id]
	if c ~= nil and c.tick == tick_count then return c.set end
	local set = nil
	local text = FOURTH.live_read(tonumber(id) or id, FOURTH.EFFECT_KEYS_EXPR)
	if type(text) == "string" then
		set = {}
		for k in string.gmatch(text, "[^;]+") do set[k] = true end
	end
	FOURTH.effect_cache[id] = { tick = tick_count, set = set }
	return set
end
function FOURTH.ally_free(u)
	local mk, keys = FOURTH.eg_marker, FOURTH.rc_self_keys
	if mk == nil or keys == nil then return true end
	local id = nil
	pcall(function() id = tostring(u:unique_ui_id()) end)
	if id == nil then return true end
	local given = FOURTH.ally_given[id]
	if given ~= nil and given[mk] ~= nil and tick_count < given[mk] then return false end
	local on = FOURTH.effects_on(id)
	if on ~= nil then
		for i = 1, #keys do
			if on[keys[i]] then return false end
		end
	end
	return true
end
-- an order of <ability> was accepted on this unit of ours
function FOURTH.note_given(u, ability)
	local id = nil
	pcall(function() id = tostring(u:unique_ui_id()) end)
	if id == nil then return end
	if FOURTH.ally_given[id] == nil then FOURTH.ally_given[id] = {} end
	FOURTH.ally_given[id][ability.marker] = tick_count
		+ math.floor((FOURTH.ALLY_GIVEN_S + (ability.wind_up_s or 0)) * 1000 / POLL_MS + 0.5)
end

'''
GATE = ("-- ============================================================================\n"
        "-- ROUND 220 - NO EVALUATOR CALL WHILE THE CAST CANNOT GO OUT")
OTHER = "\t\t\tif tostring(other:unique_ui_id()) ~= self_id and not unit_is_routing(other) then\n"
R = "   -- ROUND 229"

# (old, new, how often it stands in the file)
EDITS = [
    (GATE, BLOCK + GATE, 1),
    # the shared ally picker
    ("\t\t\t\t\tand FOURTH.ab_filter_ok(other) then\n",
     "\t\t\t\t\tand FOURTH.ab_filter_ok(other) and FOURTH.ally_free(other) then" + R + "\n", 1),
    # the wavering ally (Cold-Blooded, Crown of Command ...)
    ("and FOURTH.wavering(other) == true and FOURTH.ab_atarget_ok(other) then   -- ROUND 180\n",
     "and FOURTH.wavering(other) == true and FOURTH.ab_atarget_ok(other)   -- ROUND 180\n"
     "\t\t\t\t\tand FOURTH.ally_free(other) then" + R + "\n", 1),
    # the two healing pickers: the caster, then the others
    ("\tif type(self_hp) == \"number\" and self_hp <= 75 then\n",
     "\tif type(self_hp) == \"number\" and self_hp <= 75 and FOURTH.ally_free(unit) then" + R + "\n", 1),
    ("\tif type(self_hp) == \"number\" and self_hp <= 75 and test(unit) then\n",
     "\tif type(self_hp) == \"number\" and self_hp <= 75 and test(unit) and FOURTH.ally_free(unit) then" + R + "\n", 1),
    (OTHER + "\t\t\t\tlocal hp = FOURTH.health_pct(other)\n\t\t\t\tif type(hp) == \"number\" and hp <= 75 then\n",
     OTHER + "\t\t\t\tlocal hp = FOURTH.health_pct(other)\n\t\t\t\tif type(hp) == \"number\" and hp <= 75 and FOURTH.ally_free(other) then" + R + "\n", 1),
    ("\t\t\t\tif type(hp) == \"number\" and hp <= 75 and test(other) then\n",
     "\t\t\t\tif type(hp) == \"number\" and hp <= 75 and test(other) and FOURTH.ally_free(other) then" + R + "\n", 1),
    # Blood Sacrifice
    ("\t\t\t\t\tif type(hp) == \"number\" and hp <= 75 then\n\t\t\t\t\t\tlocal gap = FOURTH.bs_ally_gap(unit, other)\n",
     "\t\t\t\t\tif type(hp) == \"number\" and hp <= 75 and FOURTH.ally_free(other) then" + R + "\n\t\t\t\t\t\tlocal gap = FOURTH.bs_ally_gap(unit, other)\n", 1),
    # the caster's own arm of the self-or-ally entries
    ("\tif FOURTH.unit_charging(unit) then return \"the caster is charging, cast on self\" end\n",
     "\tif FOURTH.unit_charging(unit) and FOURTH.ally_free(unit) then return \"the caster is charging, cast on self\" end" + R + "\n", 1),
    ("\tif ok and m == true then return \"the caster is in melee, cast on self\" end\n",
     "\tif ok and m == true and FOURTH.ally_free(unit) then return \"the caster is in melee, cast on self\" end" + R + "\n", 1),
    ("\tif not FOURTH.ab_no_self and (FOURTH.in_melee_now(unit) or FOURTH.under_fire(unit)) then   -- ROUND 198\n",
     "\tif not FOURTH.ab_no_self and FOURTH.ally_free(unit) and (FOURTH.in_melee_now(unit) or FOURTH.under_fire(unit)) then   -- ROUND 198, 229\n", 1),
    # the accepted order
    ("\t\t\t\t\tFOURTH.live_note(ui_id, ability)   -- ROUND 226: until the game shows that it took\n",
     "\t\t\t\t\tFOURTH.live_note(ui_id, ability)   -- ROUND 226: until the game shows that it took\n"
     "\t\t\t\t\tFOURTH.note_given(given_to, ability)   -- ROUND 229: no second hero casts it on the same unit\n", 1),
]
LIVE_ONLY = [
    ("\tif ok and m == true and not FOURTH.ab_no_self then return \"the caster is in melee, cast on self\" end   -- ROUND 198\n",
     "\tif ok and m == true and not FOURTH.ab_no_self and FOURTH.ally_free(unit) then return \"the caster is in melee, cast on self\" end   -- ROUND 198, 229\n", 1),
    ("\tif r ~= nil then return r .. \", cast on self\" end\n\tif FOURTH.shooting_past_cast_point(unit) then\n",
     "\tif r ~= nil and FOURTH.ally_free(unit) then return r .. \", cast on self\" end" + R + "\n\tif FOURTH.shooting_past_cast_point(unit) then\n", 1),
    ("\tif FOURTH.shooting_past_cast_point(unit) then\n\t\treturn \"the caster is shooting past its cast point, cast on self\"\n",
     "\tif FOURTH.shooting_past_cast_point(unit) and FOURTH.ally_free(unit) then" + R + "\n\t\treturn \"the caster is shooting past its cast point, cast on self\"\n", 2),
    ("\t\t\t\tlocal outcome = attempt_activation(script_unit, unit, ready_key, reason,\n",
     "\t\t\t\tlocal given_to = FOURTH.cast_target or FOURTH.ah_chosen or unit" + R + "\n"
     "\t\t\t\tlocal outcome = attempt_activation(script_unit, unit, ready_key, reason,\n", 1),
    ("\tif n >= 1 then return string.format(\"%d of the caster's abilities recharging, cast on self\", n) end\n",
     "\tif n >= 1 and FOURTH.ally_free(unit) then return string.format(\"%d of the caster's abilities recharging, cast on self\", n) end" + R + "\n", 1),
]
ANN_ONLY = [   # the reading copy answers true / false and words these lines its own way
    ("\tif ok and m == true and not FOURTH.ab_no_self then return true end   -- ROUND 198\n",
     "\tif ok and m == true and not FOURTH.ab_no_self and FOURTH.ally_free(unit) then return true end   -- ROUND 198, 229\n", 1),
    ("\tif FOURTH.evaluate_in_melee_self(unit, routing) then return true end\n\tif FOURTH.shooting_past_cast_point(unit) then return true end\n",
     "\tif FOURTH.evaluate_in_melee_self(unit, routing) and FOURTH.ally_free(unit) then return true end" + R + "\n\tif FOURTH.shooting_past_cast_point(unit) then return true end\n", 1),
    ("\tif FOURTH.shooting_past_cast_point(unit) then return true end\n",
     "\tif FOURTH.shooting_past_cast_point(unit) and FOURTH.ally_free(unit) then return true end" + R + "\n", 2),
    ("\tif FOURTH.recharging_count(unit) >= 1 then return true end\n",
     "\tif FOURTH.recharging_count(unit) >= 1 and FOURTH.ally_free(unit) then return true end" + R + "\n", 1),
    ("\t\t\t\tlocal outcome = attempt_activation(script_unit, unit, ready_key, FOURTH.cast_target)\n",
     "\t\t\t\tlocal given_to = FOURTH.cast_target or FOURTH.ah_chosen or unit" + R + "\n"
     "\t\t\t\tlocal outcome = attempt_activation(script_unit, unit, ready_key, FOURTH.cast_target)\n", 1),
]
# the live copy only: the healing limit and the effects' ability keys, read-only, one line per change
PROBE = [
    ("function FOURTH.ctx_live(id, side, t)\n",
     '''-- ROUND 229 (user 2026-12-30: "We should test if this is possible"): how much health a unit can still regain
function FOURTH.ctx_heal(id, side, t)
	local s = "hp=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "HealthPercent"))
		.. " value=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "HealthValue"))
		.. " max=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "HealthMax"))
		.. " can_replenish=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "MaxHealthPercentCanReplenish"))
		.. " rate=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "HealthReplenishRateBase"))
		.. " power=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "HealingPower"))
		.. " men=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, "NumEntities")) .. "/"
		.. FOURTH.ctx_text(FOURTH.ctx_get(id, "NumEntitiesInitial"))
	local fx = FOURTH.ctx_text(FOURTH.ctx_get(id, FOURTH.EFFECT_KEYS_EXPR))
	FOURTH.ctx.heal = FOURTH.ctx.heal or {}
	if FOURTH.ctx.heal[id] ~= s then
		FOURTH.ctx.heal[id] = s
		log("CTX_HEAL t=" .. t .. " side=" .. side .. " id=" .. tostring(id) .. " " .. s)
	end
	if FOURTH.ctx.heal["fx" .. tostring(id)] ~= fx then
		FOURTH.ctx.heal["fx" .. tostring(id)] = fx
		log("CTX_FX t=" .. t .. " side=" .. side .. " id=" .. tostring(id) .. " " .. fx)
	end
end
function FOURTH.ctx_live(id, side, t)
''', 1),
    ("\t\t\t\tFOURTH.ctx_live(id, e.side, t)\n",
     "\t\t\t\tFOURTH.ctx_live(id, e.side, t)\n\t\t\t\tFOURTH.ctx_heal(id, e.side, t)\n", 1),
]


def main():
    os.makedirs(BAK, exist_ok=True)
    for path, name in ((LIVE, "pre229_live.lua"), (ANN, "pre229_ann.lua")):
        bak = os.path.join(BAK, name)
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
        src = open(bak, encoding="utf-8", newline="").read()
        assert "\r\n" not in src
        bad = 0
        for old, new, n in EDITS + (LIVE_ONLY + PROBE if "live" in name else ANN_ONLY):
            if src.count(old) != n:
                print("COUNT", name, src.count(old), "want", n, repr(old[:110]))
                bad += 1
                continue
            src = src.replace(old, new)
        assert not bad
        open(path, "w", encoding="utf-8", newline="").write(src)
        print("patched", path)


if __name__ == "__main__":
    main()
