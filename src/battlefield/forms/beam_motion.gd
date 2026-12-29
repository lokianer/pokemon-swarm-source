class_name BeamMotion
extends AttackMotion
## A straight beam through everybody. It begins a little away from the user, so that he stays visible.

const _SHOWN: float = 0.42
const _GROW: float = 0.08
const _DRAIN: float = 0.18 # seconds at the end in which the last pieces run out
const _GAP: float = 12.0
const _FLOW: float = 230.0 # pixels per second along the beam
const _ERUPT: float = 900.0 # pixels per second from one eruption to the next
const _WAVE: float = 62.0 # pixels until a lane swings the same way again
## How the pieces lie: pixels from one to the next, lanes side by side, how far these swing and how far single pieces are
## strewn, both as a share of the width.
const _USUAL: Vector4 = Vector4(8.0, 3.0, 0.0, 0.85)
const _PATTERNS: Dictionary[PokeType.Kind, Vector4] = {
	PokeType.Kind.FIRE: Vector4(13.0, 2.0, 0.75, 0.25), PokeType.Kind.WATER: Vector4(8.0, 2.0, 0.8, 0.0), PokeType.Kind.ELECTRIC: Vector4(13.0, 2.0, 0.4, 0.6),
	PokeType.Kind.ICE: Vector4(9.0, 3.0, 0.5, 0.5), PokeType.Kind.FIGHTING: Vector4(9.0, 2.0, 0.6, 0.2), PokeType.Kind.POISON: Vector4(12.0, 2.0, 0.5, 0.5),
	PokeType.Kind.GROUND: Vector4(17.0, 1.0, 0.0, 0.5), PokeType.Kind.FLYING: Vector4(16.0, 2.0, 0.55, 0.3), PokeType.Kind.PSYCHIC: Vector4(13.0, 1.0, 0.0, 0.0),
	PokeType.Kind.BUG: Vector4(9.0, 2.0, 0.6, 0.0), PokeType.Kind.ROCK: Vector4(13.0, 2.0, 0.45, 0.5), PokeType.Kind.GHOST: Vector4(24.0, 1.0, 0.5, 0.0),
	PokeType.Kind.DRAGON: Vector4(14.0, 2.0, 0.7, 0.2), PokeType.Kind.DARK: Vector4(13.0, 1.0, 0.0, 0.0),
}
## Colour of the line in the middle, if it is not the light one of the type.
const _CORES: Dictionary[PokeType.Kind, Color] = {PokeType.Kind.FIGHTING: Color("a8d8ff"), PokeType.Kind.DARK: Color("5c2c8c"), PokeType.Kind.GHOST: Color("6a3aa8")}
const _SMALL: float = 9.0 # pixels
const _THICK: float = 10.0 # half the width from which on the line is thicker
const _CROWDED: float = 0.12 # further apart for each further beam at the same time
## These have no bright line in the middle.
const _LOOSE: Array[PokeType.Kind] = [PokeType.Kind.FIRE, PokeType.Kind.WATER, PokeType.Kind.GROUND, PokeType.Kind.FLYING, PokeType.Kind.POISON, PokeType.Kind.ROCK]


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	for i: int in values.count:
		var body: Body = _add(slot, from, way.rotated(TAU * i / values.count), _SHOWN)
		_strike(body, _field.swarm.in_line(from, from + body.way * slot.attack.reach, values.size), from)
	return true


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var reach: float = body.slot.attack.reach
		var head: float = lerpf(_GAP, reach, minf(1.0, body.time / _GROW))
		var tail: float = lerpf(_GAP, reach, clampf((body.time - body.until + _DRAIN) / _DRAIN, 0.0, 1.0))
		if head - tail < 2.0:
			continue
		_core(canvas, body, body.at + body.way * tail, body.at + body.way * head)
		var side: Vector2 = body.way.orthogonal()
		var picture: EffectPicture = body.look.stream
		var pattern: Vector4 = _pattern(body.look)
		pattern.x *= 1.0 + _CROWDED * (body.slot.values().count - 1)
		var stays: bool = not picture.loops and not picture.varied and picture.frames > 1 # plays once where it is
		var gone: float = 0.0 if stays else body.time * _FLOW
		for i: int in range(ceili((tail - gone) / pattern.x), floori((head - gone) / pattern.x) + 1):
			var along: float = i * pattern.x + gone
			for lane: int in int(pattern.y):
				var aside: float = pattern.z * sin((along / _WAVE + lane / pattern.y) * TAU) + pattern.w * AttackPaint.swing(i, lane)
				var at: Vector2 = body.at + body.way * (along + (lane * 0.5 * pattern.x if pattern.w > 0.0 else 0.0)) + side * aside * body.size
				if stays:
					var age: float = body.time - along / _ERUPT
					if age >= 0.0 and age < picture.duration():
						picture.stand(canvas, at + Vector2(0, 5), picture.frame_at(age))
				elif picture.varied:
					picture.paint(canvas, at, floori(AttackPaint.noise(i, lane, 7) * picture.frames))
				else:
					picture.paint(canvas, at, picture.frame_at(body.time + AttackPaint.noise(i, lane), body.way))
		_sparks(canvas, body, head, tail, side)


## Pictures of its own lie as it suits their size: rings behind each other, small balls close together.
func _pattern(look: TypeLook) -> Vector4:
	if not look.own.has(EffectBook.Part.STREAM):
		return _PATTERNS.get(look.kind, _USUAL)
	if look.stream.directions > 1:
		return Vector4(13.0, 1.0, 0.0, 0.0)
	var wide: float = look.stream.size.x
	return _USUAL if wide <= _SMALL else Vector4(wide * 0.6, 2.0, 0.5, 0.3)


## The thin bright line in the middle.
func _core(canvas: CanvasItem, body: Body, from: Vector2, to: Vector2) -> void:
	if body.look.kind == PokeType.Kind.ELECTRIC:
		var beat: int = floori(body.time / 0.05)
		AttackPaint.lightning(canvas, from, to, 0 if beat % 3 == 0 else 1, beat)
	elif body.look.kind not in _LOOSE or (body.look.own.has(EffectBook.Part.STREAM) and body.look.stream.varied):
		AttackPaint.ray(canvas, from, to, _CORES.get(body.look.kind, body.look.light), body.size >= _THICK)


## Small things that fly off at the sides.
func _sparks(canvas: CanvasItem, body: Body, head: float, tail: float, side: Vector2) -> void:
	var picture: EffectPicture = body.look.trail
	for i: int in ceili(body.slot.attack.reach / 20.0):
		var along: float = _GAP + 10.0 + i * 20.0 + 12.0 * AttackPaint.swing(i, 3)
		if along > tail and along < head:
			var age: float = body.time * 2.4 + AttackPaint.noise(i, 5)
			var out: float = (0.8 + 0.7 * fposmod(age, 1.0)) * body.size * (1.0 if i % 2 == 0 else -1.0)
			picture.paint(canvas, body.at + body.way * (along + fposmod(age, 1.0) * 14.0) + side * out, picture.frame_after(fposmod(age, 1.0)))
