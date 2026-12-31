class_name RainMotion
extends FusionMotion
## One thing after the other comes down from the sky onto somebody near the user and leaves its mark on the ground. For several
## shows, with the values under "motion" in fusion_shows.json.

const _HIGH: float = 150.0 # pixels
const _FADE: float = 0.3
const _HEAD: Vector2 = Vector2(8, -20) # from the end that hits to the middle of the picture

var _thing: String = ""
var _count: int = 12
var _first: float = 0.3
var _every: float = 0.12
## Seconds that one falls. Zero: it is there at once and stands on its place, like lightning.
var _falls: float = 0.0
## Pixels to the right for each pixel upwards. Zero: it comes straight down and stands upright.
var _slant: float = 0.5
## Onto one crowd after the other instead of somebody anywhere.
var _crowds: bool = false
var _mark: String = ""
## Something that stands on the place for a moment.
var _splash: String = ""
## Something above the user as long as it goes on.
var _crown: String = ""
var _crown_high: float = 34.0
## With these its pictures are in the same order as those of a net, else they all repeat.
var _crown_grows: int = 0
var _crown_beats: int = 0
## A net below the user.
var _web: String = ""
var _web_grows: int = 4
var _web_beats: int = 4
## Small things around each place that was hit.
var _mote: String = ""
var _motes: int = 3


func _init(field: Attacks, show: FusionShow) -> void:
	super(field, show.form)
	_read(show.motion)


func use(slot: AttackSlot) -> bool:
	var from: Vector2 = _field.user(slot).middle()
	if _field.swarm.nearest(from, slot.attack.reach).is_empty():
		return false
	var body: Body = _add(slot, from, Vector2.RIGHT, _hits(_count - 1) + EffectBook.fusion(_mark if _mark else _thing).duration() + 0.05)
	body.left = 0
	if _crowds:
		for goal: Vector2 in _places(slot, slot.attack.reach, _count):
			body.places.append(Vector3(goal.x, goal.y, 0.0))
	return true


## `points` are the places, chosen when something begins to fall. `left` is the number of the next one that arrives.
func _move(body: Body, _delta: float) -> void:
	body.at = _field.user(body.slot).middle()
	while body.points.size() < _count and body.time >= _hits(body.points.size()) - _falls:
		body.points.append(_aim(body, body.points.size()))
	while body.left < body.points.size() and body.time >= _hits(body.left):
		body.hit.clear()
		_hit_all(body, _field.swarm.near(body.points[body.left], body.size), body.points[body.left])
		body.left += 1


func _hits(i: int) -> float:
	return _first + _falls + i * _every


## Onto somebody else each time, all over the place. Next to the user if nobody is left.
func _aim(body: Body, i: int) -> Vector2:
	if i < body.places.size():
		return Vector2(body.places[i].x, body.places[i].y)
	var reach: float = body.slot.attack.reach
	var around: Array[Enemy] = _field.swarm.near(body.at, reach)
	if around.is_empty():
		return body.at + Vector2.from_angle(i * 2.4) * reach * 0.6
	return around[floori(fposmod(i * 0.618 + 0.3, 1.0) * around.size())].middle()


func paint_ground(canvas: CanvasItem) -> void:
	var mark: EffectPicture = EffectBook.fusion(_mark) if _mark else null
	for body: Body in bodies:
		if _web and _crown.is_empty(): # one of them is enough
			_net(canvas, _web, body.at + Vector2(0, 8), body.time, _hits(_count - 1), _web_grows, _web_beats, body.large)
		if mark == null:
			continue
		for i: int in body.left:
			_play(canvas, mark, body.points[i] + Vector2(0, 5), body.time - _hits(i), Color.WHITE, i % 2 == 0, body.large)


func paint_air(canvas: CanvasItem) -> void:
	var thing: EffectPicture = EffectBook.fusion(_thing)
	var head: Vector2 = _HEAD if _slant else Vector2(0, 8 - thing.foot)
	for body: Body in bodies:
		for i: int in body.points.size():
			var age: float = body.time - _hits(i)
			if _falls > 0.0 and age < 0.0:
				var high: float = _HIGH * -age / _falls
				thing.paint(canvas, body.points[i] + Vector2(high * _slant, -high) + head, thing.frame_at(body.time + i * 0.1), _clear((_falls + age) * 12.0), false, false, body.large)
			elif _falls <= 0.0 and age < thing.duration():
				thing.stand(canvas, body.points[i] + Vector2(0, 7), thing.frame_at(age), Color.WHITE, i % 2 == 0, body.large)
			if _splash and age >= 0.0:
				var splash: EffectPicture = EffectBook.fusion(_splash)
				if age < splash.duration():
					splash.stand(canvas, body.points[i] + Vector2(0, 8), splash.frame_at(age), Color.WHITE, i % 2 == 0, body.large)
			if _mote and age >= 0.0 and age < 0.7:
				_paint_motes(canvas, body.points[i], age, i)
		if _crown and _crown_beats > 0:
			_net(canvas, _crown, body.at - Vector2(0, _crown_high), body.time, _hits(_count - 1), _crown_grows, _crown_beats, 1.0, 1.0)
		elif _crown:
			var crown: EffectPicture = EffectBook.fusion(_crown)
			crown.paint(canvas, body.at - Vector2(0, _crown_high), crown.frame_at(body.time), _clear(minf(body.time, _hits(_count - 1) + _FADE - body.time) / _FADE))


func _paint_motes(canvas: CanvasItem, at: Vector2, age: float, i: int) -> void:
	for part: int in _motes:
		var way: Vector2 = Vector2.from_angle(TAU * (part / float(_motes) + AttackPaint.noise(i, part)))
		_play(canvas, EffectBook.fusion(_mote), at + way * (8.0 + 46.0 * sqrt(maxf(0.0, age))) - Vector2(0, 14.0 * age), age - 0.05 * part)
