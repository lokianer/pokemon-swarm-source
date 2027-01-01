class_name ArcsMotion
extends FusionMotion
## Lightning jumps out of the user to somebody near, and from there on to others. For several shows, with the values under "motion" in
## fusion_shows.json.

const _SHOWS: float = 0.24 # seconds that one can be seen
const _FLICKERS: float = 0.06

var _first: float = 0.12
var _every: float = 0.14
var _count: int = 8
## From one enemy to the next, and pixels that it can jump.
var _jumps: int = 1
var _far: float = 60.0
var _tint: String = "ffffff"
## Smooth rays of this colour instead of yellow lightning.
var _clean: bool = false
## Stands on everybody who is hit.
var _splash: String = ""
## Lies on the ground below them.
var _mark: String = ""


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, from, Vector2.RIGHT, _first + _every * _count + 1.0).left = 0
	return true


## `places` are where each one strikes, with its time as z. `points` are where each comes from, zero for the user. `left` counts the bolts.
func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	while body.left < _count and body.time >= _first + body.left * _every:
		_strike_from_user(body, body.left)
		body.left += 1


func _strike_from_user(body: Body, number: int) -> void:
	var around: Array[Enemy] = _field.swarm.near(body.at, body.slot.attack.reach)
	if around.is_empty():
		return
	body.hit.clear()
	var target: Enemy = around[floori(fposmod(number * 0.618 + 0.2, 1.0) * around.size())]
	var from: Vector2 = Vector2.ZERO
	for jump: int in _jumps + 1:
		var at: Vector2 = target.middle()
		body.places.append(Vector3(at.x, at.y, body.time + jump * 0.05))
		body.points.append(from)
		_hit_all(body, _field.swarm.near(at, body.size), from if from else body.at)
		from = at
		target = null
		var closest: float = _far
		for enemy: Enemy in _field.swarm.near(at, _far):
			if not body.hit.has(enemy.number) and absf(enemy.middle().distance_to(at) - _far * 0.7) < closest:
				closest = absf(enemy.middle().distance_to(at) - _far * 0.7)
				target = enemy
		if target == null:
			return


func paint_ground(canvas: CanvasItem) -> void:
	if _mark.is_empty():
		return
	for body: Body in bodies:
		for i: int in body.places.size():
			_play(canvas, EffectBook.fusion(_mark), _at(body, i) + Vector2(0, 6), body.time - body.places[i].z, Color.WHITE, i % 2 == 0, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var tint: Color = Color(_tint)
	for body: Body in bodies:
		for i: int in body.places.size():
			var age: float = body.time - body.places[i].z
			if _splash and age >= 0.0 and age < EffectBook.fusion(_splash).duration():
				var splash: EffectPicture = EffectBook.fusion(_splash)
				splash.stand(canvas, _at(body, i) + Vector2(0, 8), splash.frame_at(age), Color.WHITE, i % 2 == 0, body.large)
			if age >= 0.0 and age < _SHOWS:
				var from: Vector2 = body.points[i] if body.points[i] else body.at
				var number: int = i * 7 + floori(age / _FLICKERS)
				if _clean:
					_paint_bends(canvas, from, _at(body, i), number, Color(tint, 1.0 - age / _SHOWS * 0.6))
				else:
					AttackPaint.lightning(canvas, from, _at(body, i), floori(age / _SHOWS * 3.0), number, tint)


## Thick, white inside. A dark rim makes even a white one stand out from light ground.
static func _paint_bends(canvas: CanvasItem, from: Vector2, to: Vector2, number: int, tint: Color) -> void:
	var steps: int = maxi(2, roundi(from.distance_to(to) / 15.0))
	var side: Vector2 = (to - from).orthogonal().normalized()
	var bends: PackedVector2Array = [from.round()]
	for i: int in range(1, steps + 1):
		bends.append((from.lerp(to, float(i) / steps) + (side * 9.0 * AttackPaint.swing(number, i) if i < steps else Vector2.ZERO)).round())
	canvas.draw_polyline(bends, Color(tint.darkened(0.55), tint.a * 0.55), 8.0)
	canvas.draw_polyline(bends, tint, 6.0)
	canvas.draw_polyline(bends, Color(1.0, 1.0, 1.0, tint.a), 3.0)


func _at(body: Body, i: int) -> Vector2:
	return Vector2(body.places[i].x, body.places[i].y)
