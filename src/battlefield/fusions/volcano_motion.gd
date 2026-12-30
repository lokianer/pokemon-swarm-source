class_name VolcanoMotion
extends FusionMotion
## The ground tears open under the crowd. Lava shoots up in the middle, then along the cracks, from the inside to the outside.

const _ERUPTS: float = 0.36 # seconds until the middle breaks out
const _GEYSERS: float = 0.34 # seconds after that until the first one along the cracks
const _EVERY: float = 0.13
const _STAYS: float = 2.4
const _FADE: float = 0.4
const _PLACES: Array[Vector2] = [Vector2(44, 2), Vector2(-34, -22), Vector2(17, 29), Vector2(-45, -4), Vector2(14, -31), Vector2(-35, 20), Vector2(40, -13), Vector2(-17, 29)] # where they stand on the picture of the cracks
const _BLAST: float = 25.0 # pixels
const _DROPS: int = 16
const _FLIGHT: float = 0.62
const _HIGH: float = 78.0
const _FLAT: float = 0.72
const _EMBERS: int = 26


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, _field.swarm.densest(from, slot.attack.reach), Vector2.RIGHT, _STAYS + _FADE).left = -1
	return true


## `left` is the number of the next geyser, -1 before the middle has broken out. Each of them hits by itself.
func _move(body: Body, _delta: float) -> void:
	if body.left < 0 and body.time >= _ERUPTS:
		_hit_all(body, _field.swarm.near(body.at, body.size), body.at)
		body.left = 0
	while body.left >= 0 and body.left < _PLACES.size() and body.time >= _breaks_out(body.left):
		var place: Vector2 = body.at + _PLACES[body.left] * body.large
		body.hit.clear()
		_hit_all(body, _field.swarm.near(place, _BLAST * body.large), body.at)
		body.left += 1


static func _breaks_out(i: int) -> float:
	return _ERUPTS + _GEYSERS + i * _EVERY


func paint_ground(canvas: CanvasItem) -> void:
	var crack: EffectPicture = EffectBook.fusion("lava_crack")
	for body: Body in bodies:
		var over: float = clampf((body.until - body.time) / _FADE, 0.0, 1.0)
		var frame: int = crack.frame_at(body.time)
		if body.time > 0.4: # it glows as long as something comes out of it, and then cools down
			frame = 4 + floori(body.time * 9.0) % 3 if body.time < _STAYS - 0.45 else 7 if body.time < _STAYS - 0.15 else 8
		crack.paint(canvas, body.at, frame, _clear(over), false, false, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var geyser: EffectPicture = EffectBook.fusion("geyser")
	var eruption: EffectPicture = EffectBook.fusion("eruption")
	for body: Body in bodies:
		_embers(canvas, body)
		for before: bool in [true, false]: # those behind the great jet first
			for i: int in _PLACES.size():
				if (_PLACES[i].y < 0.0) == before:
					var age: float = body.time - _breaks_out(i)
					if age >= 0.0 and age < geyser.duration():
						geyser.stand(canvas, body.at + _PLACES[i] * body.large + Vector2(0, 5), geyser.frame_at(age), Color.WHITE, i % 2 == 0, body.large)
			if before and body.time >= _ERUPTS and body.time < _ERUPTS + eruption.duration():
				eruption.stand(canvas, body.at + Vector2(0, 7), eruption.frame_at(body.time - _ERUPTS), Color.WHITE, false, body.large)
		_drops(canvas, body)


## Drops fly out of the great jet in arcs and burst on the ground.
func _drops(canvas: CanvasItem, body: Body) -> void:
	var drop: EffectPicture = EffectBook.fusion("lava_drop")
	var splash: EffectPicture = EffectBook.fusion("lava_splash")
	for i: int in _DROPS:
		var age: float = body.time - _ERUPTS - 0.1 - 0.35 * AttackPaint.noise(i, 53)
		if age < 0.0:
			continue
		var place: Vector2 = body.at + Vector2.from_angle(TAU * (i * 0.382)) * Vector2(1.0, _FLAT) * body.size * lerpf(0.7, 1.9, AttackPaint.noise(i, 52)) * body.large
		if age < _FLIGHT:
			var at: Vector2 = _arc(body.at, place, age / _FLIGHT)
			drop.paint(canvas, at, drop.frame_at(0.0, at - _arc(body.at, place, age / _FLIGHT - 0.04)))
		else:
			_play(canvas, splash, place, age - _FLIGHT, Color.WHITE, i % 2 == 0)


static func _arc(from: Vector2, to: Vector2, share: float) -> Vector2:
	return from.lerp(to, share) - Vector2(0, 24.0 * (1.0 - share) + sin(share * PI) * _HIGH)


func _embers(canvas: CanvasItem, body: Body) -> void:
	var ember: EffectPicture = EffectBook.fusion("ember")
	for i: int in _EMBERS:
		var age: float = body.time - 0.25 - i * 0.07
		_play(canvas, ember, body.at + Vector2(AttackPaint.swing(i, 61) * 74.0 + 5.0 * sin(age * 8.0 + i), AttackPaint.swing(i, 62) * 50.0 - age * 52.0), age)
