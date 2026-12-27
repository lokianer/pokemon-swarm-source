class_name PanelPlan
extends RefCounted
## Where everything lies on the lower screen in the round, on the slanted plane of the menus (see Slant). It is 310 pixels wide
## on a handheld with two screens, and down to 230 beside the field on a phone held sideways.

const GAP: float = 4.0 # between two surfaces
const _LEADER: float = 68.0 # heights
const _BUILD: float = 36.0
const _FAMILIES: float = 35.0
const _PLACE: float = 26.0
const _CARDS: int = 3
const _BEYOND: float = 80.0 # surfaces at the edge reach that far over it
const _SIDE: float = 8.0 # empty pixels at the edges of the screen
const _BETWEEN: float = 2.0 # two places
const _GROUPS: float = 7.0 # attacks, helpers and items
const _WIDEST: float = 30.0 # place
const _NARROW: float = 260.0 # pixels: below that there is less room for pictures
const _TABLE: float = 108.0 # pixels between the build and the families that four rows need
const _HEADLINE: float = 19.0 # wave and time above them
const _MOVES: int = 4
const _COLUMN: float = 86.0 # pixels at the right edge for the boss and the button

var size: Vector2
## The leader with its values, below it what it has learned, then room for the thumb, and the families of this ground.
var leader: Rect2
var build: Rect2
var play: Rect2
var families: Rect2
## The cards, one below the other. They lie over everything but the leader.
var rows: Array[Rect2] = []
## A row for each attack, instead of the stick. Empty where there is no room for that.
var table: Array[Rect2] = []
var boss: Rect2
var pause: Rect2


func _init(new_size: Vector2) -> void:
	size = new_size
	var wide: float = size.x + size.y * Slant.LEAN + 2.0 * _BEYOND
	leader = Rect2(-_BEYOND, -_BEYOND, wide, _BEYOND + _LEADER)
	build = Rect2(-_BEYOND, leader.end.y + GAP, wide, _BUILD)
	families = Rect2(-_BEYOND, size.y - _FAMILIES, wide, _FAMILIES + _BEYOND)
	play = Rect2(-_BEYOND, build.end.y + GAP, wide, families.position.y - build.end.y - 2.0 * GAP)
	divide(_CARDS)
	var beside: float = _COLUMN if not is_narrow() else _COLUMN - 14.0
	var pause_high: float = minf(38.0, play.size.y * 0.42)
	boss = _at_the_right(play.position.y + 5.0, play.size.y - pause_high - 15.0, beside)
	pause = _at_the_right(play.end.y - pause_high - 5.0, pause_high, beside - 8.0)
	if not is_narrow() and play.size.y >= _TABLE:
		var top: float = play.position.y + _HEADLINE
		var tall: float = floorf((play.end.y - top) / _MOVES) - 2.0
		for i: int in _MOVES:
			var v: float = top + i * (tall + 2.0)
			var from: float = column(6.0, v + tall)
			table.append(Rect2(from, v, boss.position.x - 12.0 - from, tall))


## Makes room for so many cards, but the rows never get higher than with the usual ones.
func divide(cards: int) -> void:
	var count: int = maxi(_CARDS, cards)
	var high: float = floorf((size.y - leader.end.y) / count) - GAP
	rows.clear()
	for i: int in count:
		rows.append(Rect2(-_BEYOND, leader.end.y + GAP + i * (high + GAP), leader.size.x, high))


func is_narrow() -> bool:
	return size.x < _NARROW


## Where the screen ends on the plane, at this height.
func left(v: float) -> float:
	return v * Slant.LEAN


func right(v: float) -> float:
	return size.x + (v - size.x * Slant.RISE) * Slant.LEAN


## A column that is as many pixels away from the left edge of the screen at this height.
func column(x: float, v: float) -> float:
	return Slant.to_plane(Vector2(x, v - x * Slant.RISE)).x


## Middle of what can be seen of a surface.
func middle_of(area: Rect2) -> Vector2:
	var screen: PackedVector2Array = [Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)]
	var seen: Array[PackedVector2Array] = Geometry2D.intersect_polygons(Slant.quad(area), screen)
	if seen.is_empty():
		return size * 0.5
	var box: Rect2 = Rect2(seen[0][0], Vector2.ZERO)
	for corner: Vector2 in seen[0]:
		box = box.expand(corner)
	return box.get_center()


## Places for what the leader has learned, side by side: attacks, helpers and items.
func places(attacks: int, helpers: int, items: int) -> Array[Rect2]:
	var top: float = build.position.y + 3.0
	var first: float = column(_SIDE, top + _PLACE)
	var all: float = column(size.x - _SIDE, top) - first
	var count: int = attacks + helpers + items
	var wide: float = minf(_WIDEST, floorf((all - (count - 1) * _BETWEEN - 2.0 * (_GROUPS - _BETWEEN)) / count))
	var found: Array[Rect2] = []
	var u: float = first
	for i: int in count:
		found.append(Rect2(u, top, wide, _PLACE))
		u += wide + (_GROUPS if i + 1 == attacks or i + 1 == attacks + helpers else _BETWEEN)
	return found


## The surface with the picture of a card.
func tile(card: int) -> Rect2:
	var row: Rect2 = rows[card]
	return Rect2(row.position, Vector2(column(50.0 if is_narrow() else 64.0, row.get_center().y) - row.position.x, row.size.y))


## Where the words of a card begin on the plane, and how many pixels a line of them has at this height of the row.
func words(card: int) -> float:
	return tile(card).end.x + 10.0


func room(card: int, down: float) -> float:
	return size.x - _SIDE - Slant.to_screen(words(card), rows[card].position.y + down).x


func _at_the_right(top: float, high: float, wide: float) -> Rect2:
	var from: float = right(top + high * 0.5) - wide
	return Rect2(from, top, wide + _BEYOND, high)
