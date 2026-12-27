class_name FlyingMotion
extends AttackMotion
## What flies straight and passes a few enemies: base of the fan and the shot.

## Seconds it still flies when it is used up. In a thick crowd it hits at once, without this nobody would ever see it.
const _SPENT: float = 0.18


## `aside`: pixels to the side of the middle where it starts.
func _launch(slot: AttackSlot, way: Vector2, aside: float = 0.0) -> Body:
	return _add(slot, _field.user(slot).middle() + way * 8.0 + way.orthogonal() * aside, way, slot.attack.reach / slot.attack.shot_speed)


func _move(body: Body, delta: float) -> void:
	body.at += body.way * body.slot.attack.shot_speed * delta
	if body.left < 0:
		return
	for enemy: Enemy in _field.swarm.near(body.at, body.size):
		if body.hit.has(enemy.number):
			continue
		body.hit[enemy.number] = body.time
		_field.strike(enemy, body.slot, body.way)
		body.left -= 1
		if body.left < 0:
			body.until = minf(body.until, body.time + _SPENT)
			break
