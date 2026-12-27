class_name Plate
extends RefCounted
## A word on a small slanted surface in a light of its own: a type, or that somebody is shiny.

const HIGH: float = 16.0
const GAP: float = 4.0

const _PAD: float = 7.0


static func width(word: String) -> float:
	return Lettering.width(Lettering.SMALL, word) + _PAD * 2.0


## `at` is the lower left corner of the word's line, `shown` how far the surface has opened. Says where the next one can lie.
static func paint(on: CanvasItem, at: Vector2, word: String, light: PackedColorArray, shown: float = 1.0) -> Vector2:
	var wide: float = width(word)
	Slant.fill(on, Rect2(Slant.to_plane(at) - Vector2(1.0, 13.0), Vector2(roundf(wide * shown), HIGH)), light[Ramp.MID])
	Lettering.write(on, Lettering.SMALL, (at + Vector2(_PAD, 0.0 - _PAD * Slant.RISE)).round(), word, light[Ramp.GLOW], light[Ramp.DEEP], 1, shown)
	return at + Vector2(wide + GAP, -(wide + GAP) * Slant.RISE)


static func paint_type(on: CanvasItem, at: Vector2, type: PokeType.Kind, shown: float = 1.0) -> Vector2:
	return paint(on, at, PokeType.title(type).to_upper(), Ramp.of(type), shown)
