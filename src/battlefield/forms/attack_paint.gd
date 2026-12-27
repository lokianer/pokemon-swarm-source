class_name AttackPaint
extends RefCounted
## What several forms paint in the same way. Everything consists of small pictures on whole pixels, nothing is turned,
## enlarged or drawn as a line: the screen has several real pixels for one of the game and would show smooth edges.

const _LINE: float = 16.0 # pixels one piece of a thin beam covers
const _LINE_WAYS: int = 32 # of half a turn
const _ARC: float = 12.0
const _ARC_WIDE: float = 23.0
const _WIDE_FROM: float = 42.0 # radius of a ring from which on the longer pieces fit
const _BOLT: float = 9.0
const _BOLT_WAYS: int = 16 # of half a turn
const _BOLT_AGES: int = 3
const _SHADOWS: Array[int] = [8, 14, 20, 26, 32, 40, 48, 56] # widths of the pictures
const _PUDDLES: Array[int] = [10, 16, 20, 24, 28, 32, 36] # radii of the pictures


## Between 0 and 1, always the same for the same numbers. Nothing here may use the dice of the round.
static func noise(a: int, b: int = 0, c: int = 0) -> float:
	var n: int = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ 0x5bd1e995
	n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
	return ((n ^ (n >> 16)) & 0xffff) / 65536.0


## Between -1 and 1.
static func swing(a: int, b: int = 0, c: int = 0) -> float:
	var n: int = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ 0x5bd1e995
	n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
	return ((n ^ (n >> 16)) & 0xffff) / 32768.0 - 1.0


## A thin straight beam out of pieces that join without a gap.
static func ray(canvas: CanvasItem, from: Vector2, to: Vector2, tint: Color, wide: bool = false) -> void:
	var way: Vector2 = to - from
	var far: float = maxf(absf(way.x), absf(way.y))
	if far < 1.0:
		return
	var piece: EffectPicture = EffectBook.shared("line_wide" if wide else "line")
	var frame: int = posmod(roundi(way.angle() / PI * _LINE_WAYS), _LINE_WAYS)
	var step: Vector2 = way / far * _LINE
	var start: Vector2 = from.round()
	for i: int in ceili(far / _LINE):
		piece.paint(canvas, start + step * (i + 0.5), frame, tint)


## A ring. With `gap` above 1 only every second or third piece is there.
static func ring(canvas: CanvasItem, middle: Vector2, radius: float, tint: Color, gap: int = 1) -> void:
	var large: bool = radius >= _WIDE_FROM and gap == 1
	var piece: EffectPicture = EffectBook.shared("arc_wide" if large else "arc")
	var count: int = clampi(ceili(TAU * radius / (_ARC_WIDE if large else _ARC) / gap) * gap, 6, 72)
	for i: int in range(0, count, gap):
		var way: Vector2 = Vector2.from_angle(TAU * i / count)
		piece.paint(canvas, middle + way * radius, posmod(roundi(float(i) / count * piece.directions), piece.directions), tint)


## Lightning from one place to another. `age`: 0 thick and white, 1 yellow, 2 only a thin rest.
static func lightning(canvas: CanvasItem, from: Vector2, to: Vector2, age: int, seed_number: int, tint: Color = Color.WHITE) -> void:
	var piece: EffectPicture = EffectBook.shared("bolt")
	var steps: int = maxi(1, roundi(from.distance_to(to) / _BOLT))
	var side: Vector2 = (to - from).orthogonal().normalized()
	var last: Vector2 = from
	for i: int in range(1, steps + 1):
		var next: Vector2 = from.lerp(to, float(i) / steps)
		if i < steps:
			next += side * (2.0 + 3.5 * noise(seed_number, i)) * (1.0 if (i + seed_number) % 2 == 0 else -1.0)
		piece.paint(canvas, (last + next) * 0.5, posmod(roundi((next - last).angle() / PI * _BOLT_WAYS), _BOLT_WAYS) * _BOLT_AGES + clampi(age, 0, _BOLT_AGES - 1), tint)
		last = next


## A flat shadow on the ground, about as wide as wanted.
static func shadow(canvas: CanvasItem, at: Vector2, wide: float, alpha: float = 1.0) -> void:
	EffectBook.shared("shadow").paint(canvas, at, _closest(_SHADOWS, wide), Color(1.0, 1.0, 1.0, alpha))


## Covered ground with an uneven edge.
static func puddle(canvas: CanvasItem, at: Vector2, radius: float, tint: Color) -> void:
	EffectBook.shared("puddle").paint(canvas, at, _closest(_PUDDLES, radius), tint)


static func _closest(sizes: Array[int], wanted: float) -> int:
	var best: int = 0
	for i: int in sizes.size():
		if absf(sizes[i] - wanted) < absf(sizes[best] - wanted):
			best = i
	return best


## A Pokémon that runs past, as a shadow of itself. `middle`: of its body, `walked`: pixels so far.
static func runner(canvas: CanvasItem, who: Walker, middle: Vector2, way: Vector2, walked: float, tint: Color) -> void:
	var side: float = who.species.record().side
	var shown: float = side * who.species.picture_scale
	var across: bool = absf(way.x) > absf(way.y)
	var frame: int = (4 if across else 0 if way.y > 0.0 else 2) + floori(walked / 9.0) % 2
	var feet: Vector2 = (middle + who.position - who.middle()).round()
	canvas.draw_texture_rect_region(who.species.sheet, Rect2(feet + Vector2(-shown * 0.5, 2.0 - shown),
			Vector2(-shown if across and way.x > 0.0 else shown, shown)), Rect2(Vector2(frame * side, 0), Vector2(side, side)), tint)
