-- ============================================================================
-- ROUND 226 - THE GAME'S OWN ANSWER INSTEAD OF A TIMER AND A TABLE (user 2026-12-24: "identify all the units stats in
-- real time during the battle instead of reading from a table. Additionally, to identify if an ability is ready,
-- instead of what we are doing right now with the timer"). Proven in a battle in round 225
-- (docs/WH3_round225_live_reads.md): the interface objects answer for every unit, selected or not.
--   FOURTH.live_abilities(id)  every ability of a unit in ONE read, once per poll: uses left (-1 = no limit), seconds
--                              of recharge left, may it be cast now, is its effect running, seconds of wind-up left.
--   FOURTH.live_lock(id, ab)   true  = the game says no (recharging, effect running, no use left, winding up), or our
--                                      own order has not started yet
--                              false = ready: the counted recharge (the charge hold) is dropped
--                              nil   = no answer: the counted timers decide, as before this round
--     After an accepted order the game answers "ready" until the wind-up begins (seen: 2.25 counted seconds) and again
--     for a moment between the wind-up and the recharge. So "ready" is believed only once the cast was seen to take
--     (locked, or a use gone), or after LIVE_SETTLE_S with no sign of it (the engine swallowed the order), or
--     LIVE_AFTER_WIND_S after the last sight of the wind-up.
--     A "no" WITHOUT a reason we can see is not believed: it answers nil and the old checks decide.
--   FOURTH.live_def(e)         { armour, hit points per living soldier, hit points of the whole unit } now, read again
--                              every LIVE_DEF_EVERY polls. FOURTH.def_of(e, tab) = live, else the generated table's row.
-- Every read is pcall'd and FAILS BACK to the timers and the tables.
-- ============================================================================
FOURTH.LIVE_SETTLE_S = 5        -- counted seconds an accepted order may show no sign before it may be ordered again
FOURTH.LIVE_AFTER_WIND_S = 2    -- counted seconds after the wind-up was last seen running
FOURTH.LIVE_DEF_EVERY = 4       -- polls between two reads of one unit's armour and health
FOURTH.LIVE_ABILITY_EXPR = 'BattleAbilityList.JoinString(SetupAbilityContext.RecordKey + "=" + RemainingUses + "/"'
	.. ' + RechargeTimeRemainingSecs + "/" + CanCurrentlyPerform + "/" + IsActive + "/" + WindUpTimeRemainingSecs, ";")'
FOURTH.LIVE_ARMOUR_EXPR = 'UnitDetailsContext.StatContextFromKey("stat_armour").Value'
FOURTH.live_cache = {}          -- unit id -> { tick, abilities }
FOURTH.live_cast = {}           -- unit id -> { marker -> { at = poll, uses, wound } } for an accepted order
FOURTH.live_defs = {}           -- unit id -> { tick, def }
FOURTH.live_no_reason = {}      -- ability key -> true once the unexplained "no" was logged

function FOURTH.live_read(id, expr)
	local ok, v = pcall(function() return common.get_context_value("CcoBattleUnit", id, expr) end)
	if ok then return v end
	return nil
end

function FOURTH.live_abilities(ui_id)
	local slot = tostring(ui_id)
	local c = FOURTH.live_cache[slot]
	if c ~= nil and c.tick == tick_count then return c.map end
	local map = nil
	local text = FOURTH.live_read(tonumber(ui_id) or ui_id, FOURTH.LIVE_ABILITY_EXPR)
	if type(text) == "string" then
		for k, u, r, c2, a, w in string.gmatch(text,
			"([^;=]+)=([%-%d%.]+)/([%-%d%.]+)/(%a+)/(%a+)/([%-%d%.]+)") do
			local uses, rech, wind = tonumber(u), tonumber(r), tonumber(w)
			if uses ~= nil and rech ~= nil and wind ~= nil then
				map = map or {}
				map[k] = { uses = uses, recharge = rech, can = (c2 == "true"), active = (a == "true"), wind = wind }
			end
		end
	end
	FOURTH.live_cache[slot] = { tick = tick_count, map = map }
	return map
end

-- the entry's own row: one that can be cast before one that cannot (an entry may list several keys)
function FOURTH.live_state(ui_id, ability)
	local map = FOURTH.live_abilities(ui_id)
	if map == nil then return nil end
	local s, key = nil, nil
	for _, k in ipairs(ability.keys) do
		local r = map[k]
		if r ~= nil and (s == nil or (r.can and not s.can)) then s, key = r, k end
	end
	return s, key
end

-- an order of ours was accepted: remember it until the game shows that it took
function FOURTH.live_note(ui_id, ability)
	local s = FOURTH.live_state(ui_id, ability)
	if s == nil then return end
	local slot = tostring(ui_id)
	if FOURTH.live_cast[slot] == nil then FOURTH.live_cast[slot] = {} end
	FOURTH.live_cast[slot][ability.marker] = { at = tick_count, uses = s.uses, wound = false }
end

function FOURTH.live_lock(ui_id, ability)
	local s, key = FOURTH.live_state(ui_id, ability)
	if s == nil then return nil end
	local mk = ability.marker
	local mine = FOURTH.live_cast[tostring(ui_id)]
	local rec = (mine ~= nil and mine[mk]) or nil
	if s.wind > 0 then
		if rec ~= nil then rec.at, rec.wound = tick_count, true end
		return true
	end
	if not s.can then
		if s.recharge > 0 or s.active or s.uses == 0 then
			if rec ~= nil then mine[mk] = nil end   -- the order took
			return true
		end
		if FOURTH.live_no_reason[key] == nil then
			FOURTH.live_no_reason[key] = true
			log("LIVE: the game says " .. tostring(key) .. " on unit " .. tostring(ui_id)
				.. " cannot be cast, with no recharge, no effect and uses left: the old checks decide")
		end
		return nil
	end
	if rec ~= nil then
		local took = (not rec.wound and ability.wind_up_s == nil and rec.uses >= 0 and s.uses < rec.uses)
		if not took then
			local settle = rec.wound and FOURTH.LIVE_AFTER_WIND_S
				or math.max(FOURTH.LIVE_SETTLE_S, (ability.wind_up_s or 0) + IN_FLIGHT_SETTLE_SECONDS)
			if (tick_count - rec.at) < (settle * 1000) / POLL_MS then return true end
		end
		mine[mk] = nil
	end
	local cu = charge_gate.until_tick[ui_id]
	if ability.charge_s ~= nil and cu ~= nil and cu[mk] ~= nil then
		if tick_count < cu[mk] then
			log("LIVE: " .. tostring(mk) .. " on unit " .. tostring(ui_id) .. " is ready, the counted timer would hold it "
				.. string.format("%.1f", (cu[mk] - tick_count) * POLL_MS / 1000) .. "s longer")
		end
		cu[mk] = nil
	end
	return false
end

-- how many of a unit's abilities (the keys the mod knows, <skip> excluded) are recharging now; nil = no answer
function FOURTH.live_recharging(ui_id, skip)
	local map = FOURTH.live_abilities(ui_id)
	if map == nil then return nil end
	local n = 0
	for k, r in pairs(map) do
		if r.recharge > 0 and ALL_ABILITY_KEYS_SET[k] and not skip[k] then n = n + 1 end
	end
	return n
end

function FOURTH.live_def(e)
	if e.unit == nil or e.men == nil or e.men <= 0 then return nil end
	local slot = e.id
	if slot == nil then pcall(function() slot = tostring(e.unit:unique_ui_id()) end) end
	if slot == nil then return nil end
	local id = tonumber(slot) or slot
	local c = FOURTH.live_defs[slot]
	if c ~= nil and tick_count >= c.tick and (tick_count - c.tick) < FOURTH.LIVE_DEF_EVERY then return c.def end
	local a = tonumber(FOURTH.live_read(id, FOURTH.LIVE_ARMOUR_EXPR) or nil)
	local hp = a and tonumber(FOURTH.live_read(id, "HealthValue") or nil)
	local def = nil
	if a ~= nil and a >= 0 and hp ~= nil and hp > 0 then def = { a, hp / e.men, hp } end
	FOURTH.live_defs[slot] = { tick = tick_count, def = def }
	return def
end

function FOURTH.def_of(e, tab)
	local d = FOURTH.live_def(e)
	if d ~= nil then return d end
	return e.t and tab[e.t]
end

