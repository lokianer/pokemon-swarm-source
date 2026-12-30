class_name SlashMotion
extends AttackMotion
## Strikes right next to the body: claws for what cuts, jaws for what bites, a fist for what punches.

const _SHOWN: float = 0.26
const _AGAIN: float = 0.07 # seconds from one mark to the next of a strong attack
const _CLOSE: float = 0.45 # share of the time until jaws are shut


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var targets: Array[Enemy] = _field.swarm.nearest(from, slot.attack.reach + values.size * 0.6)
	if targets.is_empty():
		return false
	var angle: float = (targets[0].middle() - from).angle()
	var struck: Dictionary[int, bool] = {}
	for i: int in values.count:
		var way: Vector2 = Vector2.from_angle(angle + TAU * i / values.count)
		var body: Body = _add(slot, from + way * slot.attack.reach, way, _SHOWN)
		for enemy: Enemy in _field.swarm.near(body.at, values.size):
			if not struck.has(enemy.number):
				struck[enemy.number] = true
				_field.strike(enemy, slot, way)
	return true


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var move: MoveRecord = body.slot.attack.move
		if body.look.own.has(EffectBook.Part.MARK) and body.look.mark.frames > 1 and not body.look.mark.loops: # a stroke, a fist may burn on
			_marks(canvas, body)
		elif body.look.own.has(EffectBook.Part.MARK):
			_fist(canvas, body, body.look.mark, Color.WHITE)
		elif move and move.biting:
			_jaws(canvas, body)
		elif move and move.punching and body.look.kind != PokeType.Kind.FIGHTING:
			_fist(canvas, body, EffectBook.shared("fist"), body.look.light.lerp(Color.WHITE, 0.4))
		else:
			_marks(canvas, body)


## One mark, from the third level on a second one across it, and one more at the last.
func _marks(canvas: CanvasItem, body: Body) -> void:
	var picture: EffectPicture = body.look.mark
	for i: int in 1 + floori(body.slot.level / 3.0) + floori(body.slot.level / 5.0):
		var progress: float = (body.time - i * _AGAIN) / (_SHOWN - _AGAIN * 0.5)
		if progress >= 0.0 and progress < 1.0:
			var at: Vector2 = body.at + body.way * (i * 5.0) + body.way.orthogonal() * (0.0 if i == 0 else 7.0 if i == 1 else -7.0)
			picture.paint(canvas, at, picture.frame_after(progress), Color.WHITE, (body.way.x < 0.0) != (i == 1), false, body.large)


func _jaws(canvas: CanvasItem, body: Body) -> void:
	var teeth: EffectPicture = EffectBook.shared("teeth")
	var progress: float = _progress(body)
	var gap: float = lerpf(body.size + 4.0, 5.0, minf(1.0, progress / _CLOSE))
	var tint: Color = Color(body.look.light.lerp(Color.WHITE, 0.5), clampf((1.0 - progress) * 3.0, 0.0, 1.0))
	teeth.paint(canvas, body.at - Vector2(0, gap), 0, tint, false, false, body.large)
	teeth.paint(canvas, body.at + Vector2(0, gap), 0, tint, false, true, body.large)
	if progress > _CLOSE:
		var hit: EffectPicture = body.look.hit
		hit.paint(canvas, body.at, hit.frame_after((progress - _CLOSE) / (1.0 - _CLOSE)))


func _fist(canvas: CanvasItem, body: Body, fist: EffectPicture, tint: Color) -> void:
	var progress: float = _progress(body)
	var hit: EffectPicture = body.look.hit
	hit.paint(canvas, body.at + body.way * 5.0, hit.frame_after(progress))
	if progress < 0.7:
		fist.paint(canvas, body.at + body.way * lerpf(-9.0, 3.0, minf(1.0, progress * 3.0)), fist.frame_at(body.time, body.way) if fist.loops else 0, tint, body.way.x < 0.0, false, body.large)
