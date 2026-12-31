class_name QuakeMotion
extends AttackMotion
## Rings that run outwards from the body. Everybody is hit when the edge reaches him.

const _AFTER: float = 0.3 # seconds until the last pictures have played
const _FIRST: float = 25.0 # pixels to the first ring of pictures: the user stays visible
const _RING: float = 21.0 # pixels from one ring to the next, more for large pictures
const _BESIDE: float = 33.0 # pixels between two pictures of a ring, more for large ones
const _ONE_ROW: int = 16 # more pictures than this run in two rows
const _SECOND: float = 17.0 # pixels from the first row to the second one
const _CRACKS: int = 7
## These run along with the edge, the others play where they are.
const _RUNNING: Array[PokeType.Kind] = [PokeType.Kind.BUG, PokeType.Kind.FLYING]
const _BREAKING: Array[PokeType.Kind] = [PokeType.Kind.GROUND, PokeType.Kind.ROCK]


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	if _field.swarm.nearest(_field.user(slot).middle(), values.size).is_empty():
		return false
	for i: int in values.count:
		_add(slot, _field.user(slot).middle(), Vector2.from_angle(0.4 * i), values.size / slot.attack.shot_speed + _AFTER, _shared.spread * i)
	return true


func _begin(body: Body) -> void:
	body.at = _field.user(body.slot).middle()


func _move(body: Body, _delta: float) -> void:
	if body.time <= body.until - _AFTER + _delta:
		_strike(body, _field.swarm.near(body.at, _radius(body)), body.at)


func paint_ground(canvas: CanvasItem) -> void:
	var dust: EffectPicture = EffectBook.shared("dust")
	for body: Body in bodies:
		if body.time < 0.0:
			continue
		var fading: float = clampf((body.until - body.time) / _AFTER, 0.0, 1.0)
		if body.look.kind in _BREAKING:
			var crack: EffectPicture = EffectBook.shared("crack")
			for i: int in _CRACKS:
				var way: Vector2 = body.way.rotated(TAU * i / _CRACKS + AttackPaint.swing(i) * 0.2)
				for out: float in [16.0, 40.0, 64.0]:
					if _radius(body) > out + 8.0:
						crack.paint(canvas, body.at + way * out + Vector2(0, 6), crack.frame_at(0.0, way), Color(1.0, 1.0, 1.0, fading))
		var count: int = ceili(TAU * _radius(body) / 30.0)
		for i: int in count:
			var way: Vector2 = body.way.rotated(TAU * i / count)
			dust.paint(canvas, body.at + way * (_radius(body) - 5.0) + Vector2(0, 6), i % dust.frames, Color(1.0, 1.0, 1.0, 0.7 * fading))


## The thin edge runs over the crowd and leaves pictures that play once.
func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if body.time < 0.0:
			continue
		var radius: float = _radius(body)
		if body.time < body.until - _AFTER:
			AttackPaint.ring(canvas, body.at, maxf(6.0, radius), Color(body.look.light, 0.85))
		var move: MoveRecord = body.slot.attack.move
		var is_own: bool = body.look.own.has(EffectBook.Part.WAVE) and (body.look.wave.loops or body.look.wave.varied or body.look.wave.frames == 1) # others play once where they are
		if move and move.sound:
			_echo(canvas, body, radius)
			if not body.look.own.has(EffectBook.Part.WAVE):
				_notes(canvas, body, radius)
		if is_own or (body.look.kind in _RUNNING and not (move and move.sound)):
			_run_along(canvas, body, radius)
		elif move and move.sound and not body.look.own.has(EffectBook.Part.WAVE):
			continue
		else:
			_erupt(canvas, body)


func _erupt(canvas: CanvasItem, body: Body) -> void:
	var picture: EffectPicture = body.look.wave
	var tint: Color = Color(1.0, 1.0, 1.0, 0.85 if picture.size.x > 24 else 1.0)
	var apart: float = maxf(_RING, picture.size.x * 0.85)
	for ring: int in 1 + ceili((body.size - _FIRST) / apart):
		var out: float = minf(_FIRST + ring * apart, body.size)
		var age: float = body.time - out / body.slot.attack.shot_speed
		if age < 0.0 or age >= picture.duration():
			continue
		var count: int = maxi(4, floori(TAU * out / maxf(_BESIDE, picture.size.x * 1.4)))
		for i: int in count:
			var way: Vector2 = body.way.rotated(TAU * (i + 0.5 * (ring % 2)) / count)
			picture.paint(canvas, body.at + way * out, picture.frame_at(age), tint, way.x < 0.0)
			if body.look.kind in _BREAKING: # pieces of the ground are thrown up in between
				var share: float = age / picture.duration()
				var piece: Vector2 = way.rotated(PI / count) * (out + 8.0 * share) - Vector2(0, sin(share * PI) * 15.0)
				body.look.fly.paint(canvas, body.at + piece, body.look.fly.frame_at(age, way))


func _run_along(canvas: CanvasItem, body: Body, radius: float) -> void:
	var picture: EffectPicture = body.look.wave
	var alpha: float = clampf((body.until - body.time) / _AFTER, 0.0, 1.0)
	var count: int = body.look.count if body.look.count > 0 else ceili(body.size / 7.0) # as many on every ring, so that they spread as they run
	for i: int in count:
		var way: Vector2 = body.way.rotated(TAU * i / count)
		var inside: float = _SECOND if count > _ONE_ROW and i % 2 == 1 else 0.0
		if radius <= inside:
			continue
		picture.paint(canvas, body.at + way * (radius - inside), i % picture.frames if picture.varied else picture.frame_at(body.time + 0.1 * i), Color(1.0, 1.0, 1.0, alpha), way.x < 0.0 and not picture.varied)


## Two more rings behind the first one.
func _echo(canvas: CanvasItem, body: Body, radius: float) -> void:
	var fading: float = clampf((body.until - body.time) / _AFTER, 0.0, 1.0)
	for i: int in range(1, 3):
		if radius > i * 9.0 + 6.0:
			AttackPaint.ring(canvas, body.at, radius - i * 9.0, Color(body.look.main, (0.8 - 0.25 * i) * fading))


func _notes(canvas: CanvasItem, body: Body, radius: float) -> void:
	var fading: float = clampf((body.until - body.time) / _AFTER, 0.0, 1.0)
	var notes: EffectPicture = EffectBook.shared("notes")
	for i: int in 6:
		var way: Vector2 = body.way.rotated(TAU * i / 6.0 + 0.3)
		notes.paint(canvas, body.at + way * radius * 0.8 - Vector2(0, 4.0 * sin(body.time * 16.0 + i)), i % notes.frames, Color(body.look.light.lerp(body.look.main, 0.4), fading))


func _radius(body: Body) -> float:
	return minf(body.size, body.time * body.slot.attack.shot_speed)
