"""THE DECISION TREE: every trigger decision of the mod as one tree of plain questions about an ability.
Input: the facts of tools/trigger_tree/facts.py (game tables only). Output: the trigger.
A node is (question, test, yes, no). A leaf is the trigger's name. classify(f) -> (trigger, path)."""


def on(f, *names):
    return any(f.get(n, 0) for n in names)


def has(*names):
    return lambda f: on(f, *names)


def every(*names):
    return lambda f: all(f.get(n, 0) for n in names)


def either(side, *stats):
    """the stat goes up on <side>; side 'ours' = the caster or an ally"""
    sides = ("self", "ally") if side == "ours" else (side,)
    return lambda f: on(f, *[s + "_" + x for s in sides for x in stats])


FIGHT_ATT = ("melee_attack_up", "weapon_damage_up", "imbue", "bonus_large_up", "bonus_infantry_up", "splash_attack_power_up",
             "attr_executor", "attr_rampage", "attr_causes_terror", "attr_causes_fear")
FIGHT_DEF = ("melee_defence_up", "reflect_up", "armour_up", "resist_up", "attr_charge_defense")
SHOOT = ("reload_up", "accuracy_up", "missile_damage_up")
BRAVE = ("leadership_up", "attr_unbreakable")
SAVED = ("attr_cannot_die", "attr_invulnerable")
RUSH = ("charge_bonus_up", "speed_up")
melee_att, melee_def = either("ours", "melee_attack_up", "weapon_damage_up", "bonus_large_up", "bonus_infantry_up"), either("ours", *FIGHT_DEF)
shoots, brave, saved, rush = either("ours", *SHOOT), either("ours", *BRAVE), either("ours", *SAVED), either("ours", *RUSH)
fights = either("ours", *(FIGHT_ATT + FIGHT_DEF))
helps_allies = lambda f: any(k.startswith("ally_") and v for k, v in f.items())
heals = either("ours", "heal")
harms_life = lambda f: on(f, "enemy_damage")
slows = has("enemy_speed_down", "enemy_root")
weak_def = has("enemy_melee_defence_down")
weak_att = has("enemy_melee_attack_down", "enemy_weapon_damage_down")
soft = has("enemy_armour_down", "enemy_resist_down", "enemy_leadership_down", "enemy_healing_power_down", "enemy_weakness_flame_down",
           "enemy_missile_block_chance_down", "enemy_tires")

# 1. abilities that put units on the field
SUMMON = ("Does the caster itself turn into the new unit?", has("summon_changes_caster"), "health_below_15",
          ("Can it be aimed (at a unit or at the ground)?", has("aims_ally", "aims_enemy", "aims_ground"),
           ("Does it only take a target below 20% health?", has("not_on:health_above_20%"), "enemy_low_health_noncommander",
            ("Does it also drop shells on the target?", has("bombardment"), "enemy_melee_noncommander", "enemy_ground_melee")),
           "self_summon_melee"))

# 2. abilities whose main effect is a shot, a bombardment or a storm that does damage
SHOT = ("Does it need a single-entity target?", has("not_on:unit_is_not_single_entity"), "enemy_single_shot",
        ("Is it one execution shot (600+ damage, 250+ m, a blast of 1 m or less)?",
         lambda f: f.get("shot_damage", 0) >= 600 and f.get("shots") == 1 and f.get("cast_range", 0) >= 250 and f.get("blast_m", 0) <= 1, "enemy_finisher",
         ("Is the projectile made against infantry (bonus against infantry) with 100+ m range?",
          lambda f: on(f, "vs_infantry") and not on(f, "vs_large") and f.get("cast_range", 0) >= 100, "enemy_infantry_shot",
          ("Does the hit also slow or weaken the target, with 150+ armour-piercing damage in at most 3 shots, without a blast?",
           lambda f: f.get("shots", 0) <= 3 and f.get("blast_m", 0) <= 1 and f.get("shot_damage", 0) >= 150 and f.get("ap_share", 0) >= 0.7 and on(f, "enemy_speed_down", "enemy_accuracy_down"),
           ("Does it lower accuracy (hurts shooters too)?", has("enemy_accuracy_down"), "enemy_melee_or_shooting", "enemy_melee_or_fast"),
           ("Does it hardly do damage (under 10) but weaken?", lambda f: f.get("shot_damage", 0) < 10, "enemy_engaged_or_shot",
            ("Is it a jumping bolt (many separate hits on up to 75 soldiers)?", lambda f: f.get("max_hit", 0) >= 50, "enemy_most_models",
             ("Is it a few heavy hits (150+ damage each, at most 5 shots), or a wide 100+ damage beam with bonus against large?",
              lambda f: f.get("blast_m", 0) <= 1.5 and ((f.get("shot_damage", 0) >= 200 and f.get("shots", 0) <= 5) or (on(f, "vs_large") and f.get("cast_range") == 250 and f.get("shot_damage", 0) >= 130)),
              ("Does it fire 5 or more rays of 130 to 170 damage?", lambda f: f.get("shot_damage", 0) <= 170, "enemy_large_value_shot", "enemy_large_shot"),
              "enemy_blob")))))))

PLACED_STORM = ("Does it start at the caster and run forward?", lambda f: on(f, "vx_from_caster") and f.get("vx_speed", 0) >= 20, "enemy_cone",
                ("Are they fanatics released next to the caster (25 m)?", has("not_when:health_below_25%"), "enemy_wave_charge",
                 ("Does it reach only a few metres from the caster (up to 10 m)?", lambda f: 0 < f.get("cast_range", 0) <= 10, "enemy_sweep",
                  ("Does it run straight ahead (7+ m per second, hardly turning)?",
                   lambda f: f.get("vx_speed", 0) >= 7 and f.get("vx_turn", 0) < 90 and not on(f, "vx_from_caster"), "enemy_wave",
                   ("Does it stand still on a small spot (8 m or less)?", lambda f: f.get("vx_speed", 0) <= 1 and f.get("vx_radius", 0) <= 8, "enemy_blob_vortex", "enemy_wander")))))

SELF_BLAST = ("Can it only be used while flying?", has("not_when:grounded", "not_when:flying_over_platform"),
              ("Is it a bombardment (dropped bombs)?", has("bombardment"), "air_drop_on_infantry", "fly_dive"),
              ("Is it a bombardment?", has("bombardment"),
               ("Is it dropped from above (10 m reach)?", lambda f: f.get("cast_range", 0) > 0, "air_drop_on_infantry",
                ("Does it hit within 5 m of the caster?", lambda f: f.get("spread_m", 0) < 5, "last_stand_clear", "melee_skip_commanders")),
               ("Does the blast hurt our own units?", has("hurts_ours"),
                ("Does it kill the caster (thousands of damage to itself)?", lambda f: on(f, "self_damage") and f.get("phase_damage", 0) > 1000, "last_stand_clear",
                 ("Does it cost the caster health?", has("self_damage"), "melee_clear_block", "melee_clear")),
                "melee_unwavering")))

# 3. abilities that work on one enemy unit or on an area of enemies
DRAIN = ("Can the caster only use it when hurt, or does it heal the caster, over an area?", every("self_heal", "area"), "enemy_area_drain_hurt",
         ("Does it damage at most one soldier at a time?", lambda f: f.get("max_hit", 0) == 1,
          ("Does it execute below a health line?", has("execute"), "enemy_execute",
           ("Must the target be a Lord or Hero?", has("not_on:unit_is_not_commander_class"), "enemy_commander_value",
            ("Does it only work on flying targets?", has("not_on:ground_unit"), "enemy_melee_or_fast", "enemy_single_drain"))),
          ("Does it also slow?", has("enemy_speed_down"),
           ("Is it aimed at the ground?", has("aims_ground"), "enemy_ground_melee_cluster", "enemy_melee_or_fast"),
           ("Does it also tire a whole area?", every("enemy_tires", "area"), "enemy_most_models", "enemy_area_drain"))))

HINDER = ("Is it about magic (winds, miscasts, silence)?", lambda f: on(f, "winds", "enemy_miscast_chance_up", "enemy_attr_silenced") and not weak_def(f),
          ("Is it placed on the ground?", has("aims_ground"), "enemy_ground_spellcasters", "enemy_spellcaster"),
          ("Does it slow down the target's own abilities?", has("enemy_recharge_change"), "enemy_commander_value",
           ("Does it only hurt shooting (accuracy, reload, range, ammunition)?",
            lambda f: on(f, "enemy_accuracy_down", "enemy_reload_down", "enemy_ammo") and not weak_att(f),
            ("Is it placed on the ground?", has("aims_ground"), "enemy_ground_shooters", "enemy_missile_value"),
            ("Does it only take missile units?", has("not_on:is_not_missile_unit"), "enemy_missile_shooting",
             ("Does it only work once the target's leadership is low?", has("not_on:morale_is_higher_than_half_of_base_morale"),
              ("Must the target be a Lord or Hero?", has("not_on:unit_is_not_commander_class"), "enemy_commander_wavering", "enemy_wavering"),
              ("Does it root the target?", has("enemy_root"),
               ("Must the target be a Lord or Hero?", has("not_on:unit_is_not_commander_class"),
                ("Does it also cut armour?", has("enemy_armour_down"), "enemy_engaged_or_shot", "enemy_fast_or_melee"),
                ("Does it also make the target easier to shoot?", has("enemy_missile_block_chance_down", "enemy_resist_down"), "enemy_fast_fire_melee", "enemy_fast_near_ally")),
               ("Does it lower accuracy as well as melee attack?", every("enemy_accuracy_down", "enemy_melee_attack_down"),
                ("Is it placed on the ground?", has("aims_ground"), "enemy_ground_melee", "enemy_melee_or_shooting"),
                ("Is it placed on the ground?", has("aims_ground"),
                 ("Does it only slow (and reveal)?", lambda f: slows(f) and not (weak_def(f) or weak_att(f)), "enemy_fast_near_ally",
                  ("Does it weaken fighting in melee?", lambda f: weak_def(f) or weak_att(f),
                   ("Does it also lower leadership?", has("enemy_leadership_down"), "enemy_ground_melee_cluster", "enemy_ground_melee"),
                   ("Does it make them rampage?", has("enemy_attr_rampage"), "enemy_ground_shooting", "enemy_ground_area"))),
                 ("Does it only slow (and tire)?", lambda f: slows(f) and not (weak_def(f) or weak_att(f) or soft(f) and not on(f, "enemy_tires")), "enemy_fast_near_ally",
                  ("Does it lower melee attack or weapon damage?", weak_att, "enemy_melee",
                   ("Does it lower magic, physical or armour protection (it also helps our shooters)?",
                    lambda f: on(f, "enemy_armour_down", "enemy_resist_down", "enemy_leadership_down", "enemy_healing_power_down", "enemy_tires") and not (on(f, "enemy_speed_down") and weak_def(f)),
                    ("Does it lower melee defence and only tire or frighten besides?",
                     lambda f: weak_def(f) and not on(f, "enemy_armour_down", "enemy_resist_down"), "enemy_melee", "enemy_engaged_or_shot"),
                    "enemy_melee")))))))))))

# 4. abilities that help our side
MAGIC_SELF = ("Does it work on the winds of magic?", has("winds"),
              ("Does it cost health?", has("self_damage", "ally_damage"),
               ("Does it speed up other abilities?", has("self_recharge_change"), "self_recharging", ("Can it be put on an ally?", every("aims_ally"),
                ("Does the caster pay?", has("self_damage"), "winds_low", "ally_winds"), "winds_low")), "when_ready"),
              ("Is it about recharging abilities?", has("self_recharge_change", "ally_recharge_change"),
               ("Can it be put on an ally?", has("aims_ally"), "recharging_in_reach", ("Does it help the whole army?", has("ally_recharge_change"), "self_recharging_2", "self_recharging")), None))

HEAL_ALLY = ("Does it hurt the caster or the ally to work?", has("self_damage", "ally_damage"),
             ("Does the ally pay and the caster heal?", every("ally_damage", "self_heal"), "eat_da_runts", "blood_sacrifice"),
             ("Is it placed on the ground only?", lambda f: not on(f, "aims_ally"), ("Is the area small (15 m)?", lambda f: f.get("area", 0) <= 15, "heal_ground_best", "health_aura_ground"),
              ("Does it only work on constructs?", has("not_on:unit_is_not_construct"), "ally_construct_heal",
               ("Does it only work on Hell-Forged units?", has("not_on:unit_is_not_hellforged"), "ally_hellforged_heal",
                ("Does it only work on war machines?", has("not_on:unit_is_not_artillery_or_war_machine"), "ally_warmachine_heal",
                 ("Does it only work on Clan Moulder monsters?", has("not_on:unit_is_moulder_monster"), "ally_monster_heal",
                  ("Does it only work on some units (undead, Lords, one unit family)?",
                   has("not_on:living_unit", "not_on:unit_is_not_commander_class", "not_on:unit_is_not_tiger_warrior"), "health_aura_ally_rule",
                   ("Does it also protect in melee?", has("ally_resist_up"), "ally_heal_melee",
                    ("Does the caster itself get it too?", has("self_heal"),
                     ("Does it also bring back soldiers?", has("ally_resurrect"), "ally_heal",
                      ("Is the reach short (60 m or less)?", lambda f: f.get("cast_range", 0) <= 60, "health_aura_ally_deep", "health_aura_ally")),
                     ("Does it need a storm to deliver it?", has("vortex"), "health_aura_ground", "ally_heal"))))))))))

HELP_ALLY = ("Does it refill ammunition (and not heal)?", lambda f: on(f, "ally_ammo") and not heals(f), "ally_ammo_low",
             ("Does it heal?", heals, HEAL_ALLY,
              ("Does it only take routing units?", has("not_on:morale_is_higher_than_broken"), "ally_routing",
               ("Does it hurt the ally in exchange?", has("ally_damage"), "ally_offering",
                ("Does it help shooting?", shoots,
                 ("Does it also help in melee?", lambda f: fights(f),
                  ("Does it work over an area?", has("area"), "melee_or_shooting_aura",
                   ("Does it root the unit?", has("ally_root"), "melee_or_self_or_ally_shooting",
                    ("Does it only take missile units?", has("not_on:cannot_perform_missile_attack"), "self_or_ally_shooting", "melee_or_shooting_self_or_ally"))),
                  ("Does it lengthen the range?", has("ally_missile_range_up"), "ground_ally_before_range",
                   ("Does the caster itself get it too?", either("self", *SHOOT),
                    ("Does it work over an area?", has("area"), "allies_firing_aura", "self_or_ally_shooting"), "ally_missile_shooting"))),
                 ("Is it placed on the ground only?", lambda f: not on(f, "aims_ally"), "ally_ground_melee_best",
                  ("Does it help the charge (charge bonus or speed)?", rush,
                   ("Does it also help a longer fight in melee?", melee_att,
                    ("Does the caster itself get it too?", either("self", *RUSH),
                     ("Does it raise weapon damage and give back vigour?", has("ally_restores_vigour"), "self_or_ally_charge", "charge_or_melee"),
                     ("Must it be a common unit (no Lord or Hero)?", has("not_on:unit_is_commander_class"), "ally_beast_charge", "ally_charge_or_melee")),
                    "self_or_ally_charge"),
                   ("Is its point to stop a rout (leadership, unbreakable)?", brave,
                    ("Does it also help fighting?", fights,
                     ("Is it a leadership gift with an area?", every("area"), ("Is it only for squigs?", has("not_on:unit_is_not_squig"), "ally_squig_melee",
                       ("Does it raise melee attack?", melee_att, "ally_ground_melee_best", "melee_or_wavering_aura")),
                      ("Does it raise melee defence?", has("ally_melee_defence_up"), "ally_melee_wavering_first",
                       ("Does it only work on Clan Moulder monsters?", has("not_on:unit_is_moulder_monster"), "ally_wavering",
                        ("Does it make the unit fearsome?", has("ally_attr_causes_terror"), "ally_melee_buff",
                         ("Does it make the unit rampage?", has("ally_attr_rampage"), "ally_wavering_melee", "ally_melee_risk"))))),
                     ("Does the caster itself get it too?", either("self", *BRAVE),
                      ("Is the reach short (50 m)?", lambda f: f.get("cast_range", 0) <= 50, "wavering_self", "wavering_ally_range"), "ally_wavering")),
                    ("Does it make the unit impossible to kill?", saved,
                     ("Does it also raise melee attack?", melee_att, "melee_unwavering", "ally_hurt_melee"),
                     ("Does it only take Lords and Heroes?", has("not_on:unit_is_not_commander_class"), "ally_lord_melee",
                      ("Does it raise the shield's missile block?", has("ally_missile_block_chance_up"), "self_or_ally_fire_melee",
                       ("Does the caster itself get it too?", lambda f: any(k.startswith("self_") and v for k, v in f.items()),
                        ("Does it have an area around the target?", has("area"), "ally_ground_melee_best", "melee_unwavering"),
                        ("Does it make the unit rampage?", has("ally_attr_rampage"), "ally_charge_melee",
                         ("Does it raise melee attack?", melee_att, "ally_value_melee", "ally_in_melee"))))))))))))))

HEAL_SELF = ("Does it heal allies around too?", has("ally_heal"),
             ("Does it also raise leadership?", has("ally_leadership_up"), "wavering_aura",
              ("Does it only work on the undead?", has("not_on:living_unit"), "health_aura_self_undead",
               ("Does it work over an area?", has("area"), "health_aura_self", "ushoran_health"))),
             ("Does it need to have no enemy near?", has("not_when:enemies_in_intercept_range"), "self_heal_clear",
              ("Does it damage enemies around at the same time?", harms_life,
               ("Is it a strong drain (12+ damage a tick)?", lambda f: f.get("phase_damage", 0) >= 12, "melee_health75", "enemy_melee_near"),
               ("Does it make the caster impossible to kill, or protect it for a few seconds?", lambda f: on(f, "self_attr_invulnerable") or on(f, "self_recharge_change", "self_resist_up") and not on(f, "self_root"), "self_hurt_attacked",
                ("Does it also protect in melee or root the caster?", has("self_armour_up", "self_melee_defence_up", "self_root"), "melee_health75",
                 ("Does it also raise attack?", melee_att, "melee_unwavering", "ushoran_health"))))))

AURA_ENEMY = ("Does it damage enemies around?", harms_life,
              ("Does it slow them, or does it hit through a storm, or is it an instant blow?", lambda f: slows(f) or on(f, "vortex") or f.get("max_hit", 0) <= 1 or not on(f, "max_hit"), "melee_unwavering",
               ("Is the area 35 m or more?", lambda f: f.get("area", 0) >= 35, "enemy_melee_near", "melee_unwavering")),
              ("Is slowing its main point (no loss of leadership, melee attack or melee defence as strong as the slow)?",
               lambda f: slows(f) and not weak_att(f) and not on(f, "enemy_leadership_down", "vortex") and not (on(f, "enemy_root") and weak_def(f)),
               ("Does it work on the whole map?", lambda f: not on(f, "area"), "slow_army", "slow_aura"),
               ("Does it slow and lower melee attack?", lambda f: on(f, "enemy_speed_down") and weak_att(f) and on(f, "area"), "charge_or_melee",
                "melee_unwavering")))

HELP_SELF = ("Does it work on the winds of magic or on recharge times (and does not heal)?",
             lambda f: on(f, "winds", "self_recharge_change", "ally_recharge_change") and not heals(f), MAGIC_SELF,
             ("Does it heal the caster?", heals, HEAL_SELF,
              ("Does it give a barrier?", has("self_barrier"), ("Does it also protect?", melee_def, "under_fire", "barrier_broken"),
               ("Does it refill ammunition?", has("self_ammo", "ally_ammo"), ("Is it for allies too?", has("ally_ammo"), "ally_ammo_low", "self_out_of_ammo"),
                ("Does it lengthen the shooting range?", has("self_missile_range_up"), "no_enemy_in_range_within_boost",
                 ("Does it help shooting?", lambda f: shoots(f) or on(f, "not_when:cannot_perform_missile_attack"),
                  ("Does it help allies around?", helps_allies, ("Does it raise weapon damage too?", either("ours", "weapon_damage_up"), "melee_or_shooting_aura", "allies_firing_aura"),
                   ("Does it cost health?", has("self_damage"), "self_shooting_healthy",
                    ("Does it raise explosions?", has("self_missile_explosion_radius_up"), "self_shooting_clear",
                     ("Does it raise speed?", has("self_speed_up"), "self_moving", ("Does it also work on melee hits?", has("self_imbue"), "melee_or_self_shooting", "self_shooting"))))),
                  ("Does it make our units impossible to kill?", saved,
                   ("Is it for allies too?", has("ally_attr_cannot_die"), "glorious_death",
                    ("Does it do nothing else and last long (20 s or more)?", lambda f: f.get("duration", 0) >= 20 and not fights(f) and not brave(f), "melee_health25", "self_last_stand")),
                   ("Does it help the charge (charge bonus or speed)?", rush,
                    ("Does it also help against a rout (leadership, unbreakable) without melee stats or speed?",
                     lambda f: brave(f) and not melee_att(f) and not either("ours", "speed_up")(f), "charge_or_wavering",
                     ("Does it reach the whole army (no area limit)?", lambda f: helps_allies(f) and not on(f, "area") and not either("ours", "weapon_damage_up")(f),
                      ("Does it also help a longer fight in melee?", melee_att, "army_charge_or_melee", "army_charge"),
                      ("Does it also help a longer fight in melee?", lambda f: melee_att(f) or melee_def(f) or either("ours", "imbue", "leadership_up")(f), "charge_or_melee",
                       ("Does it give back vigour?", has("self_restores_vigour"), "charge_or_tired",
                        ("Is it for the caster only and lasts under 30 s?", lambda f: not helps_allies(f) and f.get("duration", 0) < 30, "charge_or_melee",
                         ("Is it for the caster only?", lambda f: not helps_allies(f), "charge_only", "aura_charge_only")))))),
                    ("Does it protect against charges only?", either("ours", "attr_charge_reflection"), "guard_aura",
                     ("Does it give a bonus against large units to allies?", has("ally_bonus_large_up"), "melee_vs_large",
                      ("Is its point to stop a rout (leadership, unbreakable), without raising attack?", lambda f: brave(f) and not melee_att(f) and not on(f, "enemy_damage"),
                       ("Does it also raise melee defence or resistance?", lambda f: either("ours", "melee_defence_up", "resist_up", "reflect_up")(f),
                        ("Is it unbreakable or leadership for allies around too?", lambda f: helps_allies(f), "melee_or_wavering_aura", "melee_unwavering"),
                        ("Is it for allies around too?", has("ally_leadership_up"), "wavering_aura", "wavering_self")),
                       ("Does it protect against missiles only?", lambda f: on(f, "self_resist_missile") and not on(f, "self_resist_other", "self_armour_up") and not melee_att(f) and not either("ours", "melee_defence_up")(f), "under_fire",
                        ("Does it raise the shield's missile block or armour plus resistance?", lambda f: (either("ours", "missile_block_chance_up")(f) or on(f, "self_armour_up") and on(f, "self_resist_up")) and not melee_att(f), "melee_or_under_fire",
                         ("Does it only give back vigour?", lambda f: either("ours", "restores_vigour")(f) and not fights(f), "tired",
                          ("Does it cost the caster health?", has("self_damage"), "melee_healthy",
                           "melee_unwavering")))))))))))))))


def self_side(f):
    return helps_allies(f) or any(k.startswith("self_") and v and k != "self_root" for k, v in f.items()) or on(f, "winds")


TREE = ("Does it put new units on the field?", has("summon"), SUMMON,
        ("Can it be aimed at an enemy or at the ground, and is it a shot, a bombardment or a storm that does damage?",
         lambda f: on(f, "aims_enemy", "aims_ground") and (on(f, "projectile", "bombardment") or on(f, "vortex") and f.get("vx_damage", 0) > 0),
         ("Is it a projectile fired by the caster?", has("projectile"), SHOT,
          ("Is it a bombardment without a storm?", lambda f: on(f, "bombardment") and not on(f, "vortex"),
           ("Is it one shell with a tiny blast (2 m or less), made for one target?", lambda f: f.get("shots", 0) <= 1 and f.get("blast_m", 0) <= 2, "enemy_strike", "enemy_ground_melee_infantry"),
           ("Is it aimed at a unit only?", lambda f: not on(f, "aims_ground"), "enemy_commander_value", PLACED_STORM))),
         ("Is it cast on the caster, and is it a bombardment or a blast that does damage?",
          lambda f: not on(f, "aims_enemy", "aims_ground", "aims_ally") and (on(f, "bombardment") or on(f, "vortex") and f.get("vx_damage", 0) > 0), SELF_BLAST,
          ("Is it aimed at an enemy unit, or does it place something harmful on the ground?",
           lambda f: on(f, "aims_enemy") or on(f, "aims_ground") and not on(f, "aims_ally") and any(k.startswith("enemy_") for k in f),
           ("Does it drain health over time?", harms_life,
            ("Does it also weaken melee attack, melee defence or leadership?", lambda f: weak_att(f) or weak_def(f) or on(f, "enemy_leadership_down", "enemy_healing_power_down"), HINDER, DRAIN), HINDER),
           ("Is it aimed at an ally or at the ground?", has("aims_ally", "aims_ground"),
            ("Does the storm it casts hurt enemies around the ally?", every("vortex", "vx_damage"), "ally_blast",
             ("Does it work on the winds of magic or on recharge times only?", lambda f: on(f, "winds") or on(f, "ally_recharge_change") and not on(f, "ally_imbue"), MAGIC_SELF, HELP_ALLY)),
            ("Does it only work on enemies around the caster?", lambda f: any(k.startswith("enemy_") for k in f) and not (heals(f) or rush(f) or brave(f) or melee_def(f) or on(f, "self_barrier")),
             AURA_ENEMY, HELP_SELF))))))


def classify(f):
    n, path = TREE, []
    while not isinstance(n, str) and n is not None:
        yes = bool(n[1](f))
        path.append((n[0], yes))
        n = n[2] if yes else n[3]
    return n, path


def leaves(n=TREE):
    return 1 if isinstance(n, str) or n is None else leaves(n[2]) + leaves(n[3])


if __name__ == "__main__":
    import collections
    import sys
    sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0])
    import facts as FX
    ix, E = FX.load("van"), FX.entries()
    ok, bad = 0, collections.defaultdict(list)
    for k in E:
        t, _ = classify(FX.facts(ix, k))
        if t == E[k][0]:
            ok += 1
        else:
            bad[(E[k][0], t)].append(E[k][1])
    print("leaves", leaves(), "keys", len(E), "same as the mod", ok, "%.1f%%" % (100 * ok / len(E)))
    for (a, b), n in sorted(bad.items(), key=lambda x: -len(x[1])):
        print(len(n), a, "-> tree says", b, "|", ", ".join(sorted(set(n)))[:170])
