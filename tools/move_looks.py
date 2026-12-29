"""Part of type_effects.py: the form, the pictures and the icon of every single move that does not simply look like its type.

One line for each: "key": m(form, picture, ...). The picture is the main one of the form, for example what flies or what falls.
All others keep the one of the type unless they are named: hit, trail, burst, wave, area. "icon" is only there if the main picture
is too large, too small or not telling. The pictures are those of the games, recoloured with the rows of colours of type_effects.py.
"""
MAIN = {"quake": "wave", "chain": "jump", "pool": "lie", "orbit": "orbit", "rush": "fan", "slash": "mark", "fan": "fan", "impact": "fall", "beam": "stream", "shot": "fly"}
# Width and height of one picture where it is not a square as wide as the file.
SIZES = {"purple_flame": (16, 32), "toxic_bubble": (16, 32), "gold_ring": (16, 32), "water_column": (16, 32), "focus_energy": (16, 32), "flying_dirt": (32, 16), "air_wave": (32, 16), "air_wave_2": (32, 16), "razor_leaf": (32, 16),
         "purple_jab": (32, 16), "horn_hit_2": (32, 16), "purple_chain": (64, 32), "pink_diamond": (8, 16), "rapid_spin": (32, 16), "rainbow_rings": (8, 16), "ice_crystals_1": (8, 16), "mist_cloud": (32, 16), "dirt_mound": (32, 16)}
# Files whose colours the game takes from another one.
PALETTES = {"electricity": "electric_orbs", "lightning": "lightning_2", "spark_1": "spark", "spark_2": "spark", "sprout": "seed_2", "toxic_bubble": "poison_bubble", "red_fist": "humanoid_foot", "spider_web": "string", "web": "string_2",
            "fire_plume": "fire", "water_droplet_2": "water_droplet"}


def looks(size_of, c, made):
    """size_of(file) is the width of a file, c the rows of colours by name, made the functions that put pictures together."""
    def p(file, first=0, n=1, fps=12, colours=None, loop=False, points=None, turns=None, angle=None, vary=False, palette=None, then=None, half=False):
        w, h = SIZES.get(file) or (size_of(file),) * 2
        o = {k: v for k, v in (("colours", colours), ("loops", loop), ("points", points), ("turns", turns), ("angle", angle), ("varied", vary), ("palette", palette or PALETTES.get(file)), ("then", then), ("half", half)) if v not in (None, False)}
        return (file, w, h, first, n, fps, o)
    def m(form, main=None, **more): return {"form": form, **({MAIN[form]: main} if main else {}), **more}
    def fist(colours=None): return p("red_fist", colours=colours)
    def foot(colours=None): return p("humanoid_foot", colours=colours)
    def hand(colours=None): return p("humanoid_hand", colours=colours)
    def claws(colours=None): return p("swipe", 0, 4, 20, colours)
    def cut(colours=None): return p("slash", 0, 4, 18, colours)
    def swing(colours=None): return p("purple_swipe", 0, 2, 10, colours)
    def crescent(colours=None): return p("psycho_cut", colours=colours, points=-90)
    def gale(colours): return p("air_wave_2", colours=colours, points=0)
    def whirl(colours): return lambda picture: made["whirls"](picture, colours)
    def whirl_icon(colours): return lambda picture: (made["whirls"](picture, colours)[0][:1], 1, 1)
    def fangs(colours=None): return p("fangs", 0, 2, 8, colours)
    def orbs(colours=None): return ("orbs", 8, 8, 0, 7, 14, {"varied": True, **({"colours": colours} if colours else {})})
    def notes(colours=None): return p("music_notes_2", 8, 4, 1, colours, vary=True)
    def noise(colours): return p("noise_line", 0, 4, 1, colours, vary=True)
    def flame(colours=None): return p("small_ember", 1, 3, 14, colours, loop=True)
    def blaze(colours=None): return p("fire", 0, 8, 12, colours, loop=True)
    def plume(colours): return p("fire_plume", 0, 5, 16, colours)
    def boom(colours=None): return p("explosion_2", 0, 6, 12, colours)
    def ball(colours): return p("red_orb", colours=colours)
    def rock(n, colours=None): return p("rocks", n, 1, 12, colours, turns=(8, 360))
    def smoke(colours=None): return p("gray_smoke", 0, 5, 13, colours)
    def crown(colours=None): return ("water_droplet", 32, 32, 4, 4, 14, {"colours": colours} if colours else {})
    def spikes(colours): return made["spikes"](colours)
    def star(colours): return p("blue_star", 0, 7, 18, colours)
    def item(name, colours=None): return (f"graphics/items/icons/{name}.png", 24, 24, 0, 1, 1, {"palette": f"graphics/items/icon_palettes/{name}.pal", **({"colours": colours} if colours else {})})
    def bite(colours): return m("slash", icon=p("fangs", 0, 1, 1, colours))
    def punch(colours, **more): return m("slash", fist(colours), **more)
    def spin(colours, orbit=None, **more): return m("orbit", orbit, area=p("rapid_spin", 0, 2, 14, colours, loop=True), icon=("rapid_spin", 32, 48, 0, 1, 1, {"colours": colours} if colours else {}), **more)
    def himself(icon, **more): return m("impact", himself=True, icon=icon, **more)  # falls onto the crowd himself
    leaf, petal, dust = p("leaf", 0, 9, 16, c["LEAF"], loop=True), p("petal", 0, 7, 12, loop=True), p("speed_dust", 0, 3)
    slam = ("slam_hit", 32, 32, 0, 4, 18); bee = p("attack_order", 0, 2, 20, loop=True); arrow = p("spirit_shackle_arrow", points=135)
    FLAME, AQUA, LEAF, VOLT, FROST, VIOLET, SPOOK, NIGHT, DUSK, BLUE, PINK, MAGENTA, AIR, STEELY, STONE, EARTH, SOIL, AMBER, BUGGY, GOLD, RED, SEA, WHITE, LILAC, CLOVER, GREEN = (c[n] for n in "FLAME AQUA LEAF VOLT FROST VIOLET SPOOK NIGHT DUSK BLUE PINK MAGENTA AIR STEELY STONE EARTH SOIL AMBER BUGGY GOLD RED SEA WHITE LILAC CLOVER GREEN".split())
    return {
        "grass": {
            "needle_arm": m("slash", fist(LEAF), hit=p("green_spike", 0, 1)),
            "absorb": m("shot", p("gray_orb", colours=LEAF), icon=ball(LEAF)), "mega_drain": m("shot", ball(GREEN)), "giga_drain": m("beam", orbs(LEAF), icon=p("energy_ball")),
            "apple_acid": m("shot", p("apple"), hit=crown(BUGGY)), "branch_poke": m("slash", p("branch")), "bullet_seed": m("fan", p("seed")), "chloroblast": m("beam", p("energy_ball")),
            "drum_beating": m("quake", p("roots", 0, 4, 10)), "energy_ball": m("shot", p("energy_ball")), "flower_trick": m("shot", p("flower_0"), trail=p("pink_petal", 0, 4)), "frenzy_plant": m("quake", p("vine", 0, 5, 12), icon=p("vine", 3)),
            "grass_knot": m("slash", p("vine", 0, 5, 20), icon=p("vine", 2)), "grass_pledge": m("impact", burst=p("sprout", 0, 7, 14)), "grassy_glide": m("rush", p("sprout", 3)), "grav_apple": m("impact", p("apple")),
            "horn_leech": m("slash", p("horn_leech")), "ivy_cudgel": m("impact", p("cudgel")), "leaf_blade": m("slash", cut(LEAF)), "solar_blade": m("slash", cut(GOLD)), "leaf_storm": m("orbit", p("leaves", 0, 1, 14, turns=(4, 90))),
            "leaf_tornado": m("fan", whirl(LEAF), icon=whirl_icon(LEAF)), "leafage": m("shot", leaf), "magical_leaf": m("shot", p("leaf", 0, 9, 16, MAGENTA, loop=True), trail=p("sparkle_3", 1, 3, 9, PINK)),
            "matcha_gotcha": m("fan", p("poison_bubble", colours=CLOVER), hit=crown(CLOVER)), "petal_blizzard": m("quake", petal, count=20, hit=star(PINK)), "petal_dance": m("orbit", petal, trail=p("pink_petal", 0, 4)),
            "power_whip": m("slash", swing(LEAF)), "razor_leaf": m("fan", p("razor_leaf", 0, 1, 16, turns=(8, 360))), "seed_bomb": m("impact", p("worry_seed")), "seed_flare": m("quake", p("explosion", 0, 4, 10, LEAF)),
            "snap_trap": m("pool", p("fangs", 0, 2, 5, CLOVER, loop=True)), "solar_beam": m("beam", orbs(), icon=p("impact"), colour="f8e070"), "syrup_bomb": m("shot", p("syrup_bomb_blob", 0, 3, 10, loop=True), hit=crown(RED)),
            "trailblaze": m("rush", leaf), "trop_kick": m("slash", foot(), hit=star(PINK)), "vine_whip": m("slash"), "wood_hammer": m("impact", p("wood_hammer_hammer"))},
        "rock": {
            "accelerock": m("rush", rock(3)), "ancient_power": m("orbit", rock(1)), "diamond_storm": m("fan", p("pink_diamond", points=-90), hit=star(PINK)), "head_smash": m("rush", rock(0)), "meteor_beam": m("beam", orbs(VIOLET), icon=rock(0, VIOLET), colour="a868d8"),
            "mighty_cleave": m("slash", cut(STONE)), "power_gem": m("fan", p("power_gem")), "rock_blast": m("shot", rock(3)), "rock_slide": m("impact", rock(1)), "rock_throw": m("shot", rock(2)), "rock_tomb": m("impact", rock(0), burst=p("stone_pillar", 0, 4, 10), icon=p("stone_edge", 2)),
            "rock_wrecker": m("impact", p("big_rock", colours=STONE), icon=p("rocks_new", 0)), "rollout": m("orbit", rock(0)), "salt_cure": m("shot", p("salt_particle", 0, 4, 10, loop=True)), "smack_down": m("shot", p("flat_rock", 0, 1)), "stone_axe": m("slash", cut(AMBER)), "stone_edge": m("quake", spikes(STONE))},
        "poison": {
            "acid": m("fan", p("poison_bubble", 1)), "acid_spray": m("shot", p("poison_bubble", 1)), "barb_barrage": m("fan", p("purple_jab", points=0)), "belch": m("beam", smoke(VIOLET)), "clear_smog": m("pool", p("mist_cloud", colours=WHITE)), "smog": m("pool", p("pink_cloud", colours=VIOLET)),
            "cross_poison": m("slash", p("cross_impact", colours=VIOLET)), "dire_claw": m("slash", claws(VIOLET)), "gunk_shot": m("shot", p("mud_bomb", colours=VIOLET, half=True), hit=crown(VIOLET)), "malignant_chain": m("shot", p("purple_chain", turns=(4, 360))), "mortal_spin": spin(VIOLET, p("poison_bubble")),
            "poison_fang": bite(VIOLET), "poison_jab": punch(VIOLET), "poison_sting": m("shot", p("poison_jab", points=0)), "poison_tail": m("slash", swing()), "shell_side_arm": m("shot", p("razor_shell", colours=VIOLET)), "sludge": m("shot", p("mud_unk", colours=VIOLET)),
            "sludge_bomb": m("impact", p("mud_bomb", colours=VIOLET)), "sludge_wave": m("quake", crown(VIOLET)), "venoshock": m("shot", ball(VIOLET))},
        "flying": {
            "acrobatics": m("chain", p("white_feather", 0, 2, 8, loop=True)), "aerial_ace": m("slash", cut(AIR)), "aeroblast": m("beam", p("air_slash", points=0), icon=p("dragon_pulse_ring", colours=AIR)), "air_cutter": m("fan", crescent(AIR)), "air_slash": m("shot", crescent(AIR)),
            "beak_blast": m("rush", p("horn_hit", points=-45), trail=p("red_particles", 0, 5, 14)), "bleakwind_storm": m("fan", whirl(FROST), icon=whirl_icon(FROST)), "bounce": himself(p("humanoid_foot", colours=AIR)), "brave_bird": m("rush", gale(AIR), trail=p("white_feather", 0, 2, 8), icon=p("white_feather")),
            "chatter": m("quake", notes(), count=12), "dragon_ascent": m("rush", flame(CLOVER)), "drill_peck": m("slash", p("horn_hit_new"), hit=slam), "dual_wingbeat": m("slash", p("fury_swipes", 0, 4, 18, WHITE)), "fly": himself(p("white_feather")), "gust": m("shot", whirl(AIR), icon=whirl_icon(AIR)),
            "hurricane": m("impact", p("tornado", 0, 3, 12, loop=True), icon=p("whirlwind_2")), "oblivion_wing": m("beam", orbs(DUSK), colour="a83050", icon=ball(DUSK)), "peck": m("slash", p("horn_hit_2")), "pluck": m("slash", p("horn_hit_2"), hit=slam, icon=p("berry_eaten")),
            "sky_attack": m("impact", icon=gale(AIR)), "sky_drop": himself(p("whirlwind_2")), "wing_attack": m("slash", p("fury_swipes", 0, 4, 18, AIR))},
        "fairy": {
            "alluring_voice": m("quake", p("magenta_heart", vary=True, then=[p("music_notes", 0, 3)]), count=14), "disarming_voice": m("quake", p("magenta_heart"), count=10), "dazzling_gleam": m("quake", star(PINK)), "draining_kiss": m("slash", p("pink_heart_2", 0, 5, 18)),
            "fairy_wind": m("fan", gale(PINK)), "fleur_cannon": m("beam", p("flower_0", vary=True, then=[p("pink_petal", 0, 2)]), icon=p("flower_0")), "misty_explosion": m("quake", boom(PINK)), "moonblast": m("shot", p("moon", colours=GOLD, half=True), hit=star(PINK)), "natures_madness": m("impact", orbs(CLOVER), icon=p("leaves")),
            "play_rough": m("rush", p("magenta_heart"), trail=dust, icon=p("pink_heart_2", 2)), "spirit_break": punch(PINK), "springtide_storm": m("fan", whirl(PINK), icon=whirl_icon(PINK)), "strange_steam": m("pool", p("pink_cloud"))},
        "steel": {
            "mirror_shot": m("shot", p("flash_cannon_ball", colours=FROST), hit=star(STEELY)),
            "anchor_shot": m("shot", p("anchor")), "bullet_punch": m("rush", fist(STEELY)), "doom_desire": m("impact", orbs(GOLD), burst=p("explosion", 0, 4, 10), colour="f8e070", icon=p("impact", colours=STEELY)), "double_iron_bash": m("chain", fist(STEELY)), "flash_cannon": m("shot", p("flash_cannon_ball")),
            "gear_grind": m("orbit", p("gear", 0, 1, 14, STEELY, turns=(4, 30))), "gigaton_hammer": m("impact", p("wood_hammer_hammer", colours=STEELY)), "gyro_ball": spin(STEELY, p("metal_ball")), "hard_press": m("slash", hand(STEELY)), "heavy_slam": himself(item("metal_coat")),
            "iron_head": m("rush", p("horn_hit_new", colours=STEELY)), "iron_tail": m("slash", item("lagging_tail")), "magnet_bomb": m("shot", p("metal_ball"), trail=p("electric_orbs", 0, 4)), "make_it_rain": m("impact", lambda picture: made["coins"](picture), hit=slam), "metal_burst": m("quake", p("explosion", 0, 4, 10, STEELY)),
            "metal_claw": m("slash", claws(STEELY)), "meteor_mash": punch(STEELY, hit=star(GOLD)), "smart_strike": m("slash", p("horn_hit_new")), "spin_out": m("rush", p("gear", 0, 1, 14, STEELY, turns=(4, 30))), "steel_beam": m("beam"), "steel_roller": m("orbit", p("flash_cannon_ball", colours=STEELY), trail=dust),
            "steel_wing": m("slash", p("fury_swipes", 0, 4, 18, STEELY)), "sunsteel_strike": m("rush", p("impact"), trail=p("red_particles", 0, 5, 14)), "tachyon_cutter": m("fan", crescent(STEELY))},
        "water": {
            "bubble": m("shot", p("bubble")), "clamp": m("slash", fangs(SEA), icon=p("clamp")),
            "aqua_cutter": m("shot", crescent(AQUA)), "aqua_jet": m("rush"), "aqua_step": m("slash", foot(AQUA)), "aqua_tail": m("slash", swing(AQUA)), "brine": m("shot", p("water_orb", 0, 4, 10, loop=True)), "bubble_beam": m("beam", p("bubble")), "chilling_water": m("shot", p("water_gun", colours=FROST), hit=crown(FROST)),
            "crabhammer": m("slash", p("wring_out", colours=RED)), "dive": himself(p("water_droplet_2", 1), burst=crown(), wave=crown()), "fishious_rend": bite(AQUA), "flip_turn": m("rush", p("water_droplet_2", 0, 1)), "hydro_cannon": m("shot", p("fly", colours=AQUA, half=True)),
            "hydro_pump": m("beam"), "hydro_steam": m("beam", smoke(AQUA)), "jet_punch": m("rush", fist(AQUA)), "liquidation": m("rush", p("water_impact")), "muddy_water": m("quake", crown(SOIL), hit=crown(SOIL)), "octazooka": m("shot", p("black_ball_2"), hit=crown(NIGHT)), "origin_pulse": m("impact", orbs(SEA), icon=ball(SEA)),
            "razor_shell": m("slash", p("razor_shell")), "scald": m("beam", trail=smoke(WHITE), icon=("hydro_pump", 16, 16, 0, 1, 1, {"colours": WHITE})), "snipe_shot": m("shot", p("icicle_spear", colours=AQUA, points=-90)), "sparkling_aria": m("quake", p("bubble", vary=True, then=[notes(SEA)]), count=16),
            "steam_eruption": m("impact", burst=smoke(WHITE), wave=smoke(WHITE), icon=p("gray_smoke", 2, colours=WHITE)), "surf": m("quake"), "triple_dive": m("chain", p("water_gun")), "water_gun": m("shot"), "water_pledge": m("impact"), "water_pulse": m("beam", p("gold_ring", colours=AQUA, points=0)),
            "water_shuriken": m("fan", p("obstruct", 0, 1, 16, AQUA, turns=(4, 90))), "water_spout": m("impact", burst=p("water_column", 0, 4, 14, loop=True), icon=p("splash")), "waterfall": m("rush", p("water_column", 0, 4, 14, loop=True)), "wave_crash": m("rush", p("fly", colours=AQUA, half=True)), "whirlpool": m("pool")},
        "fighting": {
            "jump_kick": m("rush", foot(GOLD)), "karate_chop": m("slash", p("chop")), "rolling_kick": m("orbit", foot()), "sky_uppercut": punch(AIR, hit=star(GOLD)), "wake_up_slap": m("slash", hand(GOLD)),
            "arm_thrust": m("slash", hand()), "aura_sphere": m("shot", p("aura_sphere", 0, 1, 14, turns=(4, 45))), "axe_kick": m("impact", foot()), "body_press": himself(p("red_explosion", 1)), "brick_break": m("slash", p("tag_hand", 1)), "circle_throw": m("orbit", hand()), "close_combat": m("fan", fist()),
            "collision_course": m("rush", rock(0, FLAME)), "counter": punch(AMBER), "cross_chop": m("slash", p("cross_impact")), "double_kick": m("chain", foot()), "drain_punch": punch(GREEN), "dynamic_punch": punch(None, hit=p("explosion_4", 0, 5, 14)), "final_gambit": m("quake", p("red_explosion", 0, 4, 10)),
            "flying_press": himself(gale(RED)), "focus_blast": m("shot", p("energy_ball", colours=AMBER)), "focus_punch": punch(RED, hit=p("red_explosion", 0, 4, 12)), "force_palm": m("slash", p("assurance_hand", colours=AMBER)), "hammer_arm": m("impact", fist()), "high_jump_kick": m("rush", foot()),
            "low_kick": m("slash", foot(SOIL)), "low_sweep": m("slash", foot(DUSK)), "mach_punch": m("rush", fist()), "meteor_assault": m("beam", p("impact", colours=AMBER)), "power_up_punch": punch(GOLD), "revenge": punch(DUSK), "reversal": m("slash", hand(RED)), "rock_smash": punch(None, hit=smoke()),
            "sacred_sword": m("slash", cut(AIR), icon=lambda _picture: made["sword"]()), "secret_sword": m("fan", crescent(SEA)), "seismic_toss": himself(p("moon", colours=SEA)), "storm_throw": m("slash", hand(AIR)), "submission": m("rush", hand()), "superpower": m("rush", p("red_explosion", 1)),
            "thunderous_kick": m("rush", foot(VOLT)), "triple_arrows": m("fan", arrow), "triple_kick": m("chain", foot(AMBER)), "upper_hand": m("rush", p("tag_hand")), "vacuum_wave": m("shot", gale(AIR)), "vital_throw": m("slash", p("tag_hand"))},
        "fire": {
            "armor_cannon": m("shot", p("embers", 1, 1)), "bitter_blade": m("slash", cut(SPOOK)), "blast_burn": m("quake", p("explosion_4", 0, 5, 11)), "blaze_kick": m("slash", foot(FLAME)), "blue_flare": m("quake", blaze(BLUE), count=14, hit=plume(BLUE), colour="5868e8"), "burn_up": m("quake", blaze(), count=14),
            "burning_jealousy": m("fan", flame(DUSK)), "ember": m("shot"), "eruption": m("impact", rock(0, FLAME)), "fiery_dance": m("orbit"), "fire_blast": m("shot", lambda picture: made["blast"](picture)), "fire_fang": bite(FLAME), "fire_lash": m("slash", swing(FLAME)), "fire_pledge": m("impact", p("small_ember", 1, 3, 1, vary=True), burst=plume(None)),
            "fire_punch": punch(FLAME), "fire_spin": m("pool"), "flame_burst": m("shot", p("embers", 0, 2, 8, loop=True), hit=p("explosion_4", 0, 5, 16)), "flame_charge": m("rush"), "flame_wheel": m("orbit", area=p("spinning_fire", 0, 4, 16, loop=True), icon=p("spinning_fire")), "flamethrower": m("beam"),
            "flare_blitz": m("rush", blaze()), "fusion_flare": m("impact", icon=p("embers", 1)), "heat_crash": himself(p("explosion_4", 1)), "heat_wave": m("fan", gale(FLAME)), "incinerate": m("fan"), "inferno": m("pool", blaze()), "lava_plume": m("quake", plume(None)), "magma_storm": m("pool", p("rocks", 3, 1, 1, FLAME)),
            "mind_blown": m("quake", boom(), icon=p("blacephalon_head")), "mystical_fire": m("beam", flame(MAGENTA)), "overheat": m("beam", flame(RED)), "pyro_ball": m("shot", rock(1, FLAME)), "raging_fury": m("orbit", blaze()), "sacred_fire": m("shot", flame(GOLD), hit=plume(GOLD)), "searing_shot": m("quake", p("embers", 0, 2, 8, loop=True), count=14),
            "shell_trap": m("quake", p("explosion", 0, 4, 10), icon=p("razor_shell", colours=FLAME)), "temper_flare": m("slash", p("fury_swipes", 0, 4, 18, FLAME)), "torch_song": m("quake", notes(FLAME), count=14), "v_create": m("rush", blaze(GOLD))},
        "dark": {
            "feint_attack": m("slash", p("tag_hand", colours=NIGHT)), "punishment": m("slash", p("punishment", 0, 5, 20)),
            "assurance": m("slash", p("assurance_hand")), "beat_up": m("chain", fist(NIGHT)), "bite": bite(WHITE), "brutal_swing": spin(NIGHT), "ceaseless_edge": m("slash", cut(NIGHT)), "comeuppance": punch(NIGHT), "crunch": bite(DUSK), "jaw_lock": bite(VIOLET), "dark_pulse": m("beam"),
            "darkest_lariat": m("orbit", fist(DUSK)), "false_surrender": m("slash", p("purple_scratch", 0, 3, 14)), "fiery_wrath": m("fan", flame(NIGHT)), "fling": m("shot", p("item_bag")), "foul_play": m("slash", hand(NIGHT)), "knock_off": m("slash", p("fury_swipes", 0, 4, 18, NIGHT)), "kowtow_cleave": m("slash", cut(DUSK)),
            "lash_out": m("slash", p("scratch", 0, 5, 20, DUSK)), "night_daze": m("quake", boom(DUSK)), "night_slash": m("slash", p("claw_slash", 0, 5, 22)), "payback": punch(DUSK), "power_trip": m("slash", foot(NIGHT)), "pursuit": m("rush"), "ruination": m("impact", orbs(NIGHT), icon=p("black_ball_2", colours=NIGHT)),
            "snarl": m("quake", noise(DUSK), count=10), "sucker_punch": m("rush", fist(NIGHT)), "thief": m("slash", p("wring_out"), icon=p("white_bag")), "throat_chop": m("slash", p("chop")), "wicked_blow": punch(NIGHT, hit=p("red_explosion", 0, 4, 14))},
        "ghost": {
            "astonish": m("slash", p("ghostly_spirit")), "bitter_malice": m("shot", p("purple_flame", 0, 4, 12, FROST, loop=True)), "hex": m("shot"), "infernal_parade": m("fan", p("purple_flame", 0, 4, 12, loop=True)), "last_respects": m("chain", p("ghostly_spirit", colours=SPOOK)), "lick": m("slash", p("tongue", 0, 5, 18)),
            "moongeist_beam": m("beam", orbs(SPOOK), icon=p("moon", colours=SPOOK)), "night_shade": m("beam", p("shadow_ball", 0, 1, 16, NIGHT, turns=(4, 45)), icon=p("mean_look")), "ominous_wind": m("fan", whirl(SPOOK), icon=whirl_icon(SPOOK)), "phantom_force": himself(p("ghostly_spirit", colours=NIGHT)),
            "poltergeist": m("orbit", p("item_bag", vary=True, then=[p("bone"), p("anchor"), p("bell")])), "rage_fist": punch(SPOOK), "shadow_ball": m("shot", p("shadow_ball", 0, 1, 16, turns=(4, 45))), "shadow_bone": m("shot", p("bone", 0, 1, 14, SPOOK, turns=(4, 180))), "shadow_claw": m("slash", claws(SPOOK)),
            "shadow_force": himself(p("shadow_ball", colours=SPOOK)), "shadow_punch": m("shot", fist(SPOOK)), "shadow_sneak": m("rush"), "spectral_thief": m("rush", p("ghostly_spirit", colours=SPOOK)), "spirit_shackle": m("shot", arrow)},
        "bug": {
            "signal_beam": m("beam", orbs(CLOVER), icon=ball(CLOVER)), "steamroller": m("rush", p("steamroller", colours=BUGGY, half=True)), "twineedle": m("chain", p("horn_hit_2", colours=BUGGY)),
            "attack_order": m("fan", bee), "bug_bite": m("slash", fangs(BUGGY)), "bug_buzz": m("quake", noise(BUGGY), count=10), "fell_stinger": m("slash", p("horn_hit_2", colours=BUGGY)), "first_impression": m("rush", p("cross_impact", colours=BUGGY)), "fury_cutter": m("slash", cut(BUGGY)), "infestation": m("pool", bee),
            "leech_life": m("slash", fangs(RED)), "lunge": m("rush"), "megahorn": m("rush", p("horn_hit_new", colours=BUGGY)), "pin_missile": m("fan"), "pollen_puff": m("shot", p("spore", colours=GOLD), hit=p("explosion", 0, 4, 12, GOLD)), "pounce": himself(p("paw_print", colours=BUGGY)), "silver_wind": m("fan", gale(STEELY)),
            "skitter_smack": m("slash", p("scratch", 0, 5, 20, BUGGY)), "struggle_bug": m("quake", p("explosion", 0, 4, 10, BUGGY)), "u_turn": m("rush", gale(BUGGY)), "x_scissor": m("slash", p("cross_impact", colours=BUGGY))},
        "electric": {
            "aura_wheel": m("orbit", area=p("spinning_fire", 0, 4, 16, VOLT, loop=True), icon=p("spinning_fire", colours=VOLT)), "bolt_beak": m("rush", p("horn_hit_2", points=0)), "bolt_strike": m("rush", p("aura_sphere", colours=VOLT)), "charge_beam": m("beam"), "discharge": m("quake"), "double_shock": m("rush", p("electricity", 0, 4, 14, loop=True)),
            "electro_ball": m("shot"), "electro_drift": m("rush", gale(VOLT)), "electro_shot": m("beam", p("shock_2", 1, 2, 16, VOLT, loop=True)), "electroweb": m("pool", p("spider_web", colours=VOLT), icon=p("web", colours=VOLT)), "fusion_bolt": m("shot", p("aura_sphere", 0, 1, 14, SEA, turns=(4, 45))), "nuzzle": m("slash", p("electricity", 0, 4, 18)),
            "overdrive": m("quake", notes(VOLT), count=14), "parabolic_charge": m("quake", p("electric_orbs", 0, 1), count=18, icon=ball(VOLT)), "plasma_fists": punch(VOLT), "rising_voltage": m("quake", p("lightning", 0, 5, 14)), "shock_wave": m("chain", icon=p("lightning", 1)), "spark": m("rush"), "supercell_slam": himself(p("lightning_2", 1)),
            "thunder": m("impact", icon=p("lightning", 2)), "thunder_cage": m("pool", p("spark_1", 0, 4, 12, loop=True)), "thunder_fang": bite(VOLT), "thunder_punch": punch(VOLT), "thunder_shock": m("chain"), "thunderbolt": m("chain", icon=p("lightning", 0)), "thunderclap": m("impact", icon=p("lightning_2", 0)),
            "volt_switch": m("shot", ball(VOLT)), "wild_charge": m("rush"), "wildbolt_storm": m("fan", whirl(VOLT), icon=whirl_icon(VOLT)), "zap_cannon": m("shot", p("energy_ball", colours=VOLT)), "zing_zap": m("rush", p("electric_orbs", 0, 1), icon=p("electricity", 1))},
        "ice": {
            "ice_ball": m("orbit", rock(1, FROST)),
            "aurora_beam": m("beam", p("rainbow_rings", 0, 3, 10, points=0), icon=p("dragon_pulse_ring", colours=MAGENTA)), "avalanche": m("impact", p("rocks", 0, 1, 12, FROST, turns=(8, 360))), "blizzard": m("fan", p("snowflakes", 0, 6, 1, FROST, vary=True)), "freeze_dry": m("shot", p("ice_chunk")), "frost_breath": m("beam", smoke(FROST)),
            "glaciate": m("quake"), "ice_beam": m("beam"), "ice_fang": bite(FROST), "ice_hammer": m("impact", fist(FROST)), "ice_punch": punch(FROST), "ice_shard": m("shot", p("ice_crystals_0")), "ice_spinner": spin(FROST), "icicle_crash": m("impact"), "icicle_spear": m("fan", p("icicle_spear", points=-90)), "icy_wind": m("fan", gale(FROST)),
            "mountain_gale": m("impact", p("ice_rock"), icon=rock(0, FROST)), "powder_snow": m("fan"), "sheer_cold": m("quake", p("ice_chunk", 0, 4, 10)), "triple_axel": m("chain", foot(FROST))},
        "ground": {
            "bone_club": m("slash", p("bone_2", 0, 4, 18)), "magnitude": m("quake", smoke(EARTH), hit=boom(SOIL)), "mud_bomb": m("shot", p("mud_bomb", colours=SOIL, half=True)),
            "bone_rush": m("chain", p("bone_2", 0, 4, 18, loop=True)), "bonemerang": m("orbit"), "bulldoze": m("quake", smoke(SOIL)), "dig": m("rush", p("dirt_mound")), "drill_run": m("rush", p("horn_hit_new", colours=EARTH)), "earth_power": m("quake", plume(EARTH)), "earthquake": m("quake"), "fissure": m("quake", boom(SOIL)),
            "headlong_rush": m("rush", fist(EARTH)), "high_horsepower": m("rush", p("horseshoe_fist", 1)), "lands_wrath": m("quake", plume(CLOVER), hit=plume(CLOVER)), "mud_shot": m("shot", icon=p("mud_unk")), "mud_slap": m("fan"), "precipice_blades": m("quake", spikes(EARTH)), "sand_tomb": m("pool"), "sandsear_storm": m("fan", whirl(EARTH), icon=whirl_icon(EARTH)),
            "scorching_sands": m("fan", p("flying_dirt", 1, colours=FLAME, points=0)), "stomping_tantrum": m("slash", p("monster_foot", colours=EARTH)), "thousand_arrows": m("fan", p("icicle_spear", colours=CLOVER, points=-90)), "thousand_waves": m("quake", crown(CLOVER))},
        "normal": {
            "barrage": m("chain", p("large_fresh_egg")), "chip_away": m("slash", p("fury_swipes", 0, 4, 18, AMBER)), "constrict": m("slash", p("tendrils", 0, 4, 14)), "dizzy_punch": punch(GOLD, hit=p("yellow_star", 0, 1, 1)), "double_slap": m("chain", hand()), "smelling_salts": m("slash", hand(WHITE), hit=p("smellingsalt_effect")), "sonic_boom": m("shot", gale(WHITE)), "spike_cannon": m("fan", p("icicle_spear", colours=STONE, points=-90)), "trump_card": m("fan", ("trump_cards", 16, 16, 0, 3, 1, {"varied": True})), "wring_out": m("slash", p("wring_out")),
            "boomburst": m("quake", p("explosion_2", 0, 6, 14)), "comet_punch": m("chain", fist()), "covet": m("slash", p("pink_glove"), hit=p("pink_heart_2", 0, 5, 16), icon=lambda picture: made["heap"](picture, 40, 36, (("pink_heart_2", 32, 4, -4, 3), ("magenta_heart", 16, 0, 23, 0), ("magenta_heart", 16, 0, 22, 19)))), "crush_claw": m("slash", claws(RED)), "cut": m("slash", p("cut", 0, 4, 18)), "echoed_voice": m("quake", notes(SEA), count=12), "endeavor": punch(c["HIDE"]),
            "explosion": m("quake", icon=p("explosion", 1)), "extreme_speed": m("rush", trail=dust, icon=p("speed_dust", 2)), "facade": punch(RED), "false_swipe": m("slash", cut(WHITE)), "frustration": m("slash", p("anger")), "fury_swipes": m("slash", p("fury_swipes", 0, 4, 18)),
            "head_charge": m("rush", p("horn_hit_new", colours=c["HIDE"]), trail=dust), "headbutt": m("slash", p("impact")), "horn_attack": m("slash", p("horn_hit_new")), "horn_drill": m("slash", p("horn_hit_2")), "last_resort": m("rush", p("yellow_star", 0, 1, 14, turns=(8, 360))),
            "pound": m("slash", p("tag_hand", 0)), "quick_attack": m("rush", trail=dust, icon=p("air_slash", colours=WHITE)), "rage": punch(RED, icon=p("anger")), "relic_song": m("quake", notes(CLOVER), count=14), "retaliate": m("slash", p("scratch_3", 0, 5, 18)), "return": m("slash", p("pink_heart_2", 0, 5, 18)),
            "scratch": m("slash", p("scratch", 0, 5, 20)), "self_destruct": m("quake", p("red_explosion", 0, 4, 10)), "skull_bash": m("rush", p("impact"), trail=dust), "slam": m("slash", p("slam_hit_2", 0, 2, 10)), "slash": m("slash", cut()), "stomp": m("slash", p("monster_foot")), "strength": punch(AMBER), "struggle": m("rush", trail=dust, icon=p("speed_dust", 1)),
            "super_fang": m("slash", fangs()), "tackle": m("slash", slam), "tera_blast": m("beam", p("tera_shatter", 0, 3, 1, vary=True), icon=p("tera_symbol")), "vise_grip": m("slash", fangs(STEELY))},
        "dragon": {
            "eternabeam": m("beam", orbs(PINK), colour="e04890", icon=ball(PINK)),
            "breaking_swipe": m("slash", swing(BLUE)), "clanging_scales": m("quake", p("power_gem"), count=12), "core_enforcer": m("beam", orbs(CLOVER), colour="58c850", icon=p("energy_ball", colours=CLOVER)), "draco_meteor": m("impact", icon=p("small_ember", 2, colours=BLUE)), "dragon_breath": m("fan", flame(BLUE)), "dragon_claw": m("slash", claws(BLUE)),
            "dragon_darts": m("shot", p("dreepy_missile")), "dragon_energy": m("beam", orbs(BLUE), icon=ball(BLUE)), "dragon_hammer": himself(p("wood_hammer_hammer", colours=BLUE)), "dragon_pulse": m("beam", p("gold_ring", colours=BLUE, points=0), icon=p("dragon_pulse_ring")), "dragon_rage": m("shot"), "dragon_rush": m("rush", blaze(BLUE)),
            "dragon_tail": m("slash", item("lagging_tail", BLUE)), "dual_chop": m("slash", p("tag_hand", 1, colours=BLUE)), "dynamax_cannon": m("beam", orbs(MAGENTA), colour="e04890", icon=ball(MAGENTA)), "fickle_beam": m("beam", orbs(SEA), icon=ball(SEA)), "glaive_rush": m("rush", crescent(BLUE)), "order_up": m("shot", p("tatsugiri_curly")),
            "outrage": m("orbit"), "roar_of_time": m("beam", p("explosion", 0, 1, 1, BLUE), icon=p("aura_sphere", colours=BLUE)), "scale_shot": m("fan", p("power_gem")), "spacial_rend": m("fan", crescent(PINK), hit=star(PINK)), "twister": m("fan", whirl(BLUE), icon=whirl_icon(BLUE))},
        "psychic": {
            "heart_stamp": m("slash", p("heart_stamp", 1)), "synchronoise": m("quake", noise(PINK), count=10),
            "confusion": m("shot"), "dream_eater": m("shot", p("thought_bubble", 3)), "eerie_spell": m("quake", p("wisp_orb", 0, 4, 12, MAGENTA, loop=True), count=14), "esper_wing": m("fan", gale(MAGENTA)), "expanding_force": m("quake", star(MAGENTA)), "extrasensory": m("beam", orbs(MAGENTA), icon=p("blue_star", 2, colours=MAGENTA)),
            "freezing_glare": m("beam", orbs(FROST), icon=p("opening_eye", 2)), "future_sight": m("impact", icon=p("eye_sparkle", 1, colours=MAGENTA)), "hyperspace_hole": m("shot", p("hoopa_ring", 0, 1, 14, turns=(4, 90))), "lumina_crash": m("impact", orbs(PINK), burst=star(PINK), icon=ball(PINK)), "luster_purge": m("beam", orbs(AIR), icon=ball(AIR)),
            "mirror_coat": m("quake", p("hollow_orb"), count=14), "mist_ball": m("shot", p("pink_cloud")), "mystical_power": m("shot", ball(MAGENTA)), "photon_geyser": m("impact", orbs(GOLD), burst=star(GOLD), colour="f8d048", icon=p("necrozma_star", colours=GOLD)),
            "prismatic_laser": m("beam", ("orbs", 8, 8, 0, 2, 1, {"varied": True, "colours": RED, "then": [("orbs", 8, 8, 0, 2, 1, {"colours": x}) for x in (GOLD, CLOVER, SEA, VIOLET)]}), icon=p("sphere_to_cube", 2)), "psybeam": m("beam"), "psyblade": m("slash", cut(MAGENTA)), "psychic": m("quake", p("pinkvio_orb"), count=14), "psychic_fangs": bite(MAGENTA),
            "psychic_noise": m("quake", noise(MAGENTA), count=10), "psycho_boost": m("shot", p("shadow_ball", 0, 1, 16, MAGENTA, turns=(4, 45))), "psycho_cut": m("shot", crescent()), "psyshield_bash": m("rush", p("flash_cannon_ball", colours=PINK)), "psyshock": m("fan", p("ice_crystals_0", colours=MAGENTA)), "psystrike": m("impact", p("ice_crystals_0", colours=VIOLET), burst=star(VIOLET)),
            "psywave": m("fan", p("gold_ring", colours=MAGENTA, points=0)), "stored_power": m("shot", ball(PINK)), "twin_beam": m("beam", p("glowy_red_orb"), icon=p("eye_sparkle", 1)), "zen_headbutt": m("slash", star(MAGENTA))},
    }
