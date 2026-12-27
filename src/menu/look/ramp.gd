class_name Ramp
extends RefCounted
## The light of a type in six steps, from the dark of the surfaces to nearly white. Made in the OKLCH colour space, so that
## all types are equally bright: a change of the light is a change of colour and never a flash. MID fills large areas, so none
## of its channels is above 70 %: this is played in a dark room.

enum { INK, SHADE, DEEP, MID, LIGHT, GLOW }

const _ALL: Dictionary[PokeType.Kind, Array] = {
	PokeType.Kind.NORMAL: [Color("0f0a0f"), Color("23181d"), Color("4c3737"), Color("876b55"), Color("beaf96"), Color("f4f0e5")],
	PokeType.Kind.FIRE: [Color("19050a"), Color("330d14"), Color("6f181b"), Color("b13701"), Color("fda857"), Color("ffefca")],
	PokeType.Kind.WATER: [Color("0b0a1a"), Color("171835"), Color("283776"), Color("0458b0"), Color("3fbeff"), Color("d8f7fe")],
	PokeType.Kind.GRASS: [Color("000f11"), Color("012120"), Color("054936"), Color("02893d"), Color("9ccc74"), Color("edf5d5")],
	PokeType.Kind.ELECTRIC: [Color("17060e"), Color("310f13"), Color("662702"), Color("b1750e"), Color("f2ce55"), Color("f5f2cf")],
	PokeType.Kind.ICE: [Color("090b18"), Color("131b30"), Color("153f67"), Color("0a84a8"), Color("61d8e6"), Color("d5f8f9")],
	PokeType.Kind.FIGHTING: [Color("18050e"), Color("310d1c"), Color("6e1728"), Color("b21f23"), Color("fa874f"), Color("ffedd7")],
	PokeType.Kind.POISON: [Color("0f0819"), Color("221431"), Color("4f2967"), Color("913ea9"), Color("db89d8"), Color("ffe9f6")],
	PokeType.Kind.GROUND: [Color("150808"), Color("2b1511"), Color("5b301b"), Color("a3631f"), Color("d8b071"), Color("f8f0d9")],
	PokeType.Kind.FLYING: [Color("0c0a16"), Color("1a192d"), Color("353962"), Color("596fb2"), Color("90c3f8"), Color("ddf5ff")],
	PokeType.Kind.PSYCHIC: [Color("140615"), Color("2c0f27"), Color("681946"), Color("b0275b"), Color("fe949d"), Color("ffece2")],
	PokeType.Kind.BUG: [Color("00100d"), Color("002216"), Color("124a18"), Color("608a02"), Color("bac863"), Color("f2f3d3")],
	PokeType.Kind.ROCK: [Color("12090e"), Color("271619"), Color("53342a"), Color("8c663a"), Color("c0ac80"), Color("f5f0df")],
	PokeType.Kind.GHOST: [Color("0b0a1a"), Color("1b1634"), Color("402f71"), Color("6f42b2"), Color("c18eec"), Color("fee8ff")],
	PokeType.Kind.DRAGON: [Color("0b091b"), Color("181637"), Color("32317a"), Color("3b44b2"), Color("7caaff"), Color("dff4ff")],
	PokeType.Kind.DARK: [Color("0d0b11"), Color("1f1921"), Color("49373f"), Color("694948"), Color("a58c7f"), Color("f5efe5")],
	PokeType.Kind.STEEL: [Color("0c0c11"), Color("191b24"), Color("353d4d"), Color("627a93"), Color("a0bccd"), Color("e5f3f7")],
	PokeType.Kind.FAIRY: [Color("120813"), Color("271425"), Color("592a4b"), Color("b25d8a"), Color("fda7c6"), Color("ffebe7")],
}


static func of(type: PokeType.Kind) -> PackedColorArray:
	return PackedColorArray(_ALL[type])


## Readable on the dark surfaces, but quieter than the marked entry.
static func pale(ramp: PackedColorArray) -> Color:
	return ramp[SHADE].lerp(ramp[GLOW], 0.72)
