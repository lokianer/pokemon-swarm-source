class_name SwingMotion
extends FusionMotion
## Something heavy circles around the user, alone or several of them side by side. For several shows, with the values under "motion"
## in fusion_shows.json.

const _FADE: float = 0.22 # seconds
const _FLAT: float = 0.86

var _thing: String = ""
var _count: int = 1
var _lasts: float = 1.6
var _turns: float = 1.5
## Pixels from the user to its middle, at the beginning and at the end.
var _near: float = 48.0
var _far: float = 48.0
## Its foot is on the ground.
var _stands: bool = false
## It also hits everybody between the user and itself.
var _sweeps: bool = false
var _again: float = 0.4
## A picture that follows it: so many radians behind and so many pixels further out.
var _trail: String = ""
var _trail_behind: float = 0.5
var _trail_out: float = 0.0
## Links between the user and the thing.
var _chain: String = ""
var _chain_every: float = 10.0
var _strike_picture: String = ""
## Only every so many of them shows it, or it would cover everything.
var _strike_each: int = 2
## Small things that fly off it.
var _spray: String = ""
var _web: String = ""
var _web_grows: int = 4
var _web_beats: int = 4
## Below 1 the net grows slower than its picture says, to keep up with what circles above it.
var _web_pace: float = 1.0
## The net has no beginning and no end of its own.
var _web_loops: bool = false


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from, way.rotated(-0.9), _lasts + 0.3)
	return true


func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	if body.time > _lasts:
		return
	for i: int in _count:
		var place: Vector2 = _place(body, i, body.time)
		var found: Array[Enemy] = _field.swarm.in_line(body.at, place, body.size) if _sweeps else _field.swarm.near(place, body.size)
		for enemy: Enemy in found:
			if body.time - body.hit.get(enemy.number, -9.0) >= _again:
				body.hit[enemy.number] = body.time
				if _strike_picture and enemy.number % _strike_each == 0:
					_show_hit(body, enemy.middle())
				_field.strike(enemy, body.slot, (enemy.middle() - body.at).normalized())


## Radians around the user. It has to get going first.
func _angle(body: Body, i: int, time: float) -> float:
	var share: float = clampf(time / _lasts, 0.0, 1.0)
	return body.way.angle() + TAU * (float(i) / _count + _turns * lerpf(share * share, share, 0.55))


func _place(body: Body, i: int, time: float) -> Vector2:
	return body.at + Vector2.from_angle(_angle(body, i, time)) * Vector2(1.0, _FLAT) * lerpf(_near, _far, clampf(time / _lasts, 0.0, 1.0))


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if _web and _web_loops:
			var web: EffectPicture = EffectBook.fusion(_web)
			web.paint(canvas, body.at + Vector2(0, 7), web.frame_at(body.time), _clear(_FAINT * _shown(body)), false, false, body.large)
		elif _web:
			_net(canvas, _web, body.at + Vector2(0, 7), body.time * _web_pace, (_lasts - 0.1) * _web_pace, _web_grows, _web_beats, body.large)
		if not _stands and body.time < _lasts:
			for i: int in _count:
				AttackPaint.shadow(canvas, _place(body, i, body.time) + Vector2(0, 18), 34.0, _shown(body))


func paint_air(canvas: CanvasItem) -> void:
	var thing: EffectPicture = EffectBook.fusion(_thing)
	for body: Body in bodies:
		var order: Array[int] = []
		order.assign(range(_count))
		order.sort_custom(func(a: int, b: int) -> bool: return _place(body, a, body.time).y < _place(body, b, body.time).y)
		for i: int in order:
			if body.time >= _lasts:
				break
			var at: Vector2 = _place(body, i, body.time)
			var way: Vector2 = Vector2.from_angle(_angle(body, i, body.time))
			if _trail and body.time > 0.12:
				var trail: EffectPicture = EffectBook.fusion(_trail)
				var behind: Vector2 = way.rotated(-_trail_behind)
				trail.paint(canvas, body.at + behind * Vector2(1.0, _FLAT) * (body.at.distance_to(at) + _trail_out), trail.frame_at(0.0, behind), _clear(_shown(body)), false, false, body.large)
			if _chain:
				var link: EffectPicture = EffectBook.fusion(_chain)
				for part: int in range(1, floori(body.at.distance_to(at) / _chain_every)):
					link.paint(canvas, body.at.lerp(at, part * _chain_every / body.at.distance_to(at)), link.frame_at(0.0, at - body.at), _clear(_shown(body)))
			if _stands:
				thing.stand(canvas, at + Vector2(0, 12), thing.frame_at(body.time + 0.13 * i), _clear(_shown(body)), false, body.large)
			else:
				thing.paint(canvas, at, thing.frame_at(body.time, way), _clear(_shown(body)), false, false, body.large)
			if _spray:
				_paint_spray(canvas, body, i)
		if _strike_picture:
			_paint_hits(canvas, body, EffectBook.fusion(_strike_picture))


func _paint_spray(canvas: CanvasItem, body: Body, i: int) -> void:
	var spray: EffectPicture = EffectBook.fusion(_spray)
	for part: int in 4:
		var turn: float = body.time / spray.duration() + part * 0.25
		var age: float = fposmod(turn, 1.0) * spray.duration()
		var number: int = floori(turn) * 4 + part
		var begun: Vector2 = _place(body, i, maxf(0.0, body.time - age))
		spray.paint(canvas, begun + Vector2(AttackPaint.swing(number, i, 87) * 26.0, AttackPaint.swing(number, i, 88) * 24.0 - 14.0), spray.frame_at(age), _clear(_shown(body)), number % 2 == 0)


func _shown(body: Body) -> float:
	return clampf(minf(body.time, _lasts - body.time) / _FADE, 0.0, 1.0)
