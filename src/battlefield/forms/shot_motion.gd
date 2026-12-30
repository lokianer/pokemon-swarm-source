class_name ShotMotion
extends FlyingMotion
## Balls that fly at the closest enemies. If there are fewer enemies than balls, the rest spreads.

const _DROP: float = 0.045 # seconds from one piece of the trail to the next
const _PIECES: int = 3


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var targets: Array[Enemy] = _field.swarm.nearest(from, slot.attack.reach, values.count)
	if targets.is_empty():
		return false
	for i: int in values.count:
		var turn: int = floori(float(i) / targets.size())
		var fan: float = _shared.spread * ceilf(turn * 0.5) * (1.0 if turn % 2 == 1 else -1.0)
		_launch(slot, (targets[i % targets.size()].middle() - from).normalized().rotated(fan))
	return true


## What it loses stays where it was lost and gets smaller.
func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var flown: Vector2 = body.way * body.slot.attack.shot_speed
		var trail: EffectPicture = body.look.trail
		var newest: int = floori(body.time / _DROP)
		for i: int in range(maxi(0, newest - _PIECES + 1), newest + 1):
			var age: float = body.time - i * _DROP
			var at: Vector2 = body.at - flown * age - body.way * 8.0 + Vector2(AttackPaint.swing(i), AttackPaint.swing(i, 1)) * 2.5
			trail.paint(canvas, at, trail.frame_after(age / (_DROP * _PIECES)))
		body.look.fly.paint(canvas, body.at, body.look.fly.frame_at(body.time, body.way), Color(1.0, 1.0, 1.0, clampf((body.until - body.time) * 10.0, 0.0, 1.0)),
				body.way.x < 0.0 and body.look.fly.directions == 1 and body.look.own.has(EffectBook.Part.FLY), false, body.large)
