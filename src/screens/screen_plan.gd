class_name ScreenPlan
extends RefCounted
## Pure geometry: where battlefield and control panel go. The scale is always a whole number, so that every
## pixel of a picture is the same size.

## Upper screen of the AYN Thor in game pixels: 1920 x 1080 at scale 4.
const FIELD: Vector2i = Vector2i(480, 270)
## Its lower screen: 1240 x 1080 at scale 4.
const PANEL: Vector2i = Vector2i(310, 270)
## A phone held upright, and the shortest one that still works.
const TALL: Vector2i = Vector2i(270, 600)
const SHORT: Vector2i = Vector2i(270, 480)
## A handheld with one screen: 1920 x 1080 at scale 3.
const WIDE: Vector2i = Vector2i(640, 360)
const _PANEL_SHARE: float = 0.46
const _PANEL_SHARE_WIDE: float = 0.38 # the field is what counts
const _PANEL_LEAST: int = 230
const _PANEL_MOST: int = 300
const _GAP: int = 6 # pixels between two windows


## One place on a screen: a rectangle in screen pixels and the scale of the game pixels in it.
class Place:
	extends RefCounted
	var rect: Rect2i
	var scale: int = 1

	func _init(new_rect: Rect2i, new_scale: int) -> void:
		rect = new_rect
		scale = new_scale


class Layout:
	extends RefCounted
	var field: Place
	var panel: Place


static func scale_for(size: Vector2i, wanted: Vector2i) -> int:
	return maxi(1, mini(floori(float(size.x) / wanted.x), floori(float(size.y) / wanted.y)))


## The whole screen for one scene, trimmed to whole game pixels.
static func whole(size: Vector2i, wanted: Vector2i) -> Place:
	var scale: int = scale_for(size, wanted)
	return Place.new(_trim(Rect2i(Vector2i.ZERO, size), scale), scale)


## One screen for both: the panel below when it is upright, on the right when it is wide. Nothing lies outside of `safe`, where the
## camera or a round corner would cover it. Without it the whole screen counts.
static func split(whole_size: Vector2i, safe: Rect2i = Rect2i()) -> Layout:
	var layout: Layout = Layout.new()
	var room: Rect2i = Rect2i(Vector2i.ZERO, whole_size)
	if safe.has_area() and room.intersection(safe).has_area():
		room = room.intersection(safe)
	var size: Vector2i = room.size
	var upright: bool = size.y >= size.x
	var scale: int = scale_for(size, SHORT if upright else Vector2i(FIELD.x + 60, FIELD.y))
	var long_side: int = floori(float(size.y if upright else size.x) / scale)
	var panel: int = clampi(roundi(long_side * (_PANEL_SHARE if upright else _PANEL_SHARE_WIDE)), _PANEL_LEAST, _PANEL_MOST) * scale
	if upright:
		layout.field = Place.new(_trim(Rect2i(0, 0, size.x, size.y - panel), scale), scale)
		layout.panel = Place.new(_trim(Rect2i(0, size.y - panel, size.x, panel), scale), scale)
	else:
		layout.field = Place.new(_trim(Rect2i(0, 0, size.x - panel, size.y), scale), scale)
		layout.panel = Place.new(_trim(Rect2i(size.x - panel, 0, panel, size.y), scale), scale)
	layout.field.rect.position += room.position
	layout.panel.rect.position += room.position
	return layout


## One wide screen: the field has all of it, the panel lies over its right side when there is something to read or to choose.
static func over(whole_size: Vector2i, safe: Rect2i = Rect2i()) -> Layout:
	var layout: Layout = split(whole_size, safe)
	var scale: int = layout.field.scale
	var room: Rect2i = Rect2i(Vector2i.ZERO, whole_size)
	if safe.has_area() and room.intersection(safe).has_area():
		room = room.intersection(safe)
	layout.field = Place.new(_trim(room, scale), scale)
	var wide: int = layout.panel.rect.size.x
	layout.panel.rect = Rect2i(layout.field.rect.end.x - wide, layout.field.rect.position.y, wide, layout.field.rect.size.y)
	return layout


## Two windows on a PC that look like the two screens of the Thor: one above the other if the monitor
## is high enough, else side by side.
static func two_windows(usable: Rect2i, title_bar: int) -> Layout:
	var layout: Layout = Layout.new()
	var above: int = scale_for(usable.size - Vector2i(0, 2 * title_bar + _GAP), Vector2i(FIELD.x, FIELD.y + PANEL.y))
	var beside: int = scale_for(usable.size - Vector2i(_GAP, title_bar), Vector2i(FIELD.x + PANEL.x, FIELD.y))
	var stacked: bool = above >= 2 or above >= beside
	var scale: int = above if stacked else beside
	var field: Vector2i = FIELD * scale
	var panel: Vector2i = PANEL * scale
	var all: Vector2i = Vector2i(field.x, field.y + panel.y + 2 * title_bar + _GAP) if stacked else Vector2i(field.x + panel.x + _GAP, field.y + title_bar)
	var corner: Vector2i = usable.position + _half(usable.size - all)
	layout.field = Place.new(Rect2i(corner + Vector2i(0, title_bar), field), scale)
	if stacked:
		layout.panel = Place.new(Rect2i(corner + Vector2i(_half(field - panel).x, field.y + 2 * title_bar + _GAP), panel), scale)
	else:
		layout.panel = Place.new(Rect2i(corner + Vector2i(field.x + _GAP, title_bar), panel), scale)
	return layout


## One window on a PC, like a handheld or like a phone held upright.
static func one_window(usable: Rect2i, title_bar: int, upright: bool) -> Rect2i:
	var room: Vector2i = usable.size - Vector2i(0, title_bar)
	if not upright:
		var wide: Vector2i = WIDE * scale_for(room, WIDE)
		return Rect2i(usable.position + _half(room - wide) + Vector2i(0, title_bar), wide)
	var scale: int = scale_for(room, SHORT)
	var size: Vector2i = Vector2i(TALL.x, clampi(floori(float(room.y) / scale), SHORT.y, TALL.y)) * scale
	return Rect2i(usable.position + _half(room - size) + Vector2i(0, title_bar), size)


## The largest rectangle inside, centred, whose sides are multiples of the scale.
static func _trim(rect: Rect2i, scale: int) -> Rect2i:
	var size: Vector2i = Vector2i(floori(float(rect.size.x) / scale), floori(float(rect.size.y) / scale)) * scale
	return Rect2i(rect.position + _half(rect.size - size), size)


static func _half(size: Vector2i) -> Vector2i:
	return Vector2i(floori(size.x * 0.5), floori(size.y * 0.5))
