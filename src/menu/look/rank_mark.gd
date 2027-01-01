class_name RankMark
extends RefCounted
## Small marks of whole pixels: a red heart for favourites, golden stars for the Prestige, and stars in bronze, silver and gold for
## attacks.

const LIGHT: Dictionary[MoveMastery.Rank, Color] = {
	MoveMastery.Rank.BRONZE: Color("d98a4a"), MoveMastery.Rank.SILVER: Color("dbe6f5"), MoveMastery.Rank.GOLD: Color("ffd84a"),
}
const HEART: Color = Color("ff5a6e")
const _INK: Color = Color("20182c")
const _ROWS: Array[Rect2] = [Rect2(0, -4, 1, 2), Rect2(-1, -2, 3, 1), Rect2(-4, -1, 9, 1), Rect2(-3, 0, 7, 1), Rect2(-2, 1, 5, 1), Rect2(-3, 2, 3, 1), Rect2(1, 2, 3, 1), Rect2(-3, 3, 1, 1), Rect2(3, 3, 1, 1)]
const _SMALL: Array[Rect2] = [Rect2(0, -2, 1, 5), Rect2(-1, -1, 3, 3), Rect2(-2, 0, 5, 1)]

const _HEART_ROWS: Array[Rect2] = [Rect2(-3, -3, 2, 1), Rect2(2, -3, 2, 1), Rect2(-4, -2, 4, 1), Rect2(1, -2, 4, 1), Rect2(-4, -1, 9, 2), Rect2(-3, 1, 7, 1), Rect2(-2, 2, 5, 1), Rect2(-1, 3, 3, 1), Rect2(0, 4, 1, 1)]


const CROWN: Color = Color("ffd84a")
const _CROWN_ROWS: Array[Rect2] = [Rect2(-4, -3, 1, 1), Rect2(0, -4, 1, 2), Rect2(4, -3, 1, 1), Rect2(-4, -2, 2, 1), Rect2(-1, -2, 3, 1), Rect2(3, -2, 2, 1), Rect2(-4, -1, 9, 2), Rect2(-3, 1, 7, 1), Rect2(-3, 3, 7, 1)]


static func crown(on: CanvasItem, middle: Vector2) -> void:
	_paint(on, _CROWN_ROWS, middle, CROWN, _INK)


static func heart(on: CanvasItem, middle: Vector2) -> void:
	_paint(on, _HEART_ROWS, middle, HEART, _INK)


static func star(on: CanvasItem, middle: Vector2, light: Color, dark: Color = _INK) -> void:
	_paint(on, _ROWS, middle, light, dark)


static func small_star(on: CanvasItem, middle: Vector2, light: Color, dark: Color = _INK) -> void:
	_paint(on, _SMALL, middle, light, dark)


## In the lower right corner of the window with its icon, which lies on the slanted plane. Nothing without a rank.
static func paint(on: CanvasItem, window: Rect2, rank: MoveMastery.Rank) -> void:
	if rank == MoveMastery.Rank.NONE:
		return
	var middle: Vector2 = Slant.to_screen(window.end.x - 5.0, window.end.y - 4.0).round()
	on.draw_rect(Rect2(middle - Vector2(5, 5), Vector2(11, 10)), _INK)
	star(on, middle, LIGHT[rank])


static func _paint(on: CanvasItem, rows: Array[Rect2], middle: Vector2, light: Color, dark: Color) -> void:
	for row: Rect2 in rows:
		on.draw_rect(Rect2(middle + row.position + Vector2(1, 1), row.size), dark)
	for row: Rect2 in rows:
		on.draw_rect(Rect2(middle + row.position, row.size), light)
