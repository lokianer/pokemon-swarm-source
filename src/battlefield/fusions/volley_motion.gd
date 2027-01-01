class_name VolleyMotion
extends FusionMotion
## Many things fly or roll one after the other from the user into the crowd, each hits everybody on its way. For several shows, with
## the values under "motion" in fusion_shows.json.

const _BOUNCE: float = 0.42 # seconds

var _thing: String = ""
var _count: int = 8
var _first: float = 0.2
var _every: float = 0.1
## They turn round at the end and come back.
var _returns: bool = false
## Also on their way back they push everybody away from the user.
var _pushes: bool = false
## How far they stray: radians to each side, and pixels beside the user where they begin.
var _spread: float = 0.0
var _beside: float = 0.0
## Side by side like the ribs of a fan instead of by chance.
var _even: bool = false
## Pixels upwards at each bounce, zero for those that fly.
var _bounces: float = 0.0
## The picture shows it on its way to the right, so to the left it is mirrored.
var _mirrors: bool = false
## A picture that it leaves on the ground every so many pixels.
var _trail: String = ""
var _trail_every: float = 34.0
## Small things that sink down behind it.
var _sheds: String = ""
var _sheds_every: float = 40.0
## Links between the user and the thing.
var _chain: String = ""
var _chain_every: float = 9.0
## Shown on everybody who is hit.
var _strike_picture: String = ""
## Only one of so many hits shows it, or it would cover everything.
var _strike_each: int = 1
## A net below the user.
var _web: String = ""
var _web_grows: int = 4
var _web_beats: int = 4
## Something large behind the user, with its pictures in the same order as those of a net.
var _crown: String = ""
var _crown_high: float = 30.0
var _crown_grows: int = 4
var _crown_beats: int = 6


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	var way: Vector2 = _way_to_crowd(slot, from)
	if way == Vector2.ZERO:
		return false
	_add(slot, from, way, _begins(_count - 1) + slot.attack.reach * (2.0 if _returns else 1.0) / slot.attack.shot_speed + 0.4)
	return true


func _begins(i: int) -> float:
	return _first + i * _every


## `points` are the places from which they have started.
func _move(body: Body, _delta: float) -> void:
	if body.points.size() < _count:
		body.at = _field.user(body.slot).middle()
	while body.points.size() < _count and body.time >= _begins(body.points.size()):
		body.points.append(body.at + body.way.orthogonal() * _beside * AttackPaint.swing(body.points.size(), 81))
	for i: int in body.points.size():
		if _is_over(body, i):
			continue
		var comes_back: bool = _gone(body, i) > body.slot.attack.reach
		var way: Vector2 = _way(body, i)
		for enemy: Enemy in _field.swarm.near(_place(body, i), body.size):
			var number: int = (enemy.number * _count + i) * 2 + (1 if comes_back else 0)
			if not body.hit.has(number):
				body.hit[number] = body.time
				if _strike_picture and (enemy.number + i) % _strike_each == 0:
					_show_hit(body, enemy.middle())
				_field.strike(enemy, body.slot, -way if comes_back and not _pushes else way)


func _gone(body: Body, i: int) -> float:
	return (body.time - _begins(i)) * body.slot.attack.shot_speed


func _is_over(body: Body, i: int) -> bool:
	return _gone(body, i) > body.slot.attack.reach * (2.0 if _returns else 1.0)


func _way(body: Body, i: int) -> Vector2:
	return body.way.rotated(_spread * (2.0 * i / maxf(1.0, _count - 1.0) - 1.0 if _even else AttackPaint.swing(i, 82)))


## On its way back it ends at the user, wherever that is by then.
func _place(body: Body, i: int) -> Vector2:
	var reach: float = body.slot.attack.reach
	var gone: float = _gone(body, i)
	var turn: Vector2 = body.points[i] + _way(body, i) * minf(gone, reach)
	return turn if gone <= reach else turn.lerp(_field.user(body.slot).middle(), minf(1.0, gone / reach - 1.0))


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if _web and _crown.is_empty(): # one of them is enough
			_net(canvas, _web, body.at + Vector2(0, 7), body.time, _begins(_count), _web_grows, _web_beats, body.large)
		if _crown:
			_net(canvas, _crown, body.at - Vector2(0, _crown_high), body.time, _begins(_count), _crown_grows, _crown_beats, 1.0, 1.0)
		for i: int in body.points.size():
			var gone: float = _gone(body, i)
			var way: Vector2 = _way(body, i)
			if _trail:
				var trail: EffectPicture = EffectBook.fusion(_trail)
				var lasts: float = trail.duration() * body.slot.attack.shot_speed
				for part: int in range(maxi(1, ceili((gone - lasts) / _trail_every)), floori(minf(gone, body.slot.attack.reach) / _trail_every) + 1):
					_play(canvas, trail, body.points[i] + way * part * _trail_every + Vector2(0, 8), (gone - part * _trail_every) / body.slot.attack.shot_speed, Color.WHITE, (i + part) % 2 == 0, body.large)
			if _sheds:
				_paint_sheds(canvas, body, i)
			if _bounces > 0.0 and gone < body.slot.attack.reach:
				AttackPaint.shadow(canvas, body.points[i] + way * gone + Vector2(0, 14), 30.0)


func paint_air(canvas: CanvasItem) -> void:
	var thing: EffectPicture = EffectBook.fusion(_thing)
	for body: Body in bodies:
		for i: int in body.points.size():
			if not _is_over(body, i):
				var at: Vector2 = _place(body, i)
				if _chain:
					_paint_chain(canvas, at)
				var fades: float = 1.0 if _returns else (body.slot.attack.reach - _gone(body, i)) / 16.0
				var up: float = _bounces * absf(sin((body.time - _begins(i)) / _BOUNCE * PI))
				var way: Vector2 = _way(body, i)
				thing.paint(canvas, at - Vector2(0, up), thing.frame_at(body.time + i * 0.07, way), _clear(fades), _mirrors and body.way.x < 0.0, false, body.large)
		if _strike_picture:
			_paint_hits(canvas, body, EffectBook.fusion(_strike_picture))


func _paint_chain(canvas: CanvasItem, to: Vector2) -> void:
	var link: EffectPicture = EffectBook.fusion(_chain)
	var from: Vector2 = _field.user(bodies[0].slot).middle()
	var way: Vector2 = (to - from).normalized()
	for i: int in range(1, floori(from.distance_to(to) / _chain_every)):
		link.paint(canvas, from + way * i * _chain_every, link.frame_at(0.0, way))


func _paint_sheds(canvas: CanvasItem, body: Body, i: int) -> void:
	var shed: EffectPicture = EffectBook.fusion(_sheds)
	var lasts: float = 0.8 if shed.loops else shed.duration()
	var speed: float = body.slot.attack.shot_speed
	for part: int in range(1, floori(body.slot.attack.reach / _sheds_every) + 1):
		var age: float = (_gone(body, i) - part * _sheds_every) / speed
		if age >= 0.0 and age < lasts:
			var astray: Vector2 = Vector2(AttackPaint.swing(i, part, 85), AttackPaint.swing(i, part, 86)) * 9.0
			shed.paint(canvas, body.points[i] + _way(body, i) * part * _sheds_every + astray + Vector2(3.0 * sin(age * 7.0 + i), 16.0 * age), shed.frame_at(age), _clear((lasts - age) * 5.0), i % 2 == 0)
