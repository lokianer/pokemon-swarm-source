class_name NorthernLightsMotion
extends FusionMotion
## Curtains of light sway above the thickest crowd. Frost glitters below them and small stars of ice come down.

const _FADE: float = 0.4 # seconds
const _STAYS: float = 2.6
const _AGAIN: float = 0.55
const _STRIP: float = 8.0
const _ROWS: Array[float] = [-0.62, 0.0, 0.62] # share of the height of the place, from back to front
const _FLAT: float = 0.6
const _SWAYS: float = 7.0 # pixels
const _GLITTERS: float = 0.07 # seconds from one crystal to the next
const _STARS: int = 14
const _FALLS: float = 1.1 # seconds
const _HIGH: float = 58.0


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, _field.swarm.densest(from, slot.attack.reach), Vector2.RIGHT, _STAYS + _FADE)
	return true


func _move(body: Body, _delta: float) -> void:
	if body.time > _FADE * 0.5 and body.time < body.until - _FADE:
		_hit_all(body, _field.swarm.near(body.at, body.size), body.at, _AGAIN)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var shown: float = _shown(body)
		AttackPaint.puddle(canvas, body.at + Vector2(0, 4), body.size, Color("70f0c8", 0.35 * shown))
		_net(canvas, "frost_web", body.at + Vector2(0, 4), body.time, body.until - 0.35, 5, 3, body.large)
		_curtain(canvas, body, 0, shown)


func paint_air(canvas: CanvasItem) -> void:
	var frost: EffectPicture = EffectBook.fusion("frost")
	var star: EffectPicture = EffectBook.fusion("ice_star")
	for body: Body in bodies:
		var shown: float = _shown(body)
		_curtain(canvas, body, 1, shown)
		for i: int in ceili(body.time / _GLITTERS):
			_play(canvas, frost, _somewhere(body, i), body.time - i * _GLITTERS, _clear(shown), false, body.large)
		for i: int in _STARS:
			var turn: float = body.time / _FALLS + AttackPaint.noise(i, 31)
			var share: float = fposmod(turn, 1.0)
			var at: Vector2 = _somewhere(body, i + 97 * floori(turn)) - Vector2(4.0 * sin(share * 9.0 + i), _HIGH * (1.0 - share))
			star.paint(canvas, at, star.frame_at(body.time + 0.1 * i), _clear(shown * minf(share * 5.0, (1.0 - share) * 5.0)))
		_curtain(canvas, body, 2, shown)


## One row of strips. Each is a moment ahead of its neighbour, so waves run through it.
func _curtain(canvas: CanvasItem, body: Body, row: int, shown: float) -> void:
	var strip: EffectPicture = EffectBook.fusion("aurora")
	var down: float = _ROWS[row] * body.size * _FLAT
	var wide: float = body.size * sqrt(1.0 - _ROWS[row] * _ROWS[row])
	var count: int = floori(wide / _STRIP)
	var beat: int = floori(body.time * strip.speed)
	for i: int in range(-count, count + 1):
		var wave: float = sin(i * 0.42 + body.time * (1.7 + 0.3 * row) + row * 2.1)
		var edge: float = clampf((count + 1 - absi(i)) / 3.0, 0.0, 1.0)
		strip.stand(canvas, body.at + Vector2(i * _STRIP, down - 8.0 + wave * _SWAYS), posmod(i + beat + row * 5, strip.frames), _clear(shown * edge * 0.9))


func _somewhere(body: Body, i: int) -> Vector2:
	return body.at + Vector2.from_angle(TAU * AttackPaint.noise(i, 41)) * Vector2(1.0, _FLAT + 0.15) * body.size * sqrt(AttackPaint.noise(i, 42))


func _shown(body: Body) -> float:
	return clampf(minf(body.time, body.until - body.time) / _FADE, 0.0, 1.0)
