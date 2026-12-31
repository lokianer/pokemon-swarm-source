class_name CoinMark
extends RefCounted
## A small coin and how many of them there are.

const SIDE: float = 7.0 # pixels

const _GAP: float = 2.0
const _EDGE: Color = Color("c08a28")
const _SHINE: Color = Color("fff2b0")


static func width(coins: int) -> float:
	return SIDE + _GAP + Lettering.width(Lettering.SMALL, str(coins))


## `at` is the right end of the base line. Gives back where it begins.
static func write_right(on: CanvasItem, at: Vector2, coins: int) -> float:
	var from: Vector2 = Vector2(at.x - width(coins), at.y - SIDE)
	for y: int in int(SIDE):
		var cut: float = [2.0, 1.0, 0.0, 0.0, 0.0, 1.0, 2.0][y]
		on.draw_rect(Rect2(from + Vector2(cut, y), Vector2(SIDE - 2.0 * cut, 1.0)), _EDGE)
		if y > 0 and y < SIDE - 1.0:
			on.draw_rect(Rect2(from + Vector2(cut + 1.0, y), Vector2(SIDE - 2.0 * cut - 2.0, 1.0)), Palette.GOLD)
	on.draw_rect(Rect2(from + Vector2(2, 2), Vector2(1, 3)), _SHINE)
	Lettering.write_right(on, Lettering.SMALL, at, str(coins), Palette.GOLD)
	return from.x
