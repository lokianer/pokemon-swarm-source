class_name TsunamiMotion
extends FusionMotion
## A long wave rises in front of the user, rolls over the crowd and takes everybody with it.

const _RISE: float = 0.16 # seconds
const _SINK: float = 0.35
const _BEGINS: float = 26.0 # pixels in front of the user
const _THICK: float = 20.0 # pixels
const _ROW: float = 13.0 # pixels from one piece to the next, seen from the side
const _TILE: float = 40.0 # and from the front
const _SPRAY: int = 5 # splashes above each other at each end
const _FOAM: Vector2 = Vector2(38, 26) # pixels between two nets of foam, aside and along the way


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	way = Vector2(signf(way.x), 0) if absf(way.x) >= absf(way.y) else Vector2(0, signf(way.y))
	_add(slot, from + way * _BEGINS, way, slot.attack.reach / slot.attack.shot_speed + _SINK).points.append(from + way * _BEGINS)
	return true


func _move(body: Body, _delta: float) -> void:
	var gone: float = minf(body.slot.attack.reach, body.time * body.slot.attack.shot_speed)
	body.at = body.points[0] + body.way * gone
	if body.time < body.until - _SINK:
		var side: Vector2 = body.way.orthogonal() * body.size
		_hit_all(body, _field.swarm.in_line(body.at - side, body.at + side, _THICK), body.at, -1.0, body.way)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		_foam(canvas, body, body.at.distance_to(body.points[0]))


## Nets of foam that the wave leaves, in rows as they have been passed.
func _foam(canvas: CanvasItem, body: Body, gone: float) -> void:
	var foam: EffectPicture = EffectBook.fusion("foam_web")
	var tiles: int = floori(body.size / _FOAM.x)
	for row: int in floori(gone / _FOAM.y) + 1:
		var age: float = body.time - row * _FOAM.y / body.slot.attack.shot_speed
		for i: int in range(-tiles, tiles + 1):
			var astray: Vector2 = Vector2(AttackPaint.swing(i, row, 1), AttackPaint.swing(i, row, 2)) * 6.0
			_play(canvas, foam, body.points[0] + body.way * row * _FOAM.y + body.way.orthogonal() * i * _FOAM.x + astray + Vector2(0, 8), age - 0.06, Color.WHITE, (i + row) % 2 == 0)


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var alpha: float = clampf(minf(body.time / _RISE, (body.until - body.time) / _SINK * 1.6), 0.0, 1.0)
		var low: float = 22.0 * (1.0 - clampf(minf(body.time / _RISE, (body.until - body.time) / _SINK), 0.0, 1.0))
		var splash: EffectPicture = EffectBook.fusion("splash")
		if body.way.x != 0.0:
			var wave: EffectPicture = EffectBook.fusion("breaker")
			var rows: int = floori(body.size / _ROW)
			for i: int in range(-rows, rows + 1): # from back to front
				var bent: float = 9.0 * pow(absf(i) / float(rows), 2.0) # the ends lag behind
				wave.stand(canvas, body.at + Vector2(-body.way.x * bent, i * _ROW + 14.0 + low * 0.3), wave.frame_at(body.time + 0.07 * (i + rows)), _clear(alpha), body.way.x > 0.0)
		else:
			var wall: EffectPicture = EffectBook.fusion("swell")
			var tiles: int = maxi(1, roundi(body.size / _TILE - 0.2))
			for i: int in range(-tiles, tiles + 1):
				wall.stand(canvas, body.at + Vector2(i * _TILE, 14.0 + low * 0.3), wall.frame_at(body.time), _clear(alpha))
			for i: int in _SPRAY * 2: # the ends of the wall break up into spray
				var end: float = 1.0 if i % 2 == 0 else -1.0
				var beat: float = body.time * 4.0 + i * 0.41
				var up: Vector2 = Vector2(end * ((tiles + 0.5) * _TILE - 3.0 + 6.0 * AttackPaint.swing(i, floori(beat))), 14.0 - 40.0 * floorf(i / 2.0) / _SPRAY)
				_play(canvas, splash, body.at + up, fposmod(beat, 1.0) / 4.0, _clear(alpha), end < 0.0)
		for i: int in 8: # spray along the edge
			var beat: float = body.time * 3.4 + i * 0.37
			var place: float = body.size * AttackPaint.swing(i, floori(beat), 4) * 1.05
			var age: float = fposmod(beat, 1.0) / 3.4
			var ahead: Vector2 = body.way * (15.0 + 6.0 * AttackPaint.noise(i)) if body.way.y >= 0.0 else Vector2(0, -44) # from behind only the crest is seen
			_play(canvas, splash, body.at + ahead + body.way.orthogonal() * place + Vector2(0, 6), age, _clear(alpha))
