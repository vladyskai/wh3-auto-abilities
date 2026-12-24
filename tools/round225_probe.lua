-- ============================================================================
-- ROUND 225 - THE CONTEXT PROBE (read-only, test build only: it runs from the
-- map probe, which the release build removes). The game's own UI objects
-- (documentation/ui/documentation.html in data.pack) promise, per unit, the
-- current value of every card stat and, per ability, the seconds of recharge
-- left, the uses left and whether it can be cast now. This writes what they
-- answer in a real battle, for both sides, next to what the mod believes.
-- Nothing here casts, orders or changes anything.
--   CTX_EXPR  one test expression, its answer and its cost (once per battle)
--   CTX_STAT  a unit's stats as value/base, when one changed
--   CTX_ABIL  one ability of ours, when its state changed (and every 5 s
--             while it recharges)
--   CTX_LIVE  a unit's effects and flags, when one changed
--   CTX_COST  every 10 s: calls and milliseconds
-- ============================================================================
FOURTH.ctx = { stat = {}, abil = {}, live = {}, calls = 0, ms = 0, errors = 0, turn = 0 }
FOURTH.CTX_STATS = { "stat_melee_attack", "stat_melee_defence", "stat_armour", "stat_weapon_damage",
	"stat_charge_bonus", "stat_morale", "scalar_speed", "stat_ammo", "scalar_missile_range",
	"stat_missile_strength", "stat_health", "stat_mass", "stat_reloading" }
function FOURTH.ctx_get(id, expr)
	local c = FOURTH.ctx
	c.calls = c.calls + 1
	local ok, v = pcall(common.get_context_value, "CcoBattleUnit", id, expr)
	if not ok then
		c.errors = c.errors + 1
		c.err = tostring(v)
		return nil   -- one value only: tonumber() must never see the error text
	end
	c.err = nil
	return v
end
function FOURTH.ctx_text(v)
	if v == nil then return "-" end
	if type(v) == "number" then
		if v == math.floor(v) then return string.format("%d", v) end
		return string.format("%.2f", v)
	end
	return tostring(v)
end
-- the test expressions: each once, with its cost over 20 calls
function FOURTH.ctx_exprs(id, side)
	local L = "BattleAbilityList"
	local one = 'SetupAbilityContext.RecordKey + "=" + RemainingUses + "/" + RechargeTimeRemainingSecs + "/" + CanCurrentlyPerform'
	local list = { "UniqueUiId", "HealthPercent", "HealthValue", "FatigueState", "MoralePercent", "IsForceRampage",
		"IsOutOfControl", "IsFiringMissiles", "ReloadPercentMax", "PrimaryAmmoPercent", "DamageInflictedRecently",
		"ActiveEffectList(true).Size", "UnitDetailsContext.StatList.Size",
		'UnitDetailsContext.StatContextFromKey("stat_melee_attack").Value',
		'UnitDetailsContext.StatContextFromKey("stat_melee_attack").ValueBase',
		'UnitDetailsContext.StatContextFromKey("stat_melee_attack").DisplayedValue',
		'UnitDetailsContext.BaseStatValueFromKey("stat_melee_attack")',
		'UnitDetailsContext.StatList.JoinString(Key + "=" + Value, ";")',
		'UnitDetailsContext.StatList.JoinString(Key + "=" + Value + "/" + ValueBase, ";")',
		'JoinString(UnitDetailsContext.StatList, Key + "=" + Value, ";")',
		L .. ".Size", L .. ".At(0).SetupAbilityContext.RecordKey", L .. ".At(0).RechargeTimeRemainingSecs",
		L .. ".At(0).RemainingUses", L .. ".At(0).CanCurrentlyPerform", L .. ".At(0).CurrentState",
		L .. '.JoinString(SetupAbilityContext.RecordKey, ";")', L .. ".JoinString(" .. one .. ', ";")',
		"JoinString(" .. L .. ", " .. one .. ', ";")',
		L .. '.Filter(SetupAbilityContext.RecordKey == "x").Size',
		"AbilityList.Size", "CooldownPassiveAbilityList.Size" }
	for i = 1, #list do
		local v = FOURTH.ctx_get(id, list[i])
		local err = FOURTH.ctx.err
		local t0 = os.clock()
		if err == nil then for _ = 1, 20 do pcall(common.get_context_value, "CcoBattleUnit", id, list[i]) end end
		log(string.format("CTX_EXPR side=%s id=%s us=%.0f type=%s expr=%s => %s", side, tostring(id),
			(os.clock() - t0) * 50000, type(v), list[i], (err ~= nil) and ("ERROR " .. err) or FOURTH.ctx_text(v)))
	end
end
function FOURTH.ctx_stats(id, side, t)
	local parts = {}
	for i = 1, #FOURTH.CTX_STATS do
		local at = 'UnitDetailsContext.StatContextFromKey("' .. FOURTH.CTX_STATS[i] .. '")'
		local v = FOURTH.ctx_get(id, at .. ".Value")
		if v ~= nil then
			parts[#parts + 1] = FOURTH.CTX_STATS[i] .. "=" .. FOURTH.ctx_text(v) .. "/" .. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. ".ValueBase"))
		end
	end
	local s = table.concat(parts, " ")
	if FOURTH.ctx.stat[id] ~= s then
		FOURTH.ctx.stat[id] = s
		log("CTX_STAT t=" .. t .. " side=" .. side .. " id=" .. tostring(id) .. " " .. s)
	end
end
function FOURTH.ctx_abils(id, unit, side, t, now)
	local n = tonumber(FOURTH.ctx_get(id, "BattleAbilityList.Size"))
	if n == nil then return end
	for i = 0, n - 1 do
		local at = "BattleAbilityList.At(" .. i .. ")."
		local key = FOURTH.ctx_get(id, at .. "SetupAbilityContext.RecordKey")
		if key ~= nil and (side == "E" or ALL_ABILITY_KEYS_SET[key]) then
			local rech = tonumber(FOURTH.ctx_get(id, at .. "RechargeTimeRemainingSecs")) or -99
			local wind = tonumber(FOURTH.ctx_get(id, at .. "WindUpTimeRemainingSecs")) or -99
			local api = "-"
			if side == "P" then pcall(function() api = tostring(unit:can_perform_special_ability(key)) end) end
			local s = "uses=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. "RemainingUses"))
				.. " can=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. "CanCurrentlyPerform")) .. " api=" .. api
				.. " active=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. "IsActive"))
				.. " enabled=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. "IsRechargeEnabled"))
				.. " state=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. "CurrentState"))
				.. " winding=" .. tostring(wind > 0) .. " recharging=" .. tostring(rech > 0)
			local slot = tostring(id) .. " " .. key
			local old = FOURTH.ctx.abil[slot]
			if old == nil or old.s ~= s or (rech > 0 and now - old.at >= 5) then
				FOURTH.ctx.abil[slot] = { s = s, at = now }
				log("CTX_ABIL t=" .. t .. " side=" .. side .. " id=" .. tostring(id) .. " key=" .. key .. " recharge="
					.. string.format("%.2f", rech) .. " windup=" .. string.format("%.2f", wind) .. " left="
					.. FOURTH.ctx_text(FOURTH.ctx_get(id, at .. "ActiveTimeRemainingSecs")) .. " " .. s)
			end
		end
	end
end
function FOURTH.ctx_live(id, side, t)
	local parts = {}
	local names = { "FatigueState", "MoraleState", "IsForceRampage", "IsOutOfControl", "IsFiringMissiles",
		"IsUnderMissileAttack", "IsInMelee", "IsWavering", "IsRouting", "IsTerrified", "IsVisible" }
	for i = 1, #names do parts[i] = names[i] .. "=" .. FOURTH.ctx_text(FOURTH.ctx_get(id, names[i])) end
	local fx = {}
	local n = tonumber(FOURTH.ctx_get(id, "ActiveEffectList(true).Size")) or 0
	for i = 0, math.min(n, 12) - 1 do
		fx[#fx + 1] = FOURTH.ctx_text(FOURTH.ctx_get(id, "ActiveEffectList(true).At(" .. i .. ").PhaseRecordContext.Key"))
	end
	local s = table.concat(parts, " ") .. " effects=" .. n .. ":" .. table.concat(fx, ",")
	if FOURTH.ctx.live[id] ~= s then
		FOURTH.ctx.live[id] = s
		log("CTX_LIVE t=" .. t .. " side=" .. side .. " id=" .. tostring(id) .. " " .. s)
	end
end
function FOURTH.ctx_units()
	local list = {}
	for i = 1, #(tracked_units or {}) do
		local u = tracked_units[i] and tracked_units[i].unit
		if u ~= nil then list[#list + 1] = { u = u, side = "P" } end
	end
	pcall(function()
		local coll = bm:get_scriptunits_for_main_enemy_army_to_local_player()
		for i = 1, coll:count() do list[#list + 1] = { u = coll:item(i).unit, side = "E" } end
	end)
	return list
end
-- one eighth of the units per poll: every unit once in 2 s
function FOURTH.ctx_probe(tick)
	if zz_badge_set == nil or ZZ_AUTO_TEST_NO_PERF == true then return end
	local c = FOURTH.ctx
	local now = tick * POLL_MS / 1000
	local t = string.format("%.2f", now)
	local t0 = os.clock()
	local list = FOURTH.ctx_units()
	if #list == 0 then return end
	if c.tested == nil then
		c.tested = true
		for _, side in ipairs({ "P", "E" }) do
			for i = 1, #list do
				if list[i].side == side then
					local id = list[i].u:unique_ui_id()
					if side == "E" or #(owned_abilities_by_unit[tostring(id)] or owned_abilities_by_unit[id] or {}) > 0 then
						FOURTH.ctx_exprs(id, side)
						break
					end
				end
			end
		end
	end
	c.turn = (c.turn + 1) % 8
	for i = 1, #list do
		local e = list[i]
		local ok, id = pcall(function() return e.u:unique_ui_id() end)
		if ok and id ~= nil then
			if e.side == "P" and (tick % 2) == 0 then FOURTH.ctx_abils(id, e.u, "P", t, now) end
			if (i % 8) == c.turn then
				FOURTH.ctx_stats(id, e.side, t)
				FOURTH.ctx_live(id, e.side, t)
				if e.side == "E" then FOURTH.ctx_abils(id, e.u, "E", t, now) end
			end
		end
	end
	c.ms = c.ms + (os.clock() - t0) * 1000
	if (tick % 40) == 0 then
		log(string.format("CTX_COST t=%s calls=%d ms=%.0f errors=%d units=%d", t, c.calls, c.ms, c.errors, #list))
		c.calls, c.ms = 0, 0
	end
end

