class_name RingsMotion
extends FusionMotion
## Rings run outwards from the user, one after the other, and hit whoever they pass. For several shows, with the values under "motion" in
## fusion_shows.json.

const _WIDE: int = 3 # lines that make up one ring

var _count: int = 3
var _first: float = 0.1
## Seconds from one ring to the next.
var _every: float = 0.35
var _tint: String = "ffffff"
## Colour of the thin second line behind each.
var _after: String = ""
## Shown on everybody who is hit.
var _strike_picture: String = ""
var _strike_each: int = 2


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, from, Vector2.RIGHT, _first + _every * (_count - 1) + slot.attack.reach / slot.attack.shot_speed + 0.4)
	return true


func _out(body: Body, ring: int) -> float:
	return (body.time - _first - ring * _every) * body.slot.attack.shot_speed


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	for ring: int in _count:
		var out: float = _out(body, ring)
		if out < 0.0 or out > body.slot.attack.reach:
			continue
		for enemy: Enemy in _field.swarm.near(body.at, out + body.size):
			var number: int = enemy.number * _count + ring
			if not body.hit.has(number) and enemy.middle().distance_to(body.at) > out - body.size:
				body.hit[number] = body.time
				if _strike_picture and (enemy.number + ring) % _strike_each == 0:
					_show_hit(body, enemy.middle())
				_field.strike(enemy, body.slot, (enemy.middle() - body.at).normalized())


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		for ring: int in _count:
			var out: float = _out(body, ring)
			if out < 8.0 or out > body.slot.attack.reach:
				continue
			var fades: float = clampf((1.0 - out / body.slot.attack.reach) * 4.0, 0.0, 1.0)
			if _after and out > 18.0:
				AttackPaint.ring(canvas, body.at, out - 8.0, Color(Color(_after), 0.8 * fades))
			for line: int in _WIDE:
				AttackPaint.ring(canvas, body.at, out - line * 1.5, Color(Color(_tint), fades * (1.0 - 0.2 * line)))


func paint_air(canvas: CanvasItem) -> void:
	if _strike_picture:
		for body: Body in bodies:
			_paint_hits(canvas, body, EffectBook.fusion(_strike_picture))
