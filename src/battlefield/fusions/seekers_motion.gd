class_name SeekersMotion
extends FusionMotion
## Things rise from a ring around the user, turn round and fly each to somebody else, where they burst. Or they are torn out
## of whoever is hit and drawn to the user. For several shows, with the
## values under "motion" in fusion_shows.json.

const _WIDE: float = 74.0 # pixels that they swing out

var _thing: String = ""
var _count: int = 12
var _first: float = 0.3
var _every: float = 0.08
## Seconds that one is on its way.
var _flies: float = 0.6
var _splash: String = ""
var _web: String = ""
var _web_grows: int = 4
var _web_beats: int = 4
## They come from the enemies to the user, who hits at once.
var _pulls: bool = false
## The picture shows it on its way to the right, so to the left it is mirrored.
var _mirrors: bool = false
## Something large at the user, with its pictures in the same order as those of a net.
var _crown: String = ""
var _crown_high: float = 30.0
var _crown_grows: int = 4
var _crown_beats: int = 6


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	_add(slot, from, Vector2.RIGHT, _begins(_count - 1) + _flies + maxf(0.4, EffectBook.fusion(_splash).duration())).left = 0
	return true


func _begins(i: int) -> float:
	return _first + i * _every


## Seconds after its beginning at which one hits.
func _hits_after() -> float:
	return 0.0 if _pulls else _flies


## `points` are in pairs: where one has begun, and where it goes. `left` is the number of the next one that arrives.
func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	while body.targets.size() < _count and body.time >= _begins(body.targets.size()):
		_send(body, body.targets.size())
	for i: int in range(body.left, body.targets.size()): # they follow whoever they have chosen
		if body.targets[i] and body.targets[i].alive and body.targets[i].number == body.numbers[i]:
			body.points[i * 2 + 1] = body.targets[i].middle()
	while body.left < body.targets.size() and body.time >= _begins(body.left) + _hits_after():
		body.hit.clear()
		_hit_all(body, _field.swarm.near(body.points[body.left * 2 + 1], body.size), body.points[body.left * 2 + 1])
		body.left += 1


func _send(body: Body, i: int) -> void:
	var around: Array[Enemy] = _field.swarm.near(body.at, body.slot.attack.reach)
	var target: Enemy = around[floori(fposmod(i * 0.618 + 0.2, 1.0) * around.size())] if not around.is_empty() else null
	body.targets.append(target)
	body.numbers.append(target.number if target else 0)
	body.points.append(body.at)
	body.points.append(target.middle() if target else body.at + Vector2.from_angle(i * 2.4) * body.slot.attack.reach * 0.7)


## Out to the side first, then in a bend to its target.
func _place(body: Body, i: int, share: float) -> Vector2:
	var from: Vector2 = body.points[i * 2]
	var to: Vector2 = body.points[i * 2 + 1]
	if _pulls:
		var aside: Vector2 = (body.at - to).orthogonal() * 0.35 * AttackPaint.swing(i, 87)
		return to.bezier_interpolate(to + aside, to.lerp(body.at, 0.5) + aside, body.at, share)
	var out: Vector2 = from + Vector2.from_angle(TAU * i * 0.382) * Vector2(1.0, 0.8) * _WIDE
	return from.bezier_interpolate(out, out.lerp(to, 0.5), to, share)


func paint_ground(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		if _web and _crown.is_empty(): # one of them is enough
			_net(canvas, _web, body.at + Vector2(0, 7), body.time, _begins(_count), _web_grows, _web_beats, body.large)
		if _crown:
			_net(canvas, _crown, body.at - Vector2(0, _crown_high), body.time, _begins(_count) + (_flies if _pulls else 0.0), _crown_grows, _crown_beats, 1.0, 1.0)


func paint_air(canvas: CanvasItem) -> void:
	var thing: EffectPicture = EffectBook.fusion(_thing)
	var splash: EffectPicture = EffectBook.fusion(_splash)
	for body: Body in bodies:
		for i: int in body.targets.size():
			var age: float = body.time - _begins(i)
			if age < _flies:
				var share: float = pow(age / _flies, 1.3)
				var at: Vector2 = _place(body, i, share)
				var way: Vector2 = _place(body, i, minf(1.0, share + 0.04)) - _place(body, i, maxf(0.0, share - 0.04))
				thing.paint(canvas, at, thing.frame_at(body.time + 0.1 * i, way), _clear(age * 10.0), _mirrors and way.x < 0.0, false, body.large)
			var since: float = age - _hits_after()
			if since >= 0.0 and since < splash.duration():
				splash.stand(canvas, body.points[i * 2 + 1] + Vector2(0, 10), splash.frame_at(since), Color.WHITE, i % 2 == 0, body.large)
