"""Part of import_assets.py: attack pictures for each of the 18 types, all in one sheet, so that attacks draw from one texture.

assets/effects/types.png and types.json. Every type has a picture for each part an attack can be made of, see PARTS. Which
form shows which part is up to src/battlefield/forms. What belongs to no type is in SHARED, and what the sources have no
picture for is drawn at the end of this file. A new picture needs one more line in a table. attack_art.py draws the types
that already have the style of the fused attacks, its pictures take the place of those in the tables.
"""
import json, math
import attack_art, move_looks, second_colours
from PIL import Image

WIDTH = 1024
DIRECTIONS = 16
SPRITES = "graphics/battle_anims/sprites/"
PARTS = {
    "fly": "flies at an enemy", "hit": "shows where somebody has been hit", "area": "covers an area", "trail": "stays behind what flies, the first picture is the youngest",
    "fan": "flies side by side with others", "orbit": "circles the user", "fall": "comes down from above", "burst": "plays where it lands", "stream": "makes a beam, one behind the other",
    "lie": "stays on the ground", "wave": "runs outwards in a ring", "mark": "strikes next to the user", "jump": "leaps from enemy to enemy",
}
# Colours from dark to light, for pictures that the sources have only for another type.
EARTH = ((58, 34, 20), (150, 98, 54), (222, 184, 124), (252, 240, 212)); VIOLET = ((58, 14, 84), (156, 58, 190), (222, 142, 240), (255, 236, 255)); PINK = ((150, 40, 110), (240, 104, 176), (255, 184, 220), (255, 255, 255))
MAGENTA = ((92, 20, 84), (196, 56, 132), (238, 98, 168), (252, 146, 200)); BLUE = ((26, 18, 96), (84, 66, 232), (142, 176, 255), (244, 248, 255)); GLOOM = ((18, 12, 32), (66, 46, 100), (150, 124, 190), (220, 206, 240))
SPOOK = ((34, 12, 56), (112, 52, 168), (186, 124, 236), (240, 220, 255)); LEAF = ((16, 64, 24), (64, 164, 44), (164, 232, 84), (244, 255, 208)); AIR = ((92, 124, 172), (176, 208, 240), (232, 244, 255), (255, 255, 255))
FROST = ((24, 72, 144), (72, 168, 232), (168, 232, 255), (255, 255, 255)); BUGGY = ((52, 64, 8), (132, 160, 24), (212, 232, 72), (252, 255, 208)); STEELY = ((52, 58, 78), (132, 142, 168), (204, 212, 228), (255, 255, 255))
VOLT = ((168, 88, 0), (248, 176, 16), (255, 232, 72), (255, 255, 224)); STONE = ((48, 38, 30), (124, 100, 72), (196, 168, 124), (244, 228, 196)); DUSK = ((24, 12, 36), (104, 36, 96), (200, 72, 112), (255, 208, 200))
AMBER = ((104, 44, 8), (216, 124, 24), (255, 208, 88), (255, 252, 224)); PALE = ((64, 64, 72), (200, 200, 208), (255, 255, 255), (255, 255, 255))
NIGHT = ((10, 6, 20), (48, 24, 72), (120, 58, 136), (236, 176, 214)); SOIL = ((46, 26, 16), (122, 78, 44), (186, 138, 84), (232, 200, 148)); HIDE = ((72, 44, 28), (168, 120, 72), (224, 188, 136), (255, 240, 208))
# file in graphics/battle_anims/sprites, width and height of a picture, first one, how many, pictures per second. Then, if needed:
#   palette  file with the colours, if the game takes them from another one
#   pick     numbers of the pictures, instead of the first one and how many
#   groups   every picture is put together from several: (number, x, y)
#   then     more pictures from other files that play afterwards, or stand next to them if varied
#   varied   not one after the other but different ones to choose from
#   loops    starts again at the end, otherwise it plays once
#   angle    turned by so many degrees
#   points   where the picture points to, in degrees (0 right, -90 up). It is stored in 16 directions.
#   turns    pictures for a spin and its degrees
#   half     half as large
#   colours  see above
LOOP = {"loops": True}
SPIKES = [[(0, 4, 0), (0, 12, 0)], [(1, 0, 0), (2, 8, 0), (0, 16, 0)], [(2, 0, 0), (3, 8, 0), (1, 16, 0)], [(2, 0, 0), (3, 8, 0), (2, 16, 0)], [(1, 0, 0), (2, 8, 0), (1, 16, 0)]]
ORBS = ("orbs", 8, 8, 0, 7, 14)
BALLS = ("gray_orb", 8, 8, 1, 2, 9)
CLAWS = ("swipe", 32, 32, 0, 4, 20)
SLAM = ("slam_hit", 32, 32, 0, 4, 18)
CROWN = ("water_droplet", 32, 32, 4, 4, 14)
TABLE = {
    "normal": {
        "fly": ("yellow_star", 32, 32, 0, 1, 14, {"turns": (8, 360)}), "hit": ("hit", 32, 32, 0, 5, 20), "area": ("explosion_2", 32, 32, 0, 6, 14), "trail": ("gold_stars", 8, 8, 4, 2, 7),
        "fan": ("gold_stars", 16, 16, 0, 1, 16, {"turns": (4, 72)}), "orbit": "fly", "fall": (*ORBS, {"varied": True}), "burst": ("explosion_2", 32, 32, 0, 6, 14), "stream": (*ORBS, {"varied": True}),
        "lie": ("tendrils", 64, 32, 0, 4, 10, {"colours": HIDE}), "wave": ("explosion_2", 32, 32, 0, 6, 12), "mark": CLAWS, "jump": SLAM},
    "fire": {
        "fly": ("small_ember", 32, 32, 1, 3, 14, LOOP), "hit": ("fire_plume", 32, 32, 0, 5, 18, {"palette": "fire"}), "area": ("fire", 32, 32, 0, 8, 12, LOOP), "trail": ("red_particles", 8, 8, 0, 5, 14),
        "fan": ("small_ember", 32, 32, 0, 0, 12, {"pick": (1, 0, 1, 4), "loops": True}), "orbit": ("small_ember", 32, 32, 0, 0, 14, {"pick": (2, 3, 2, 1), "loops": True}), "fall": ("meteor", 64, 64, 0, 1, 1, {"angle": 180}),
        "burst": ("explosion_4", 32, 32, 0, 5, 11), "stream": ("small_ember", 32, 32, 1, 3, 14, LOOP), "lie": ("small_ember", 32, 32, 1, 3, 12, LOOP), "wave": ("fire_plume", 32, 32, 0, 5, 14, {"palette": "fire"}),
        "mark": ("fury_swipes", 32, 32, 0, 4, 18), "jump": ("small_ember", 32, 32, 1, 3, 14, LOOP)},
    "water": {
        "fly": ("water_gun", 16, 16, 0, 1, 1), "hit": CROWN, "area": ("water_column", 16, 32, 0, 4, 12, LOOP), "trail": (*BALLS, {"palette": "blue_orb"}),
        "fan": ("water_droplet_2", 32, 32, 0, 1, 1, {"palette": "water_droplet"}), "orbit": ("hydro_pump", 16, 16, 0, 4, 12, LOOP), "fall": ("water_column", 16, 32, 0, 4, 14, LOOP),
        "burst": CROWN, "stream": ("hydro_pump", 16, 16, 0, 4, 12, LOOP), "lie": ("hydro_pump", 16, 16, 0, 4, 12, LOOP), "wave": CROWN,
        "mark": ("slash", 32, 32, 0, 4, 18, {"palette": "slash_2"}), "jump": ("hit", 32, 32, 0, 5, 20, {"palette": "hit_2"})},
    "electric": {
        "fly": ("shock_2", 32, 32, 1, 2, 16, {"colours": VOLT, "loops": True}), "hit": ("electricity", 32, 32, 0, 4, 18, {"palette": "electric_orbs"}), "area": ("lightning", 32, 32, 0, 5, 16, {"palette": "lightning_2"}), "trail": ("electric_orbs", 8, 8, 0, 4, 12),
        "fan": ("spark_2", 16, 16, 0, 3, 18, {"palette": "spark", "loops": True}), "orbit": "fly", "fall": ("lightning", 32, 32, 0, 5, 14, {"palette": "lightning_2"}), "burst": ("electricity", 32, 32, 0, 4, 12, {"palette": "electric_orbs"}),
        "stream": ("spark_1", 16, 16, 0, 4, 18, {"palette": "spark", "loops": True}), "lie": ("spark_1", 16, 16, 0, 4, 12, {"palette": "spark", "loops": True}), "wave": ("electricity", 32, 32, 0, 4, 12, {"palette": "electric_orbs"}),
        "mark": ("leer", 32, 32, 0, 5, 22), "jump": ("electricity", 32, 32, 0, 4, 18, {"palette": "electric_orbs"})},
    "grass": {
        "fly": ("leaf", 16, 16, 0, 9, 16, {"loops": True, "colours": LEAF}), "hit": (*SLAM, {"palette": "whip_hit"}), "area": ("sprout", 32, 32, 0, 7, 14, {"palette": "seed_2"}), "trail": ("green_star", 16, 16, 2, 2, 8, {"colours": LEAF}),
        "fan": "fly", "orbit": ("flower_0", 16, 16, 0, 1, 12, {"turns": (2, 45)}), "fall": (*ORBS, {"varied": True, "colours": LEAF}), "burst": ("explosion", 32, 32, 0, 4, 10, {"colours": LEAF}),
        "stream": (*ORBS, {"varied": True, "colours": LEAF}), "lie": ("leech_seed", 16, 16, 1, 2, 3, LOOP), "wave": ("sprout", 32, 32, 0, 7, 14, {"palette": "seed_2"}),
        "mark": ("vine_2", 32, 32, 0, 5, 22), "jump": ("seed", 16, 16, 0, 1, 1)},
    "ice": {
        "fly": ("icicle_spear", 32, 32, 0, 1, 1, {"points": -90}), "hit": ("ice_chunk", 32, 32, 0, 4, 16), "area": ("ice_rock", 64, 64, 0, 5, 12), "trail": ("sparkle_3", 16, 16, 1, 3, 9),
        "fan": ("snowflakes", 16, 16, 5, 1, 12, {"colours": FROST, "varied": True, "then": [("hail", 16, 16, 0, 1, 1)]}), "orbit": ("tera_symbol", 32, 32, 0, 1, 14, {"turns": (4, 60)}),
        "fall": ("icicle_spear", 32, 32, 0, 1, 1, {"angle": 180}), "burst": ("ice_chunk", 32, 32, 0, 4, 10), "stream": ("ice_crystals_2", 8, 8, 0, 2, 10, {"colours": FROST, "varied": True, "then": [("ice_crystals_4", 8, 8, 0, 2, 10, {"colours": FROST})]}),
        "lie": ("ice_spikes", 8, 16, 0, 0, 10, {"colours": FROST, "groups": SPIKES[:4]}), "wave": ("ice_spikes", 8, 16, 0, 0, 14, {"colours": FROST, "groups": SPIKES}), "mark": (*CLAWS, {"colours": FROST}), "jump": "fly"},
    "fighting": {
        "fly": ("red_fist", 32, 32, 0, 1, 1, {"palette": "humanoid_foot"}), "hit": SLAM, "area": ("red_explosion", 32, 32, 0, 4, 12), "trail": (*BALLS, {"palette": "red_orb_2"}),
        "fan": "fly", "orbit": "fly", "fall": ("humanoid_foot", 32, 32, 0, 1, 1), "burst": ("red_explosion", 32, 32, 0, 4, 10), "stream": ("gray_orb", 8, 8, 0, 2, 9, {"palette": "blue_orb", "varied": True}),
        "lie": ("focus_energy", 16, 32, 0, 4, 12, LOOP), "wave": ("red_explosion", 32, 32, 0, 4, 10), "mark": ("red_fist", 32, 32, 0, 1, 18, {"palette": "humanoid_foot", "then": [("slam_hit", 32, 32, 2, 2, 18)]}),
        "jump": ("humanoid_foot", 32, 32, 0, 1, 18, {"then": [("slam_hit", 32, 32, 6, 2, 18)]})},
    "poison": {
        "fly": ("poison_bubble", 16, 16, 0, 1, 1), "hit": (*CROWN, {"colours": VIOLET}), "area": ("toxic_bubble", 16, 32, 0, 4, 8, {"palette": "poison_bubble", "loops": True}), "trail": (*BALLS, {"colours": VIOLET}),
        "fan": ("poison_jab", 16, 16, 0, 1, 1, {"points": 0}), "orbit": "fly", "fall": ("mud_bomb", 64, 64, 0, 1, 1, {"colours": VIOLET}), "burst": (*CROWN, {"colours": VIOLET}), "stream": ("poison_bubble", 16, 16, 0, 2, 8, LOOP),
        "lie": ("toxic_bubble", 16, 32, 0, 4, 6, {"colours": VIOLET, "loops": True}), "wave": (*CROWN, {"colours": VIOLET}), "mark": ("purple_scratch", 32, 32, 0, 3, 15), "jump": "fan"},
    "ground": {
        "fly": ("mud_unk", 16, 16, 0, 1, 1), "hit": ("mud_unk", 16, 16, 1, 3, 14), "area": ("explosion_2", 32, 32, 0, 6, 14, {"colours": EARTH}), "trail": ("mud_sand_0", 8, 8, 0, 1, 8, {"palette": "mud_sand"}),
        "fan": ("flying_dirt", 32, 16, 1, 1, 1, {"points": 0}), "orbit": ("bone", 32, 32, 0, 1, 14, {"turns": (4, 180)}), "fall": ("mud_bomb", 64, 64, 0, 1, 1, {"colours": EARTH}), "burst": ("explosion_2", 32, 32, 1, 5, 11, {"colours": SOIL}),
        "stream": ("fire_plume", 32, 32, 0, 5, 16, {"colours": SOIL}), "lie": ("mud_sand_0", 8, 8, 0, 1, 8, {"palette": "mud_sand"}), "wave": ("gray_smoke", 32, 32, 0, 5, 14, {"colours": SOIL}),
        "mark": ("hands_and_feet", 32, 32, 1, 1, 18, {"colours": SOIL, "then": [("explosion_2", 32, 32, 2, 3, 18, {"colours": SOIL})]}), "jump": ("bone_2", 32, 32, 0, 4, 18, LOOP)},
    "flying": {
        "fly": ("psycho_cut", 32, 32, 0, 1, 1, {"points": -90, "colours": AIR}), "hit": ("air_slash", 16, 16, 0, 3, 14), "area": ("tornado", 64, 64, 0, 3, 12, LOOP), "trail": ("air_slash", 16, 16, 1, 2, 9),
        "fan": ("air_wave_2", 32, 16, 0, 1, 1, {"points": 0, "colours": AIR}), "orbit": ("gust", 32, 32, 0, 2, 12, {"loops": True, "colours": AIR}), "fall": ("bird", 64, 64, 0, 1, 1), "burst": ("tornado", 64, 64, 0, 3, 12, LOOP),
        "stream": ("air_slash", 16, 16, 0, 1, 12, {"points": 0}), "lie": ("white_feather", 32, 32, 0, 2, 5, LOOP), "wave": ("gust", 32, 32, 0, 2, 10, {"loops": True, "colours": AIR}), "mark": ("fury_swipes", 32, 32, 0, 4, 18, {"colours": AIR}),
        "jump": ("air_slash", 16, 16, 0, 3, 14)},
    "psychic": {
        "fly": ("pinkvio_orb", 16, 16, 0, 1, 1), "hit": ("blue_star", 32, 32, 0, 7, 20, {"colours": MAGENTA}), "area": ("spiral", 64, 64, 0, 1, 14, {"turns": (8, 360), "colours": MAGENTA}), "trail": (*BALLS, {"colours": MAGENTA}),
        "fan": ("psycho_cut", 32, 32, 0, 1, 1, {"points": -90}), "orbit": ("bent_spoon", 16, 32, 0, 1, 1), "fall": (*ORBS, {"varied": True, "colours": MAGENTA}), "burst": ("blue_star", 32, 32, 0, 7, 14, {"colours": MAGENTA}),
        "stream": ("gold_ring", 16, 32, 0, 1, 1, {"colours": MAGENTA, "points": 0}), "lie": "area", "wave": ("blue_star", 32, 32, 1, 6, 14, {"colours": MAGENTA}), "mark": ("movement_waves", 32, 32, 0, 3, 15), "jump": "fly"},
    "bug": {
        "fly": ("green_spike", 16, 16, 0, 1, 1, {"points": 0}), "hit": (*SLAM, {"colours": BUGGY}), "area": ("spider_web", 64, 64, 0, 1, 2, {"palette": "string"}), "trail": ("green_star", 16, 16, 2, 2, 8, {"colours": BUGGY}),
        "fan": "fly", "orbit": ("attack_order", 16, 16, 0, 2, 20, LOOP), "fall": ("attack_order", 16, 16, 0, 2, 20, LOOP), "burst": ("explosion", 32, 32, 0, 4, 10, {"colours": BUGGY}),
        "stream": ("glowy_red_orb", 8, 8, 0, 1, 1, {"varied": True, "then": [("glowy_red_orb", 8, 8, 0, 1, 1, {"palette": "glowy_green_orb"})]}), "lie": ("web", 32, 32, 0, 1, 1, {"palette": "string_2"}), "wave": ("attack_order", 16, 16, 0, 2, 20, LOOP),
        "mark": ("slash", 32, 32, 0, 4, 18, {"colours": BUGGY}), "jump": "fly"},
    "rock": {
        "fly": ("rocks", 32, 32, 2, 1, 14, {"turns": (8, 360)}), "hit": ("gray_smoke", 32, 32, 0, 5, 16), "area": ("stone_pillar", 64, 64, 0, 4, 10), "trail": ("rocks", 32, 32, 4, 2, 7),
        "fan": ("rocks", 32, 32, 3, 1, 14, {"turns": (8, 360)}), "orbit": ("rocks", 32, 32, 1, 1, 12, {"turns": (8, 360)}), "fall": ("rocks", 32, 32, 0, 1, 12, {"turns": (8, 360)}), "burst": ("gray_smoke", 32, 32, 0, 5, 11),
        "stream": ("power_gem", 16, 16, 0, 1, 1, {"colours": AMBER}), "lie": ("ice_spikes", 8, 16, 0, 0, 10, {"colours": STONE, "groups": SPIKES[:4]}), "wave": ("ice_spikes", 8, 16, 0, 0, 14, {"colours": STONE, "groups": SPIKES}),
        "mark": (*SLAM, {"colours": STONE}), "jump": "fan"},
    "ghost": {
        "fly": ("purple_flame", 16, 32, 0, 4, 12, LOOP), "hit": ("wisp_orb", 16, 16, 0, 7, 20, {"colours": SPOOK}), "area": ("purple_flame", 16, 32, 0, 4, 10, LOOP), "trail": ("wisp_orb", 16, 16, 5, 2, 9, {"colours": SPOOK}),
        "fan": ("wisp_orb", 16, 16, 0, 4, 12, {"colours": SPOOK, "loops": True}), "orbit": ("ghostly_spirit", 32, 32, 0, 1, 1, {"colours": SPOOK}), "fall": ("shadow_ball", 32, 32, 0, 1, 16, {"turns": (4, 45), "colours": SPOOK}),
        "burst": ("wisp_fire", 32, 32, 0, 4, 10, {"colours": SPOOK}), "stream": ("shadow_ball", 32, 32, 0, 1, 16, {"turns": (4, 45), "colours": SPOOK}), "lie": ("purple_flame", 16, 32, 0, 4, 9, LOOP), "wave": ("purple_flame", 16, 32, 0, 4, 12, LOOP),
        "mark": (*CLAWS, {"colours": SPOOK}), "jump": "fly"},
    "dragon": {
        "fly": ("small_ember", 32, 32, 1, 3, 14, {"loops": True, "colours": BLUE}), "hit": ("fire_plume", 32, 32, 0, 5, 18, {"colours": BLUE}), "area": ("blue_flames", 32, 16, 0, 4, 12, LOOP), "trail": ("red_particles", 8, 8, 0, 5, 14, {"colours": BLUE}),
        "fan": ("gust", 32, 32, 0, 2, 12, {"loops": True, "colours": BLUE}), "orbit": ("small_ember", 32, 32, 0, 0, 14, {"pick": (2, 3, 2, 1), "loops": True, "colours": BLUE}), "fall": ("meteor", 64, 64, 0, 1, 1, {"angle": 180, "colours": BLUE}),
        "burst": ("explosion_4", 32, 32, 0, 5, 11, {"colours": BLUE}), "stream": ("small_ember", 32, 32, 1, 3, 14, {"loops": True, "colours": BLUE}), "lie": ("blue_flames", 32, 16, 0, 4, 10, {"loops": True, "colours": BLUE}),
        "wave": ("fire_plume", 32, 32, 0, 5, 14, {"colours": BLUE}), "mark": (*CLAWS, {"colours": BLUE}), "jump": (*SLAM, {"colours": BLUE})},
    "dark": {
        "fly": ("black_ball_2", 16, 16, 0, 1, 1, {"colours": NIGHT}), "hit": ("hit", 32, 32, 0, 5, 20, {"colours": NIGHT}), "area": ("explosion_6", 32, 32, 0, 4, 12, {"colours": GLOOM}), "trail": (*BALLS, {"colours": NIGHT}),
        "fan": ("psycho_cut", 32, 32, 0, 1, 1, {"points": -90, "colours": NIGHT}), "orbit": "fly", "fall": ("shadow_ball", 32, 32, 0, 1, 16, {"turns": (4, 45), "colours": NIGHT}), "burst": ("explosion_2", 32, 32, 1, 5, 11, {"colours": NIGHT}),
        "stream": ("gold_ring", 16, 32, 0, 1, 1, {"palette": "purple_ring", "points": 0}), "lie": ("black_smoke", 32, 16, 0, 1, 1), "wave": ("explosion_2", 32, 32, 1, 5, 12, {"colours": NIGHT}), "mark": ("claw_slash", 32, 32, 0, 5, 22),
        "jump": (*SLAM, {"colours": NIGHT})},
    "steel": {
        "fly": ("metal_ball", 16, 16, 0, 1, 1), "hit": (*SLAM, {"colours": STEELY}), "area": ("gear", 32, 32, 0, 1, 14, {"turns": (4, 30), "colours": STEELY}), "trail": ("sparkle_3", 16, 16, 1, 3, 9, {"colours": STEELY}),
        "fan": ("gold_stars", 16, 16, 0, 1, 16, {"turns": (4, 72), "colours": STEELY}), "orbit": "area", "fall": ("anchor", 32, 32, 0, 1, 1), "burst": ("explosion", 32, 32, 0, 4, 10, {"colours": STEELY}),
        "stream": (*ORBS, {"varied": True, "palette": "steel_beam"}), "lie": ("spikes_new", 16, 16, 0, 1, 1), "wave": (*SLAM, {"colours": STEELY}), "mark": (*CLAWS, {"colours": STEELY}), "jump": (*SLAM, {"colours": STEELY})},
    "fairy": {
        "fly": ("magenta_heart", 16, 16, 0, 1, 1), "hit": ("pink_heart_2", 32, 32, 0, 5, 16), "area": ("sparkle_1", 32, 32, 0, 8, 12, {"loops": True, "colours": PINK}), "trail": ("sparkle_3", 16, 16, 1, 3, 9, {"colours": PINK}),
        "fan": ("gold_stars", 16, 16, 0, 1, 1, {"varied": True, "colours": PINK, "then": [("magenta_heart", 16, 16, 0, 1, 1)]}), "orbit": "fly", "fall": ("moon", 64, 64, 0, 1, 1), "burst": ("explosion", 32, 32, 0, 4, 10, {"colours": PINK}),
        "stream": (*ORBS, {"varied": True, "colours": PINK, "then": [("sparkle_3", 16, 16, 1, 2, 9, {"colours": PINK})]}), "lie": ("flower_0", 16, 16, 0, 1, 1), "wave": ("pink_heart_2", 32, 32, 0, 5, 12), "mark": (*SLAM, {"colours": PINK}), "jump": "fly"},
}
# Pictures that belong to no type but to certain moves or to every form.
SHARED = {
    "dust": ("speed_dust", 16, 16, 0, 3, 12), "smoke": ("gray_smoke", 32, 32, 0, 5, 12), "teeth": ("sharp_teeth", 64, 64, 0, 1, 1), "fist": ("hands_and_feet", 32, 32, 0, 1, 1), "notes": ("music_notes_2", 16, 16, 8, 4, 1, {"varied": True, "colours": PALE}),
    "eyes": ("small_red_eye", 8, 8, 0, 1, 1), "feather": ("white_feather", 32, 32, 0, 2, 5, {"varied": True}), "petals": ("petal", 16, 16, 0, 7, 12, LOOP),
}


# Moves that look different from the others of their type and form: every part named here replaces the one of the type, "icon"
# is the picture on cards and in lists. "form" is the one of the attack if it is not to follow from the rules, "himself": the user falls down in place of a picture. "colour" is the one of rings and of the ground, "count" how many run along with a ring. A function makes a picture out of others.
FLAME = ((112, 24, 0), (232, 72, 8), (255, 176, 40), (255, 248, 200)); AQUA = ((16, 56, 136), (32, 120, 224), (104, 200, 255), (240, 252, 255))
GREEN = ((16, 88, 32), (56, 176, 64), (152, 240, 112), (248, 255, 224)); GOLD = ((144, 88, 0), (224, 160, 0), (255, 216, 48), (255, 255, 224)); RED = ((104, 16, 24), (184, 24, 32), (240, 72, 64), (255, 220, 210)); SEA = ((16, 40, 112), (24, 72, 200), (72, 144, 248), (224, 240, 255))
WHITE = ((112, 112, 144), (168, 168, 200), (222, 222, 238), (255, 255, 255)); LILAC = ((58, 14, 84), (112, 32, 152), (168, 72, 208), (222, 142, 240)); CLOVER = ((16, 88, 32), (32, 136, 48), (80, 204, 72), (190, 250, 150))
STAR = ("gold_stars", 16, 16, 0, 1, 16)
SMALL_STARS = ("gold_stars", 8, 8, 4, 2, 7)
DUST = ("speed_dust", 16, 16, 0, 3, 12)
ORB = ("red_orb", 16, 16, 0, 1, 1)
MOVES = {
    "natural_gift": {"fly": ("small_ember", 32, 32, 1, 3, 14, {"loops": True, "colours": GREEN}), "trail": ("red_particles", 8, 8, 0, 5, 14, {"colours": GREEN}), "hit": ("fire_plume", 32, 32, 0, 5, 18, {"palette": "fire", "colours": GREEN}),
                     "icon": ("graphics/items/icons/cheri_berry.png", 24, 24, 0, 1, 1, {"palette": "graphics/items/icon_palettes/cheri_berry.pal"})},
    "spit_up": {"fly": ("yellow_star", 32, 32, 0, 1, 14, {"turns": (8, 360), "colours": LILAC}), "trail": (*SMALL_STARS, {"colours": LILAC}), "hit": ("hit", 32, 32, 0, 5, 20, {"colours": VIOLET}), "icon": ("yellow_star", 32, 32, 0, 1, 1, {"colours": LILAC})},
    "secret_power": {"fly": lambda picture: stars(picture, CLOVER), "trail": (*SMALL_STARS, {"colours": CLOVER}), "hit": ("hit", 32, 32, 0, 5, 20, {"colours": GREEN}), "icon": lambda picture: stars(picture, CLOVER)},
    "present": {"fly": lambda picture: gift(picture), "trail": (*SMALL_STARS, {"colours": RED}), "icon": lambda picture: gift(picture)},
    "hidden_power": {"form": "quake", "wave": (*ORB, {"loops": True, "colours": GREEN}), "hit": ("hit", 32, 32, 0, 5, 20, {"colours": GREEN}), "trail": (*BALLS, {"colours": GREEN}), "icon": (*ORB, {"colours": GREEN}), "colour": "58c850"},
    "weather_ball": {"fly": (*STAR, {"turns": (4, 72), "colours": WHITE}), "trail": (*SMALL_STARS, {"colours": WHITE}), "hit": ("hit", 32, 32, 0, 5, 20, {"colours": WHITE}), "icon": (*STAR, {"colours": WHITE})},
    "feint": {"form": "slash", "mark": ("red_fist", 32, 32, 0, 1, 1, {"palette": "humanoid_foot", "colours": WHITE}), "icon": ("red_fist", 32, 32, 0, 1, 1, {"palette": "humanoid_foot", "colours": WHITE})},
    "pay_day": {"form": "fan", "fan": ("coin", 16, 16, 0, 0, 8, {"pick": (3, 2), "loops": True}), "icon": ("coin", 16, 16, 3, 1, 1)},
    "razor_wind": {"fan": lambda picture: whirls(picture), "trail": ("air_slash", 16, 16, 1, 2, 9), "hit": ("air_slash", 16, 16, 0, 3, 14), "icon": lambda picture: (whirls(picture)[0][:1], 1, 1), "colour": "b0d0f0"},
    "terrain_pulse": {"form": "shot", "fly": (*ORB, {"colours": GOLD}), "trail": (*BALLS, {"colours": GOLD}), "icon": (*ORB, {"colours": GOLD})},
    "tri_attack": {"form": "shot", "fly": lambda picture: trio(picture), "trail": ("gray_orb", 8, 8, 1, 1, 9, {"colours": RED, "then": [("gray_orb", 8, 8, 1, 1, 9, {"colours": SEA}), ("gray_orb", 8, 8, 2, 1, 9, {"colours": GOLD})]}), "icon": lambda picture: (trio(picture)[0][:1], 1, 1)},
    "judgment": {"form": "impact", "fall": lambda _picture: sword(), "icon": lambda _picture: sword()},
    "revelation_dance": {"form": "quake", "wave": ("music_notes_2", 16, 16, 8, 4, 1, {"varied": True}), "hit": ("hit", 32, 32, 0, 5, 20), "icon": ("music_notes_2", 16, 16, 9, 1, 1), "colour": "f8c830"},
    "fury_attack": {"jump": ("horn_hit", 32, 32, 0, 1, 1, {"points": -45}), "icon": ("horn_hit", 32, 32, 0, 1, 1)},
    "tail_slap": {"form": "fan", "fan": lambda _picture: tails(), "icon": lambda _picture: ([tail(-math.pi / 4, .5)], 1, 1)},
    "population_bomb": {"count": 3, "jump": lambda picture: mice(picture, 14), "icon": lambda picture: (mice(picture, 32)[0][:1], 1, 1)},
    "egg_bomb": {"fall": ("breaking_egg", 32, 32, 0, 1, 1), "lie": ("breaking_egg", 32, 32, 2, 1, 1), "icon": ("breaking_egg", 32, 32, 0, 1, 1)},
    "techno_blast": {"fall": (*ORBS, {"varied": True, "colours": LILAC}), "burst": ("explosion_2", 32, 32, 0, 6, 14, {"colours": VIOLET}), "wave": ("explosion_2", 32, 32, 0, 6, 12, {"colours": VIOLET}), "hit": ("hit", 32, 32, 0, 5, 20, {"colours": VIOLET}),
                     "trail": (*SMALL_STARS, {"colours": LILAC}), "icon": ("explosion_2", 32, 32, 2, 1, 1, {"colours": VIOLET}), "colour": "b050d0"},
    "tera_starstorm": {"fall": lambda picture: shower(picture), "trail": SMALL_STARS, "icon": lambda picture: (shower(picture)[0][:1], 1, 1), "colour": "f8d048"},
    "uproar": {"wave": ("jagged_music_note", 32, 32, 0, 2, 1, {"varied": True}), "count": 9, "icon": lambda picture: heap(picture, 40, 34, (("jagged_music_note", 32, 0, -5, 0), ("jagged_music_note", 32, 1, 12, 2)))},
    "round": {"wave": lambda picture: note(picture), "count": 7, "icon": lambda picture: note(picture)},
    "hyper_voice": {"wave": ("music_notes_2", 16, 16, 0, 0, 1, {"varied": True, "pick": (2, 9, 3, 8, 0, 10, 1, 11)}), "count": 24,
                    "icon": lambda picture: heap(picture, 36, 36, (("music_notes_2", 16, 2, 0, 0), ("music_notes_2", 16, 9, 13, 5), ("music_notes_2", 16, 11, 20, -2), ("music_notes_2", 16, 8, 2, 17), ("music_notes_2", 16, 3, 11, 19), ("music_notes_2", 16, 1, 24, 16)))},
    "snore": {"wave": ("snore_z", 32, 32, 0, 1, 1, {"varied": True, "then": [("z", 16, 16, 1, 1, 1, {"colours": GLOOM}), ("z", 16, 16, 0, 1, 1, {"colours": GLOOM})]}), "count": 15,
              "icon": lambda picture: heap(picture, 48, 40, (("z", 16, 0, -2, 25, GLOOM), ("z", 16, 1, 6, 17, GLOOM), ("snore_z", 32, 0, 16, 0))), "colour": "9880c0"},
    "bind": {"lie": lambda _picture: coils(True), "icon": ("purple_chain", 64, 32, 1, 1, 1, {"colours": STEELY})},
    "wrap": {"lie": lambda _picture: coils(False), "icon": lambda _picture: ([coil(13, False, 3, True)], 1, 1)},
    "thrash": {"orbit": ("red_fist", 32, 32, 0, 1, 1, {"varied": True, "then": [("humanoid_foot", 32, 32, 0, 1, 1)]}), "trail": DUST, "hit": SLAM, "icon": lambda picture: heap(picture, 44, 36, (("humanoid_foot", 32, 0, 14, 0), ("red_fist", 32, 0, -2, 4)))},
    "rapid_spin": {"orbit": ("air_slash", 16, 16, 0, 1, 1, {"points": 0}), "area": ("rapid_spin", 32, 16, 0, 2, 14, LOOP), "trail": DUST, "icon": ("rapid_spin", 32, 48, 0, 1, 1)},
    "body_slam": {"form": "impact", "himself": True, "burst": ("gray_smoke", 32, 32, 0, 5, 11), "wave": ("gray_smoke", 32, 32, 0, 5, 14), "trail": DUST, "icon": ("graphics/pokemon/snorlax/overworld.png", 32, 32, 0, 1, 1, {"palette": "graphics/pokemon/snorlax/overworld_normal.pal"})},
    "mega_punch": {"form": "shot", "fly": ("red_fist", 32, 32, 0, 1, 1), "trail": DUST, "hit": SLAM, "icon": ("red_fist", 32, 32, 0, 1, 1)},
    "mega_kick": {"form": "shot", "fly": ("humanoid_foot", 32, 32, 0, 1, 1), "trail": DUST, "hit": SLAM, "icon": ("humanoid_foot", 32, 32, 0, 1, 1)},
    "double_hit": {"icon": ("tag_hand", 32, 32, 0, 1, 1)},
}


def stars(picture, colours):
    """A large star with two small ones around it, which twinkle by turns."""
    im = recoloured(picture(SPRITES + "gold_stars.png", None, "Attacken-Effekte"), colours); across = im.width // 8; cells = []
    def small(i): return im.crop((i % across * 8, i // across * 8, i % across * 8 + 8, i // across * 8 + 8))
    for first, second in ((4, 5), (5, 4)): c = Image.new("RGBA", (24, 24)); c.alpha_composite(im.crop((0, 0, 16, 16)), (0, 6)); c.alpha_composite(small(first), (15, 1)); c.alpha_composite(small(second), (15, 16)); cells.append(c)
    return cells, 1, 6, True


def whirls(picture, colours=AIR):
    """The upper half of the whirlwind at half its size and narrow at its foot, and mirrored, so that it turns."""
    large = picture(SPRITES + "gust.png", None, "Attacken-Effekte").crop((0, 0, 32, 32)); a = large.load(); c = Image.new("RGBA", (16, 16)); b = c.load()
    for y in range(16):
        for x in range(16):
            across = round(16 + (x - 7.5) * 2 / (1 - .6 * y / 15) - .5)
            seen = [p for p in (a[across + i, y * 2 + j] for i in (0, 1) for j in (0, 1) if 0 <= across + i < 32) if p[3]]
            if len(seen) > 1: b[x, y] = tuple(sum(p[i] for p in seen) // len(seen) for i in range(3)) + (255,)
    c = recoloured(c, (colours[0], *colours)); return [c, c.transpose(Image.FLIP_LEFT_RIGHT)], 1, 10, True


# Drawn like the items, with a dark line and the light from the left: W S M D steel, Y G B gold, R P handle.
SWORD = (".....111.....", "....1YGB1....", "....1GBB1....", ".....111.....", ".....1R1.....", ".....1P1.....", ".....1R1.....", ".....1P1.....", ".11111111111.", "1YYGGYGBGGBB1", "1GBB1GBB1BBB1", ".11111111111.",
         *["...1WSMDD1..."] * 9, "....1WSD1....", "....1WMD1....", ".....1M1.....", "......1......")
SWORD_COLOURS = {"1": (49, 49, 49), "W": (255, 255, 255), "S": (222, 228, 240), "M": (178, 188, 212), "D": (132, 142, 168), "Y": (255, 240, 136), "G": (248, 200, 48), "B": (192, 128, 24), "R": (168, 48, 64), "P": (112, 24, 48)}


def sword():
    """A sword that points down, about as tall as a Pokémon."""
    im = Image.new("RGBA", (13, len(SWORD))); b = im.load()
    for y, row in enumerate(SWORD):
        for x, c in enumerate(row):
            if c != ".": b[x, y] = (*SWORD_COLOURS[c], 255)
    return [im], 1, 1


def tail(angle, bend):
    """A bushy brown tail with a light tip that points along the angle, drawn like the items: a dark line and light from above."""
    c, s = math.cos(angle), math.sin(angle); spots = []
    for i in range(41):
        t = i / 40; along = -11 + 22 * t; aside = bend * 5 * math.sin(t * math.pi * 1.35 - .5); r = 1.3 + 4.2 * math.sin(math.pi * min(1, t * .98) ** 1.5) ** .8
        spots.append((along * c - aside * s, along * s + aside * c, r, t))
    def fur(x, y):
        inside = [(math.hypot(x - px, y - py) / r, px, py, r, t) for px, py, r, t in spots if math.hypot(x - px, y - py) <= r]
        if not inside: return None
        _, px, py, r, t = min(inside); lit = ((px - x) * .5 + (py - y) * .85) / r; tip = t + .05 * math.sin((x * s - y * c) * 2.4) > .66
        shades = ((214, 190, 160), (244, 228, 200), (255, 252, 240)) if tip else ((122, 78, 46), (176, 122, 72), (222, 172, 112))
        return (*shades[0 if lit < -.3 else 1 if lit < .32 else 2], 255)
    def colour(x, y): return fur(x, y) or ((49, 40, 40, 255) if any(fur(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) else None)
    return grid(32, colour)


def tails():
    """It swings while it flies, in eight directions."""
    return [tail(math.tau * i / 8, bend) for i in range(8) for bend in (-1, 0, 1, 0)], 8, 12, True


def note(picture):
    """The pink note with a darker edge, so that a single one can be seen."""
    im = picture(SPRITES + "music_notes.png", None, "Attacken-Effekte").crop((0, 0, 16, 16)); c = Image.new("RGBA", (18, 18)); shape = Image.new("RGBA", im.size); shape.paste((*PINK[0], 255), (0, 0), im.getchannel("A"))
    for x, y in ((0, 1), (2, 1), (1, 0), (1, 2)): c.alpha_composite(shape, (x, y))
    c.alpha_composite(im, (1, 1)); return [c], 1, 1, False, True  # varied: never mirrored


def coil(wide, chain, bands=2, closed=False):
    """What winds around somebody: the body of a snake or a chain. Only the front half, because the other one is behind him, or all of it for the icon."""
    im = Image.new("RGBA", (30, 26)); b = im.load(); flat = 4.5
    shades = ((49, 49, 60), (120, 130, 156), (188, 198, 216), (250, 252, 255)) if chain else ((72, 52, 40), (176, 136, 88), (228, 196, 144), (255, 240, 208))
    def dot(x, y, c):
        if 0 <= x < 30 and 0 <= y < 26: b[x, y] = (*c, 255)
    for half in ((-1, 1) if closed else (1,)):
        for band in range(bands):
            middle = 13 + (band - (bands - 1) / 2) * 7; points = []
            for i in range(121):
                angle = math.pi * i / 120 * half; points.append((15 + wide * math.cos(angle), middle + flat * math.sin(angle) + (wide * math.cos(angle)) * .12, i))
            for x, y, i in points:
                for d in range(-2, 4):
                    link = chain and int(i / 120 * wide * 1.1) % 2
                    if chain and link and d not in (0, 1): continue
                    c = shades[0] if d in (-2, 3) or chain and not link and d in (0, 1) and int(i / 120 * wide * 5.5) % 5 == 2 else shades[3] if d == -1 else shades[2] if d < 1 else shades[1]
                    if b[int(x), int(y + d)][3] == 0 if d in (-2, 3) and 0 <= y + d < 26 and 0 <= x < 30 else True: dot(int(x), int(y + d), c)
    return im


def coils(chain):
    """It tightens and gives way again."""
    return [coil(wide, chain) for wide in (13, 12, 11, 12)], 1, 7, True


def coins(picture):
    """Several coins that fall together and turn."""
    return [heap(picture, 36, 38, [("coin", 16, (i + turn) % 2 + 2, x, y) for i, (x, y) in enumerate(((2, 0), (18, 5), (7, 14), (20, 21), (0, 22)))])[0][0] for turn in (0, 1)], 1, 8, True


def blast(picture):
    """The sign for fire out of flames: one in the middle and five around it."""
    flame = picture(SPRITES + "small_ember.png", None, "Attacken-Effekte").crop((0, 64, 32, 96)); c = Image.new("RGBA", (46, 48)); box = flame.getbbox(); flame = flame.crop(box); flame = flame.resize((14, 16), Image.BOX).point([*range(256)] * 3 + [255 if a > 127 else 0 for a in range(256)])
    for x, y in ((16, 0), (1, 11), (31, 11), (16, 15), (6, 30), (26, 30)): c.alpha_composite(flame, (x, y))
    return [c, c.transpose(Image.FLIP_LEFT_RIGHT)], 1, 8, True


def heap(picture, w, h, pieces):
    """One picture out of several: (file, size, number, x, y) and colours if needed."""
    c = Image.new("RGBA", (w, h))
    for file, size, number, x, y, *colours in pieces:
        im = picture(SPRITES + file + ".png", None, "Attacken-Effekte").crop((0, number * size, size, number * size + size)); im = recoloured(im, colours[0]) if colours else im
        layer = Image.new("RGBA", (w, h)); layer.paste(im, (x, y)); c.alpha_composite(layer)
    return [c], 1, 1


def shower(picture):
    """Stars in three colours that fall together and twinkle by turns."""
    im = picture(SPRITES + "gold_stars.png", None, "Attacken-Effekte"); large = im.crop((0, 0, 16, 16)); across = im.width // 8; cells = []
    def small(i): return im.crop((i % across * 8, i // across * 8, i % across * 8 + 8, i // across * 8 + 8))
    for turn in (0, 1):
        c = Image.new("RGBA", (40, 40))
        for x, y, colours in ((2, 2, SEA), (22, 6, PINK), (11, 21, None)): c.alpha_composite(recoloured(large, colours) if colours else large, (x, y))
        for i, (x, y, colours) in enumerate(((18, 0, None), (0, 22, PINK), (31, 24, SEA), (4, 32, None))): c.alpha_composite(recoloured(small(4 + (i + turn) % 2), colours or GOLD), (x, y))
        cells.append(c)
    return cells, 1, 8, True


def mice(picture, wide):
    """The first of the two mice that make a Zwieps, or both, in the two steps of their walk."""
    im = picture("graphics/pokemon/tandemaus/overworld.png", "graphics/pokemon/tandemaus/overworld_normal.pal", "Attacken-Effekte"); left = 1 if wide < 32 else 0
    return [im.crop((i * 32 + left, 0, i * 32 + left + wide, 32)) for i in (0, 1)], 1, 9, True


def trio(picture):
    """A red, a blue and a yellow ball that circle each other."""
    ball = picture(SPRITES + "gray_orb.png", None, "Attacken-Effekte").crop((0, 0, 8, 8)); cells = []
    for turn in range(8):
        c = Image.new("RGBA", (22, 22))
        for i, colours in enumerate((RED, SEA, GOLD)): angle = math.tau * (i / 3 + turn / 8) - math.pi / 2; c.alpha_composite(recoloured(ball, colours), (round(7 + 5 * math.cos(angle)), round(7 + 5 * math.sin(angle))))
        cells.append(c)
    return cells, 1, 14, True


# The parcel of the items in white and red, and a bow for it: 1 dark line, 7 red, 8 dark red.
PAPER = {(246, 222, 131): (255, 255, 255), (205, 180, 90): (226, 226, 238), (148, 123, 32): (180, 180, 204), (115, 90, 16): (140, 140, 170), (115, 115, 24): (120, 16, 24), (197, 197, 82): (232, 64, 56), (164, 164, 49): (184, 32, 40), (205, 82, 16): (184, 32, 40)}
BOW = ("..111...111.", ".17771.17771", ".17887178871", ".17771877771", "..111787111.", "...1781871..", "...171.171..", "....1...1...")


def gift(picture):
    """A white parcel with a red bow."""
    im = picture("graphics/items/icons/parcel.png", "graphics/items/icon_palettes/parcel.pal", "Attacken-Effekte"); b = im.load(); colours = {"1": (49, 49, 49, 255), "7": (232, 64, 56, 255), "8": (184, 32, 40, 255)}
    for y in range(im.height):
        for x in range(im.width): b[x, y] = (*PAPER.get(b[x, y][:3], b[x, y][:3]), b[x, y][3])
    for y, row in enumerate(BOW):
        for x, c in enumerate(row):
            if c in colours: b[x + 5, y + 1] = colours[c]
    return [im], 1, 1


def recoloured(im, colours):
    """The same picture in a row of colours, by brightness."""
    def pick(c):
        t = (c[0] * .3 + c[1] * .59 + c[2] * .11) / 255 * (len(colours) - 1); i = min(int(t), len(colours) - 2); return tuple(round(a + (b - a) * (t - i)) for a, b in zip(colours[i], colours[i + 1])) + (c[3],)
    table = {c: pick(c) if c[3] else (0, 0, 0, 0) for _, c in im.getcolors(4096)}; return Image.frombytes("RGBA", im.size, b"".join(bytes(table[c]) for c in zip(*[iter(im.tobytes())] * 4)))


def doubled(im):
    """Twice as large without blur and without steps in diagonals (Scale2x)."""
    w, h = im.size; a = im.load(); out = Image.new("RGBA", (w * 2, h * 2)); b = out.load()
    for y in range(h):
        for x in range(w):
            c = a[x, y]; up, down, left, right = a[x, max(y - 1, 0)], a[x, min(y + 1, h - 1)], a[max(x - 1, 0), y], a[min(x + 1, w - 1), y]; free = up != down and left != right
            b[x * 2, y * 2] = left if free and left == up else c; b[x * 2 + 1, y * 2] = right if free and up == right else c; b[x * 2, y * 2 + 1] = left if free and left == down else c; b[x * 2 + 1, y * 2 + 1] = right if free and down == right else c
    return out


def halved(im):
    return im.resize((im.width // 2, im.height // 2), Image.BOX).point([*range(256)] * 3 + [255 if a > 127 else 0 for a in range(256)])


def turned(im, angles):
    """Pixel pictures turned clockwise by each of the angles: enlarged eight times, turned, and the most common colour of each 8 x 8 pixels."""
    side = max(im.size); square = Image.new("RGBA", (side, side)); square.paste(im, ((side - im.width) // 2, (side - im.height) // 2)); large = None; out = []
    for angle in angles:
        if angle % 90 == 0: out.append(square.rotate(-angle)); continue
        large = large or doubled(doubled(doubled(square))); t = large.rotate(-angle, Image.NEAREST); small = Image.new("RGBA", (side, side))
        b = small.load()
        for y in range(side):
            for x in range(side): b[x, y] = max(t.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8)).getcolors())[1]
        out.append(small)
    return out


def centred(cells):
    """All cells in the size of the largest one."""
    w, h = max(c.width for c in cells), max(c.height for c in cells); out = []
    for c in cells: big = Image.new("RGBA", (w, h)); big.paste(c, ((w - c.width) // 2, (h - c.height) // 2)); out.append(big)
    return out


def trimmed(cells):
    """Cuts off empty edges, the same on both sides, so that the middle of a picture stays its middle. Also how far it reaches below it."""
    boxes = [b for b in (c.getbbox() for c in cells) if b]; w, h = cells[0].size
    across = max(max(w / 2 - b[0], b[2] - w / 2) for b in boxes); down = max(max(h / 2 - b[1], b[3] - h / 2) for b in boxes); x, y = int(w / 2 - math.ceil(across)), int(h / 2 - math.ceil(down))
    return [c.crop((x, y, w - x, h - y)) for c in cells], round(max(b[3] for b in boxes) - h / 2)


def pictures(picture, spec):
    """The cells of one line of a table: (cells, directions, pictures per second, options)."""
    file, w, h, first, count, speed, *more = spec; o = more[0] if more else {}; palette = o.get("palette"); im = picture(file if "/" in file else SPRITES + file + ".png", palette if palette and "/" in palette else palette and SPRITES + palette, "Attacken-Effekte"); across = im.width // w
    def cell(i): return im.crop((i % across * w, i // across * h, i % across * w + w, i // across * h + h))
    if "groups" in o:
        cells = []
        for group in o["groups"]:
            c = Image.new("RGBA", (24, h))
            for i, x, y in group: c.alpha_composite(cell(i), (x, y))
            cells.append(c)
    else: cells = [cell(i) for i in o.get("pick", range(first, first + count))]
    if "half" in o: cells = [halved(c) for c in cells]
    if "colours" in o: cells = [recoloured(c, o["colours"]) for c in cells]
    if "angle" in o: cells = [turned(c, [o["angle"]])[0] for c in cells]
    for other in o.get("then", ()): cells += pictures(picture, other)[0]
    cells = centred(cells); directions = 1
    if "turns" in o: n, degrees = o["turns"]; cells = [t for c in cells for t in turned(c, [degrees * i / n for i in range(n)])]
    if "points" in o: directions = DIRECTIONS; ways = [turned(c, [360 * i / directions - o["points"] for i in range(directions)]) for c in cells]; cells = [way[i] for i in range(directions) for way in ways]
    return cells, directions, speed, o


# Which parts make the best icon of a form, the first one that suits: whole on a card, not tiny and not dark on dark.
ICONS = {"quake": "wave area hit", "chain": "jump hit", "pool": "lie area hit", "orbit": "orbit fan fly hit", "rush": "hit mark", "slash": "mark hit",
         "fan": "fan fly hit", "impact": "fall burst hit", "beam": "area burst orbit hit", "shot": "fly jump hit"}
ICON_MOST, ICON_LEAST = 50, 12  # pixels


def icon(sheet, parts, liked):
    """The place in the sheet of the picture that shows an attack on cards and in lists: the fullest one of the first part that suits."""
    for use in liked.split():
        p, best = parts[use], (0, None)
        for i in range(p["frames"]):
            x = p["x"] + i * p["w"]; cell = sheet.crop((x, p["y"], x + p["w"], p["y"] + p["h"])); box = cell.getbbox()
            if not box or not ICON_LEAST <= max(box[2] - box[0], box[3] - box[1]) <= ICON_MOST: continue
            seen = Image.new("RGBA", cell.size, (0, 0, 0, 255)); seen.alpha_composite(cell); bright = sum(seen.convert("L").histogram()[80:])
            if bright > max(best[0], 40): best = (bright, [x + box[0], p["y"] + box[1], box[2] - box[0], box[3] - box[1]])
        if best[1]: return best[1]
    raise SystemExit(f"no icon among {liked}")


def entry(cells, directions, speed, loops=False, varied=False):
    """One row of pictures and what the game has to know about it."""
    cells, foot = trimmed(cells); w, h = cells[0].size; strip = Image.new("RGBA", (w * len(cells), h))
    for i, c in enumerate(cells): strip.paste(c, (i * w, 0))
    return strip, {"w": w, "h": h, "frames": len(cells) // directions, "directions": directions, "speed": speed, "loops": loops, "varied": varied, "foot": foot}


KEPT = ("form", "himself", "colour", "count")  # what is not a picture


def all_moves(picture):
    """MOVES and the table of move_looks.py, which leaves out what looks like its type."""
    made = {"whirls": whirls, "sword": sword, "coins": coins, "blast": blast, "heap": heap, "spikes": lambda colours: ("ice_spikes", 8, 16, 0, 0, 14, {"colours": colours, "groups": SPIKES})}
    found = dict(MOVES)
    for kind, moves in move_looks.looks(lambda file: picture(SPRITES + file + ".png", None, "Attacken-Effekte").width, {name: value for name, value in globals().items() if name.isupper()}, made).items():
        for move, uses in moves.items():
            if move in found: raise SystemExit(f"{move} is there twice")
            main = uses.get(move_looks.MAIN[uses["form"]])
            found[move] = {**uses, "icon": lambda picture, shown=uses.get("icon", main): first_of(picture, shown)} if main or "icon" in uses else uses
    return found


def first_of(picture, spec):
    """The fullest cell of a picture, not turned, for the icon. Three of them if it is tiny, half as large if it does not fit."""
    if callable(spec): cells = spec(picture)[0]
    else: cells = pictures(picture, (*spec[:6], {k: v for k, v in (spec[6] if len(spec) > 6 else {}).items() if k not in ("points", "turns", "then")}))[0]
    best = max(cells, key=lambda c: sum(c.getchannel("A").histogram()[128:])); best = best.crop(best.getbbox()); w, h = best.size
    if max(w, h) > ICON_MOST: return [halved(best)], 1, 1
    if max(w, h) >= ICON_LEAST: return [best], 1, 1
    three = Image.new("RGBA", (round(w * 2.3), round(h * 2.3)))
    for x, y in ((0, .5), (1.2, 0), (.9, 1.3)): three.alpha_composite(best, (round(x * w), round(y * h)))
    return [three], 1, 1


def build(picture, save, out):
    """picture(file, palette, what) reads one picture of the sources, save(picture, name) writes one into assets."""
    def make(spec): cells, directions, speed, o = pictures(picture, spec); return entry(cells, directions, speed, o.get("loops", False) or "turns" in o, o.get("varied", False))
    made, moves = {}, all_moves(picture)
    for kind, uses in TABLE.items():
        for use in PARTS: spec = uses[use]; made[kind, use] = make(uses[spec] if isinstance(spec, str) else spec)
    for name, spec in SHARED.items(): made["shared", name] = make(spec)
    for move, uses in moves.items():
        for use, spec in uses.items():
            if use not in KEPT: made["move " + move, use] = entry(*spec(picture)) if callable(spec) else make(spec)
    for (who, use), drawing in attack_art.pictures().items():
        key = (who if who in TABLE or who.startswith("move ") else "move " + who, use)  # Psychic is a type and a move
        if key not in made: raise SystemExit(f"attack_art.py draws {who}, {use}, which no attack shows")
        made[key] = entry(*drawing)
    for move, drawing in attack_art.icons().items():
        if ("move " + move, "icon") not in made: raise SystemExit(f"attack_art.py draws an icon for {move}, which has none of its own")
        made["move " + move, "icon"] = entry([drawing], 1, 1)
    for name, drawing in drawings().items(): made["shared", name] = entry(*drawing)
    for name, font, w, h in (("digits", "latin_small", 4, 7), ("digits_large", "latin_normal", 5, 9)): made["shared", name] = entry(digits(picture(f"graphics/fonts/{font}.png", None, None), w, h), 1, 1, False, True)
    strips = {(s.size, s.tobytes()): s for s, _ in made.values()}; places, x, y, high, data = {}, 0, 0, 0, {kind: {} for kind, _ in made}
    for key, strip in sorted(strips.items(), key=lambda s: (-s[1].height, -s[1].width, s[0])):      # rows of falling height, every picture only once
        if x + strip.width > WIDTH: x, y, high = 0, y + high, 0
        places[key] = (x, y); x += strip.width; high = max(high, strip.height)
    sheet = Image.new("RGBA", (WIDTH, y + high))
    for key, strip in strips.items(): sheet.paste(strip, places[key])
    for (kind, use), (strip, values) in made.items(): x, y = places[strip.size, strip.tobytes()]; data[kind][use] = {"x": x, "y": y, **values}
    own = {move: data.pop("move " + move, {}) for move in moves}
    for move, uses in own.items():
        uses.update({use: moves[move][use] for use in KEPT if use in moves[move]})
        if "icon" not in uses: continue
        shown = uses["icon"]; box = sheet.crop((shown["x"], shown["y"], shown["x"] + shown["w"], shown["y"] + shown["h"])).getbbox(); uses["icon"] = [shown["x"] + box[0], shown["y"] + box[1], box[2] - box[0], box[3] - box[1]]
        if not ICON_LEAST <= max(uses["icon"][2:]) <= ICON_MOST: raise SystemExit(f"icon of {move} is too large or too small: {uses['icon'][2:]}")
    icons = {kind: {form: icon(sheet, data[kind], liked) for form, liked in ICONS.items()} for kind in TABLE}
    save(sheet, "effects/types.png")
    with open(out + "effects/types.json", "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(f'"{kind}":{json.dumps(uses, separators=(",", ":"))}' for kind, uses in {**data, "icons": icons, "moves": own}.items()) + "\n}\n")
    second_colours.main()
    print(f"{len(made)} attack pictures, {len(strips)} different ones, sheet {sheet.width}x{sheet.height}")


# Drawn here, because the sources have nothing like it. White and grey pictures get the colour of the type in the game.
def grid(side, colour):
    """A picture out of colour(x, y), measured from its middle. None stays empty."""
    im = Image.new("RGBA", (side, side)); b = im.load()
    for y in range(side):
        for x in range(side): b[x, y] = colour(x + .5 - side / 2, y + .5 - side / 2) or (0, 0, 0, 0)
    return im


def noise(*numbers):
    """Between 0 and 1, always the same for the same numbers."""
    n = 0
    for v in numbers: n = (n * 73856093 ^ int(v) * 19349663 ^ 0x9E3779B9) & 0xFFFFFFFF
    n ^= n >> 15; n = n * 0x2C1B3C6D & 0xFFFFFFFF; n ^= n >> 12; return (n & 0xFFFF) / 65536


def arc(angle, bend, long, side):
    """A piece of a ring, two pixels thick, its light side outside. `bend`: radius of the ring it fits best."""
    c, s = math.cos(angle), math.sin(angle)
    def colour(x, y):
        out, aside = x * c + y * s + bend, y * c - x * s; r = math.hypot(out, aside)
        return None if abs(aside) > long / 2 else (255, 255, 255, 255) if bend <= r < bend + 1.05 else (178, 178, 188, 215) if bend - 1.1 <= r < bend else None
    return grid(side, colour)


def line(angle, wide):
    """A piece of a beam, sixteen pixels long in the direction it mainly runs, so that pieces join without a gap: white in the middle and darker at the edges."""
    c, s = math.cos(angle), math.sin(angle); flat = abs(c) >= abs(s); slope = s / c if flat else c / s
    def colour(x, y):
        along, aside = (math.floor(x), math.floor(y)) if flat else (math.floor(y), math.floor(x)); off = abs(aside - math.floor((along + .5) * slope))
        return None if not -8 <= along < 8 or off > wide else (255, 255, 255, 255) if off < wide else (170, 170, 180, 190)
    return grid(16 + 2 * wide + 2, colour)


def bolt(angle, age):
    """A piece of lightning, thick and white at first, then yellow, then a thin orange line, like the lightning of the games."""
    c, s = math.cos(angle), math.sin(angle); white, yellow, orange = ((.62, 1.5, 2.3), (0, 1.0, 1.75), (0, 0, .62))[age]
    def colour(x, y):
        along, side = x * c + y * s, y * c - x * s; d = math.hypot(max(0, abs(along) - 4.6), side)
        return (255, 255, 255, 255) if d < white else (238, 246, 40, 255) if d < yellow else (230, 148, 0, 255) if d < orange else None
    return grid(16, colour)


def shadow(wide):
    return grid(wide, lambda x, y: (16, 20, 32, 104) if math.hypot(x / (wide / 2), y / (wide * .21 + .6)) <= 1 else None)


def puddle(radius):
    """Ground covered by something, with an uneven edge. Seen from above a little flat."""
    def colour(x, y):
        angle = math.atan2(y, x); edge = radius * (.95 + .045 * math.sin(angle * 3 + 1.7) + .035 * math.sin(angle * 5 + radius)); gap = edge - math.hypot(x, y / .88)
        if gap < 0: return None
        if gap < 1.25: return (255, 255, 255, 235)
        if gap < 2.4: return (176, 176, 186, 200)
        return (214, 214, 224, 165) if noise(x // 5 + 40, y // 2 + 40, radius) > .9 else (134, 134, 146, 150)
    return grid(radius * 2 + 4, colour)


def crack(angle, kind):
    """A crack that runs outwards, dark with a light lower edge."""
    path = []; x = y = turn = 0.0; back = math.cos(angle) * 12, math.sin(angle) * 12
    for i in range(24):
        if i % 5 == 0: turn = (noise(i, kind, 3) - .5) * 1.7
        x += math.cos(angle + turn); y += math.sin(angle + turn); path.append((round(x - back[0]), round(y - back[1])))
        if i in (9, 16):
            side = angle + turn + (1.0 if (i + kind) % 2 else -1.0); path += [(round(x - back[0] + math.cos(side) * j), round(y - back[1] + math.sin(side) * j)) for j in range(1, 6)]
    thick = set(path) | {(px + 1, py) for px, py in path[2:16]}
    def colour(x, y):
        p = (round(x - .5), round(y - .5)); return (44, 32, 28, 225) if p in thick else (255, 240, 208, 90) if (p[0], p[1] - 1) in thick else None
    return grid(34, colour)


def dot(size):
    """Sparks of three sizes: a plus, four pixels, one pixel."""
    return grid(4, lambda x, y: (255, 255, 255, 255) if (abs(x) + abs(y) < 2.5 if size == 0 else abs(x) < 1 and abs(y) < 1 if size == 1 else 0 < x < 1 and 0 < y < 1) else None)


FIRST_LINE = {7: 4, 9: 2}                                                # where digits of this height begin in a field of the font


def digits(im, w, h):
    """0 to 9, ! and + of a font with a dark line around them, so that a number needs one picture for each digit."""
    cells = []
    for g in (*range(0xA1, 0xAC), 0x2E):
        glyph = im.crop((g % 16 * 16, g // 16 * 16, g % 16 * 16 + 16, g // 16 * 16 + 16)); shape = Image.frombytes("L", glyph.size, bytes(255 if c[:3] == (56, 56, 56) else 0 for c in zip(*[iter(glyph.tobytes())] * 4))); box = shape.getbbox(); left = box[0] - (w - box[2] + box[0]) // 2 if g in (0xAB, 0x2E) else 0
        shape = shape.crop((left, FIRST_LINE[h], left + w + (g == 0x2E), FIRST_LINE[h] + h)); cell = Image.new("RGBA", (w + 4, h + 3))
        for x, y in ((0, 1), (2, 1), (1, 0), (1, 2), (2, 2)): cell.paste((18, 22, 36, 255), (x, y), shape)
        cell.paste((255, 255, 255, 255), (1, 1), shape); cells.append(cell)
    return cells


def drawings():
    """name: (cells, directions, pictures per second, loops, varied)"""
    return {
        "arc": ([arc(math.tau * i / 32, 26, 13, 18) for i in range(32)], 32, 1), "arc_wide": ([arc(math.tau * i / 32, 68, 25, 28) for i in range(32)], 32, 1),
        "line": ([line(math.pi * i / 32, 1) for i in range(32)], 1, 1, False, True), "line_wide": ([line(math.pi * i / 32, 2) for i in range(32)], 1, 1, False, True), 
        "bolt": ([bolt(math.pi * i / 16, age) for i in range(16) for age in range(3)], 1, 1, False, True),
        "shadow": ([s for s in centred([shadow(w) for w in (8, 14, 20, 26, 32, 40, 48, 56)])], 1, 1, False, True), "puddle": (centred([puddle(r) for r in (10, 16, 20, 24, 28, 32, 36)]), 1, 1, False, True), "crack": ([crack(math.tau * i / 16, i % 3) for i in range(16)], 16, 1),
        "dot": ([dot(i) for i in range(3)], 1, 8),
    }
