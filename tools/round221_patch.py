#!/usr/bin/env python3
"""Round 221 (2026-11-28, sign-off): The Liber Mortis on NEW ally_ground_melee_best.

FIELD (the user's campaign battle on the Workshop build, no log): "I think this ability does not activate when it
should". The entry rode melee_unwavering: Arkhan himself in melee, cast at his own feet. The game's rows: +40%
physical resistance and +8 leadership for 15 s to our units within 35 m of the spot, the spot anywhere within 150 m
(target_ground true), 3 uses, 90 s recharge.

USER RULING 2026-11-28: "A, best melee spot" = the ground under our unit in melee (the caster included) within the
cast bound (150 m real: 130 m by the range rule) whose 24 m area (70% of 35 m) holds the most VALUE of our units in
melee, at least FOURTH.MELEE_SPOT_MIN_UNITS = 2 units in melee under it (the 2 is Claude's number, named to the
user). More units on a value tie, then the closer spot. Routing units never count.

The pre-cast re-check (ah_mode "melee_spot"): the chosen unit still alive, still in melee, still inside the cast bound.
The entry keeps its default (its old family started armed): start_armed with a ROUND 221 comment.
Backups: docs/backups/round221/pre221_{live,ann}.lua."""
import os
import shutil
import sys

LIVE = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_auto_ability_annotated.lua"
BK = r"C:\Users\vlady\Desktop\WH3_mod\docs\backups\round221"

FN = '''-- ============================================================================
-- ROUND 221 (user ruling 2026-11-28: "A, best melee spot") - THE LIBER MORTIS.
--   ally_ground_melee_best: the ground under our unit in melee (the caster included) inside the cast bound whose area
--   (70% of the effect range) holds the most VALUE of our units in melee, MELEE_SPOT_MIN_UNITS or more of them (the
--   chosen unit counts). More units on a value tie, then the closer spot. A routing unit never counts. The old rule
--   (melee_unwavering) fired only when the caster himself fought, at his own feet.
-- ============================================================================
FOURTH.MELEE_SPOT_MIN_UNITS = 2   -- Claude's number (told to the user 2026-11-28): never spend a use on a lone unit
function FOURTH.evaluate_ally_ground_melee_best(unit, routing)
	if routing then return nil end
	local reach, spot = FOURTH.ab_range_m, FOURTH.ah_range_m
	if reach == nil or spot == nil then return nil end
	local list = {}
	if FOURTH.ah_in_melee(unit) == true then list[#list + 1] = { u = unit, v = FOURTH.unit_value(unit), gap = 0, n = 1 } end
	local self_id = tostring(unit:unique_ui_id())
	for i = 1, #tracked_units do
		local other = tracked_units[i] and tracked_units[i].unit
		if other ~= nil and other ~= unit and other:number_of_men_alive() > 0
			and tostring(other:unique_ui_id()) ~= self_id and not unit_is_routing(other)
			and FOURTH.ah_in_melee(other) == true then
			local gap = FOURTH.ab_ally_gap(unit, other)
			if gap ~= nil then list[#list + 1] = { u = other, v = FOURTH.unit_value(other), gap = gap, n = 1 } end
		end
	end
	if #list < FOURTH.MELEE_SPOT_MIN_UNITS then return nil end
	for i = 1, #list do list[i].sum = list[i].v end
	for i = 1, #list do
		for j = i + 1, #list do
			local g = FOURTH.ab_ally_gap(list[i].u, list[j].u)
			if g ~= nil and g <= spot then
				list[i].n = list[i].n + 1
				list[i].sum = list[i].sum + list[j].v
				list[j].n = list[j].n + 1
				list[j].sum = list[j].sum + list[i].v
			end
		end
	end
	local best = nil
	for i = 1, #list do
		local c = list[i]
		if c.gap <= reach and c.n >= FOURTH.MELEE_SPOT_MIN_UNITS then
			if best == nil or c.sum > best.sum or (c.sum == best.sum and c.n > best.n)
				or (c.sum == best.sum and c.n == best.n and c.gap < best.gap) then
				best = c
			end
		end
	end
	if best == nil then return nil end
	FOURTH.ah_mode = "melee_spot"
	FOURTH.ah_chosen = best.u
	FOURTH.ah_ground = true
	FOURTH.ah_caster_su = FOURTH.ab_fresh_friend_su(unit)
	if best.u == unit then
		return string.format("melee spot: the caster in melee, %d of our units in melee within %dm (value %.0f) - cast at its feet",
			best.n, spot, best.sum)
	end
	FOURTH.ah_ally = best.u
	FOURTH.ah_ally_su = FOURTH.ab_fresh_friend_su(best.u)
	return string.format("melee spot: an ally in melee, %d of our units in melee within %dm (value %.0f), distance %.1f of %dm - cast under the ally",
		best.n, spot, best.sum, best.gap, reach)
end

'''

BOTH = [
    ("entry",
     '\t{ marker = "the_liber_mortis", name = "The Liber Mortis", trigger = "melee_unwavering",\n'
     '\t\tbadge = "zz_auto_badge_the_liber_mortis",\n'
     '\t\tkeys = { "wh2_dlc09_lord_abilities_the_liber_mortis" },\n'
     '\t\tox = 0, oy = 0 },\n',
     '\t-- ROUND 221 (user ruling 2026-11-28: "A, best melee spot"): ally_ground_melee_best\n'
     '\t{ marker = "the_liber_mortis", name = "The Liber Mortis", trigger = "ally_ground_melee_best",\n'
     '\t\tbadge = "zz_auto_badge_the_liber_mortis",\n'
     '\t\tkeys = { "wh2_dlc09_lord_abilities_the_liber_mortis" },\n'
     '\t\taura_real = 35,\n'
     '\t\tally_range_real = 150,\n'
     '\t\tstart_armed = true,   -- ROUND 221: its old family started armed\n'
     '\t\tox = 0, oy = 0 },\n'),
    ("function",
     "FOURTH.HEAL_SPOT_PCT = 75   -- Star of Avelorn: a unit at or below this health counts as hurt\n",
     "@FN@FOURTH.HEAL_SPOT_PCT = 75   -- Star of Avelorn: a unit at or below this health counts as hurt\n"),
    ("recheck reach",
     "\t\t\t\tin_reach = (FOURTH.ab_range_m == nil) or (gap_now == nil) or (gap_now <= FOURTH.ab_range_m)\n\t\t\tend\n",
     "\t\t\t\tin_reach = (FOURTH.ab_range_m == nil) or (gap_now == nil) or (gap_now <= FOURTH.ab_range_m)\n\t\t\tend\n"
     "\t\t\tif FOURTH.ah_mode == \"melee_spot\" then   -- ROUND 221: The Liber Mortis reaches its cast bound, not its area\n"
     "\t\t\t\tin_reach = (FOURTH.ab_range_m == nil) or (gap_now == nil) or (gap_now <= FOURTH.ab_range_m)\n"
     "\t\t\tend\n"),
    ("recheck melee",
     "\t\tif FOURTH.ah_mode == \"melee\" then\n\t\t\thp_ok = hp_ok and (FOURTH.ah_in_melee(chosen) == true)\n\t\tend\n",
     "\t\tif FOURTH.ah_mode == \"melee\" then\n\t\t\thp_ok = hp_ok and (FOURTH.ah_in_melee(chosen) == true)\n\t\tend\n"
     "\t\t-- ROUND 221: The Liber Mortis - the chosen unit must still be in melee (its health plays no part)\n"
     "\t\tif FOURTH.ah_mode == \"melee_spot\" then\n\t\t\thp_ok = (FOURTH.ah_in_melee(chosen) == true)\n\t\tend\n"),
    ("map",
     "\theal_ground_best = FOURTH.evaluate_heal_ground_best,\n",
     "\theal_ground_best = FOURTH.evaluate_heal_ground_best,\n"
     "\tally_ground_melee_best = FOURTH.evaluate_ally_ground_melee_best,   -- ROUND 221\n"),
    ("tip",
     '\theal_ground_best = "When armed, fires on the ground under the hurt unit (75% or less) with the most hurt units around it",\n',
     '\theal_ground_best = "When armed, fires on the ground under the hurt unit (75% or less) with the most hurt units around it",\n'
     '\tally_ground_melee_best = "When armed, fires on the ground under the unit in melee with the most value of our units in melee around it (two units or more)",   -- ROUND 221\n'),
    ("card",
     '\theal_ground_best = "Fires under the hurt unit with the most hurt units around it",\n',
     '\theal_ground_best = "Fires under the hurt unit with the most hurt units around it",\n'
     '\tally_ground_melee_best = "Fires where two or more of your units fight in melee, the most valuable group first",   -- ROUND 221\n'),
]


def patch(path):
    s = open(path, encoding="utf-8", newline="").read()
    assert "ROUND 221" not in s, "already patched: " + path
    for what, a, b in BOTH:
        assert s.count(a) == 1, (what, s.count(a), path)
        s = s.replace(a, b.replace("@FN@", FN))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("patched", path)


def main():
    os.makedirs(BK, exist_ok=True)
    for src, name in ((LIVE, "pre221_live.lua"), (ANN, "pre221_ann.lua")):
        dst = os.path.join(BK, name)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
        elif "--again" in sys.argv:
            shutil.copy2(dst, src)
    patch(LIVE)
    patch(ANN)


if __name__ == "__main__":
    main()
