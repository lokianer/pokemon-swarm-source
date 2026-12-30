"""Part of attack_art.py: poison. Balls and crowns of venom, puddles that bubble, gas, barbs and a chain."""
import math, random
from PIL import Image
from attack_art import TAU, ball, over, ramp, soft
from attack_art_fire import clam, hand, sweep, teeth
from attack_art_shapes import aura, claws, cloud, cross, cut, dart, dots, framed, heap, loop, lump, one, ooze, painted, spin, streak, tear, turned
from attack_art_water import drop, flowing, put, splash, steam, tail
from fusion_art import Drawing

VENOM = "340848 7c1ca0 bc3cdc e878f8 fcc0ff ffffff"
MAGENTA = "4c0448 980c8c dc28c8 fc68ec ffb8fc ffffff"
GAS = "482060 8850a4 b884d0 dcb4ec f4e0fc ffffff"
CLEAR = "707498 a4a8c8 ccd0e8 e8ecfa fafcff ffffff"
SKIN = "38104c 7030a0 a85cd4 d090f0 ecc4ff fff4ff"
PURPLE = "280458 581cb0 8c3cf0 b878ff e0bcff ffffff"
SLUDGE = "300840 5c1484 9430b8 c45ce0 e8a4f8 fff0ff"
SHELL = "481c5c 8848a0 c088d4 e4b8f0 f8e4ff ffffff"


def filth(r, s, i, frames):
    """A ball of sludge with bubbles in it that swim around."""
    im = ball((s, s), r, SLUDGE, i, frames, 1.5, squash=1 - .05 * math.sin(TAU * i / frames)); c = ramp(SLUDGE); rng = random.Random(7)
    for k in range(5):
        a = TAU * (k / 5 + i / frames * (1 if k % 2 else -1) * .2) + k; d = r * (.35 + .1 * (k % 3)); b = ball((9, 9), 3.2 - .8 * (k % 2), [c[1], c[3], c[4], c[5]], swirl=0); im.alpha_composite(b, (round(s / 2 + math.cos(a) * d - 4.5), round(s / 2 + math.sin(a) * d - 4.5)))
    p = im.load(); [drop(p, (s, s), s / 2 + x * r, s / 2 + r + 1 + (i / frames * 4 + k * 2) % 4 - 1, c, 1) for k, x in enumerate((-.4, .3))]
    return im


def sludge(r, frames=6): s = round(2 * r + 12); return loop([filth(r, s, i, frames) for i in range(frames)], 11)


def chain(frames=6, s=62, links=8, around=.5):
    """Malignant Chain: links on a circle that fly around, wrapped in venom."""
    c = ramp("280828 582458 94489c cc84d4 f4c8f8 ffffff"); cells = []
    for i in range(frames):
        im = Image.new("RGBA", (s, s))
        for k in range(links):
            a = TAU * (i / frames + around * k / links); x, y = s / 2 + math.cos(a) * (s / 2 - 7), s / 2 + math.sin(a) * (s / 2 - 7) * .92; b = a + math.pi / 2; flat = k % 2; ca, sa = math.cos(b), math.sin(b); size = 1 if k < links - 1 else .8
            def shade(u, v): f, side = u * ca + v * sa, -u * sa + v * ca; q = math.hypot(f / (6.6 * size), side / (4.4 if not flat else 2.3) / size); return None if q > 1 or not flat and q < .42 else .55 - .1 * side - .05 * v + (.25 if .6 < q < .85 else 0)
            piece = painted(18, 18, shade, c); im.alpha_composite(piece, (max(0, min(s - 18, round(x - 9))), max(0, min(s - 18, round(y - 9)))))
        p = im.load(); g = ramp(VENOM)
        for k in range(4): a = TAU * (i / frames - .03 - .05 * k); [put(p, (s, s), s / 2 + math.cos(a) * (s / 2 - 7 + e), s / 2 + math.sin(a) * (s / 2 - 7 + e) * .92, g[4 - k // 3]) for e in (-3 + k % 3, 2 - k % 2)]
        cells.append(im)
    return loop(cells, 12)


def thorn(colours, w=32, h=22): return dart(colours, w, h, .36)


def pictures():
    orb, low, fly = flowing(6.4, MAGENTA), splash(VENOM, 6, big=.7), turned(streak(MAGENTA)); big = sludge(15)
    return {
        ("poison", "fly"): orb, ("poison", "orbit"): orb, ("mortal_spin", "orbit"): orb, ("poison", "hit"): splash(VENOM, 6, big=.64), ("poison", "burst"): low, ("poison", "wave"): low, ("gunk_shot", "hit"): low, ("sludge_wave", "wave"): low, ("poison", "area"): ooze(MAGENTA), ("poison", "trail"): dots(VENOM),
        ("poison", "fan"): fly, ("poison", "jump"): fly, ("poison", "fall"): big, ("sludge_bomb", "fall"): big, ("poison", "stream"): loop([framed(ball((14, 14), 5.6, MAGENTA), 16, 18), framed(tear(MAGENTA), 16, 18)], 8), ("poison", "lie"): ooze(VENOM), ("poison", "mark"): sweep(VENOM, 6, 46, 16, tongues=False),
        ("acid", "fan"): one(tear(MAGENTA)), ("acid_spray", "fly"): one(tear(MAGENTA)), ("barb_barrage", "fan"): one(thorn(PURPLE)), ("belch", "stream"): steam(GAS, 4), ("clear_smog", "lie"): cloud(CLEAR, 40, 20, ((-11, 2, 5), (10, 3, 4.6), (-3, -1, 6.4), (5, 1, 5), (-16, 4, 2.6), (16, 4, 2.6))), ("smog", "lie"): cloud(GAS),
        ("cross_poison", "mark"): one(cross(VENOM)), ("dire_claw", "mark"): claws(VENOM), ("gunk_shot", "fly"): sludge(10), ("malignant_chain", "fly"): chain(), ("mortal_spin", "area"): spin(VENOM), ("poison_jab", "mark"): aura(hand(SKIN), VENOM), ("poison_sting", "fly"): one(streak(MAGENTA)(0)), ("poison_tail", "mark"): tail(PURPLE),
        ("shell_side_arm", "fly"): one(cut(clam(SHELL, ramp(VENOM)[3]))), ("sludge", "fly"): loop([lump((18, 18), 6.6, VENOM, i, 6, 3, 7) for i in range(6)]), ("venoshock", "fly"): flowing(6.6, PURPLE),
    }


def icons():
    bite = teeth("38104c b078d0 f0d8fc ffffff"); drops = heap((40, 48), (bite, 0, -0), (tear(MAGENTA, 8, 11), 4, 33), (tear(MAGENTA, 8, 11), 28, 36)); three = heap((38, 36), (lump((20, 20), 8, VENOM, 0, 6, 3, 7), 0, 9), (lump((17, 17), 6.6, VENOM, 2, 6, 5, 7), 18, 0), (lump((17, 17), 6.4, VENOM, 4, 6, 8, 7), 17, 18))
    return {
        "acid": tear(MAGENTA, 24, 32), "acid_spray": heap((36, 34), (tear(MAGENTA, 16, 22), 0, 10), (tear(MAGENTA, 13, 18), 14, 0), (tear(MAGENTA, 11, 15), 23, 15)), "barb_barrage": heap((44, 34), (thorn(PURPLE, 28, 18), 0, 0), (thorn(PURPLE, 28, 18), 15, 16)), "belch": steam(GAS, 4)[0][2], "clear_smog": cloud(CLEAR, 46, 26, ((-13, 3, 6), (12, 4, 6), (-3, -2, 8), (6, 0, 6.4), (-18, 6, 3.4), (18, 6, 3.4)))[0][0], "smog": cloud(GAS, 42, 34, ((-9, 2, 7.6), (9, 3, 7.4), (-4, -6, 8), (6, -5, 7), (0, 5, 8)))[0][0],
        "cross_poison": cross(VENOM, 46, 32), "dire_claw": claws(VENOM)[0][1], "gunk_shot": filth(13, 38, 0, 6), "malignant_chain": chain(6, 50, 12, 1.0)[0][0], "mortal_spin": spin(VENOM, w=48, h=30)[0][0], "poison_fang": drops, "poison_jab": aura(hand(SKIN), VENOM)[0][1], "poison_sting": streak(MAGENTA, 40, 7, 34)(0), "poison_tail": tail(PURPLE)[0][2].crop((14, 4, 62, 54)),
        "shell_side_arm": clam(SHELL, ramp(VENOM)[3]), "sludge": three, "sludge_bomb": filth(17, 46, 1, 6), "sludge_wave": splash(VENOM, 6)[0][2], "venoshock": ball((32, 32), 13, PURPLE, swirl=1.3),
    }
