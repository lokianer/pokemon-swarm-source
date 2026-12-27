class_name Slant
extends RefCounted
## The one skewed plane on which everything in the menus lies: upright edges lean by one pixel in three rows, level edges
## rise by one pixel in twelve columns. A surface is a plain rectangle on that plane, with u to the right and v downwards.

const LEAN: float = 1.0 / 3.0
const RISE: float = 1.0 / 12.0


static func to_screen(u: float, v: float) -> Vector2:
	var x: float = (u - v * LEAN) / (1.0 - LEAN * RISE)
	return Vector2(x, v - x * RISE)


static func to_plane(at: Vector2) -> Vector2:
	return Vector2(at.x + at.y * LEAN, at.y + at.x * RISE)


## Corners on the screen: top left, top right, bottom right, bottom left.
static func quad(area: Rect2) -> PackedVector2Array:
	return [to_screen(area.position.x, area.position.y), to_screen(area.end.x, area.position.y), to_screen(area.end.x, area.end.y), to_screen(area.position.x, area.end.y)]


static func fill(on: CanvasItem, area: Rect2, color: Color) -> void:
	if area.size.x > 0.0 and area.size.y > 0.0:
		on.draw_primitive(quad(area), [color, color, color, color], [])


## A picture that is cut off at the edges of a surface. `at` is its top left corner on the screen.
static func picture(on: CanvasItem, texture: Texture2D, source: Rect2, at: Vector2, outline: PackedVector2Array, tint: Color = Color(0, 0, 0, 0), times: float = 1.0) -> void:
	var corner: Vector2 = at.floor()
	var wide: Vector2 = source.size * times
	var frame: PackedVector2Array = [corner, corner + Vector2(wide.x, 0), corner + wide, corner + Vector2(0, wide.y)]
	for part: PackedVector2Array in Geometry2D.intersect_polygons(frame, outline):
		var places: PackedVector2Array = []
		for point: Vector2 in part:
			places.append(((point - corner) / times + source.position) / texture.get_size())
		on.draw_polygon(part, [tint], places, texture)
