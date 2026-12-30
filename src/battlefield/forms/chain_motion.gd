class_name ChainMotion
extends AttackMotion
## Jumps from one enemy to the next closest: lightning for electric attacks, something that leaps on for the others.

const _SHOWN: float = 0.2 # seconds after the last jump
const _STABS: int = 2 # with a horn, for everybody on the way
const _CHOICE: int = 10 # enemies to choose from for each chain


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var targets: Array[Enemy] = _starts(from, slot.attack.reach, values.count)
	if targets.is_empty():
		return false
	var struck: Dictionary[int, bool] = {}
	for target: Enemy in targets:
		struck[target.number] = true
	for target: Enemy in targets:
		var body: Body = _add(slot, from, Vector2.RIGHT, _shared.again * values.pierce + _SHOWN)
		body.points.append(from)
		var next: Enemy = target
		while next != null:
			struck[next.number] = true
			var at: Vector2 = next.middle()
			var last: Vector2 = body.points[body.points.size() - 1]
			body.points.append(at)
			_field.strike(next, slot, (at - last).normalized(), _shared.again * (body.points.size() - 2))
			next = _closest(at, values.size, struck) if body.points.size() <= values.pierce + 1 else null
	return true


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var jumps: int = body.points.size() - 1
		for i: int in jumps:
			var age: float = body.time - _shared.again * i
			if age < 0.0:
				break
			var a: Vector2 = body.points[i]
			var b: Vector2 = body.points[i + 1]
			if body.look.kind == PokeType.Kind.ELECTRIC and not body.look.own.has(EffectBook.Part.JUMP):
				if age < _SHOWN:
					AttackPaint.lightning(canvas, a, b, floori(age / _SHOWN * 3.0), roundi(a.x + b.y) + floori(age / 0.07))
			elif body.look.own.has(EffectBook.Part.JUMP) and body.look.jump.directions > 1:
				_stab(canvas, body, b, i, age / _SHOWN)
			elif body.look.count > 0:
				_scurry(canvas, body, a, b, age / _SHOWN)
			else:
				_leap(canvas, body, a, b, age / _shared.again)


## Where the chains begin: the closest enemy, then others in directions as different as possible. Otherwise the first chain
## would take the enemies away from the next ones.
func _starts(from: Vector2, within: float, count: int) -> Array[Enemy]:
	var close: Array[Enemy] = _field.swarm.nearest(from, within, count * _CHOICE)
	var starts: Array[Enemy] = close.slice(0, 1)
	while starts.size() < mini(count, close.size()):
		var best: Enemy = null
		var widest: float = -1.0
		for enemy: Enemy in close:
			var gap: float = PI
			for other: Enemy in starts:
				gap = -1.0 if other == enemy else minf(gap, absf(angle_difference((enemy.middle() - from).angle(), (other.middle() - from).angle())))
			if gap > widest:
				widest = gap
				best = enemy
		if best == null:
			break
		starts.append(best)
	return starts


func _closest(at: Vector2, within: float, struck: Dictionary[int, bool]) -> Enemy:
	var best: Enemy = null
	var gap: float = INF
	for enemy: Enemy in _field.swarm.near(at, within):
		var away: float = enemy.middle().distance_squared_to(at)
		if away < gap and not struck.has(enemy.number):
			gap = away
			best = enemy
	return best


## What leaps from one to the next, in a small bow. It leaves a little behind.
func _leap(canvas: CanvasItem, body: Body, from: Vector2, to: Vector2, progress: float) -> void:
	var trail: EffectPicture = body.look.trail
	for i: int in range(1, 4):
		var share: float = i / 4.0
		var age: float = (progress - share) * _shared.again / _SHOWN
		if age >= 0.0 and age < 1.0:
			trail.paint(canvas, _bow(from, to, share), trail.frame_after(age))
	if progress < 1.0:
		var picture: EffectPicture = body.look.jump
		picture.paint(canvas, _bow(from, to, progress), picture.frame_at(body.time, to - from), Color.WHITE, to.x < from.x and picture.directions == 1, false, body.large)


## Small animals that run from one to the next in a file, each with little hops.
func _scurry(canvas: CanvasItem, body: Body, from: Vector2, to: Vector2, progress: float) -> void:
	var picture: EffectPicture = body.look.jump
	for i: int in body.look.count:
		var share: float = progress * 1.6 - i * 0.3
		if share >= 0.0 and share <= 1.0:
			picture.paint(canvas, from.lerp(to, share) - Vector2(0, absf(sin(share * TAU)) * 4.0), picture.frame_at(body.time + i * 0.1), Color.WHITE, to.x < from.x, false, body.large)


## Horns that thrust from the lower right and the upper left by turns, as in the games.
func _stab(canvas: CanvasItem, body: Body, at: Vector2, number: int, progress: float) -> void:
	if progress >= 1.0:
		return
	var stab: int = floori(progress * _STABS)
	var way: Vector2 = Vector2(-1, -1) if (number + stab) % 2 == 0 else Vector2(1, 1)
	var picture: EffectPicture = body.look.jump
	picture.paint(canvas, at - way * lerpf(16.0, 4.0, minf(1.0, fposmod(progress * _STABS, 1.0) * 1.6)), picture.frame_at(0.0, way), Color.WHITE, false, false, body.large)


func _bow(from: Vector2, to: Vector2, share: float) -> Vector2:
	return from.lerp(to, share) - Vector2(0, sin(share * PI) * minf(9.0, from.distance_to(to) * 0.2))
