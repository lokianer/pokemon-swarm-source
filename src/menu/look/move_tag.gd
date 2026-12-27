class_name MoveTag
extends RefCounted
## Says on a small slanted surface whether an attack is physical or special: red or blue, as in the games.

const HIGH: float = 11.0
const _EDGE: float = 4.0 # pixels beside the word
const _SURFACES: Dictionary[MoveRecord.Category, Color] = {
	MoveRecord.Category.PHYSICAL: Color("b8322a"), MoveRecord.Category.SPECIAL: Color("3f58c4"),
}
const _WORDS: Dictionary[MoveRecord.Category, Color] = {
	MoveRecord.Category.PHYSICAL: Color("ffe6d2"), MoveRecord.Category.SPECIAL: Color("e0eaff"),
}


static func word(category: MoveRecord.Category, is_short: bool = false) -> String:
	if category == MoveRecord.Category.SPECIAL:
		return Say.text("SPEZ") if is_short else Say.text("SPEZIAL")
	return Say.text("PHYS") if is_short else Say.text("PHYSISCH")


static func width(category: MoveRecord.Category, is_short: bool = false) -> float:
	return Lettering.width(Lettering.FINE, word(category, is_short)) + 2.0 * _EDGE


## `u` is its left end and `v` the base line of its word, both on the plane.
static func paint(on: CanvasItem, u: float, v: float, category: MoveRecord.Category, is_short: bool = false) -> void:
	Slant.fill(on, Rect2(u, v - 9.0, width(category, is_short), HIGH), _SURFACES[category])
	Lettering.write(on, Lettering.FINE, Slant.to_screen(u + _EDGE, v).floor(), word(category, is_short), _WORDS[category])


## The same behind a line of words that begins at `at` on the screen and is that long.
static func paint_behind(on: CanvasItem, at: Vector2, long: float, category: MoveRecord.Category, is_short: bool = false) -> void:
	var from: Vector2 = Slant.to_plane(at + Vector2(long, -long * Slant.RISE))
	paint(on, from.x, from.y, category, is_short)
