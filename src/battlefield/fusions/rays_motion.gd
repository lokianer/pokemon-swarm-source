class_name RaysMotion
extends FusionMotion
## Rays turn around the user. They come from an eye that opens above the user, or out of the user. The values are under "motion" in fusion_shows.json.

const _OPENS: float = 0.4 # seconds
const _CLOSES: float = 0.3
const _FLAT: float = 0.85
const _AGAIN: float = 0.5
const _GAZE: Color = Color("ff6ad8")
const _BRIGHT: Color = Color("fff0ff")
const _PIECE: float = 16.0 # pixels from one piece of a drawn ray to the next

var _eye: String = ""
var _high: float = 46.0
var _web: String = ""
var _burst: String = ""
## Pieces of a ray. Without it, it is a thin pink line.
var _ray: String = ""
var _rays: int = 1
var _turns: float = 1.0
## Seconds that they turn.
var _looks: float = 1.9


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from, way.rotated(-0.6), _OPENS + _looks + _CLOSES)
	return true


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	if not _is_open(body):
		return
	for ray: int in _rays:
		var seen: Array[Enemy] = _field.swarm.in_line(body.at, _end(body, ray, body.time), body.size)
		_hit_all(body, seen, body.at, _AGAIN)
		for enemy: Enemy in seen:
			if enemy.number % 3 == 0 and body.hit.get(enemy.number) == body.time:
				_show_hit(body, enemy.middle())


func _is_open(body: Body) -> bool:
	return body.time >= _OPENS and body.time < _OPENS + _looks


func _end(body: Body, ray: int, time: float) -> Vector2:
	return body.at + body.way.rotated(TAU * (_turns * smoothstep(-0.12, 1.12, (time - _OPENS) / _looks) + float(ray) / _rays)) * Vector2(1.0, _FLAT) * body.slot.attack.reach


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if _web:
			_net(canvas, _web, body.at + Vector2(0, 6), body.time, _OPENS + _looks, 4, 4, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var burst: EffectPicture = EffectBook.fusion(_burst)
	for body: Body in bodies:
		var eye: Vector2 = body.at - Vector2(0, _high if _eye else 0.0)
		if _is_open(body):
			for ray: int in _rays:
				_paint_ray(canvas, body, ray, eye)
				burst.paint(canvas, _end(body, ray, body.time), floori(body.time * burst.speed) % 3)
		_paint_hits(canvas, body, burst)
		if _eye:
			_net(canvas, _eye, eye, body.time, _OPENS + _looks, 4, 4, 1.0, 1.0)


func _paint_ray(canvas: CanvasItem, body: Body, ray: int, eye: Vector2) -> void:
	var end: Vector2 = _end(body, ray, body.time)
	if _ray:
		var piece: EffectPicture = EffectBook.fusion(_ray)
		var way: Vector2 = (end - eye).normalized()
		for i: int in range(1, ceili(eye.distance_to(end) / _PIECE)):
			piece.paint(canvas, eye + way * i * _PIECE, piece.frame_at(0.0, way), Color.WHITE, false, false, body.large)
		return
	for behind: int in range(4, 0, -1): # where it has just been
		AttackPaint.ray(canvas, eye, _end(body, ray, maxf(_OPENS, body.time - behind * 0.035)), Color(_GAZE, 0.5 - 0.1 * behind))
	AttackPaint.ray(canvas, eye, end, _GAZE, true)
	AttackPaint.ray(canvas, eye, end, _BRIGHT)
