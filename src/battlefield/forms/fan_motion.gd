class_name FanMotion
extends FlyingMotion
## Several slim things in a row side by side, which opens on its way.

const _ROW: float = 7.0 # pixels between two of them at the start
const _BEHIND: float = 9.0 # pixels between the small things that follow


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var targets: Array[Enemy] = _field.swarm.nearest(from, slot.attack.reach)
	if targets.is_empty():
		return false
	var way: Vector2 = (targets[0].middle() - from).normalized()
	for i: int in values.count:
		var place: float = i - (values.count - 1) * 0.5
		_launch(slot, way.rotated(place * _shared.spread), -place * _ROW)
	return true


func paint_air(canvas: CanvasItem) -> void:
	for body: Body in bodies:
		var own: int = roundi(body.way.angle() * 200.0) # differs from one to the next
		var alpha: float = clampf((body.until - body.time) * 8.0, 0.0, 1.0)
		var dot: EffectPicture = EffectBook.shared("dot")
		for i: int in range(1, 3):
			if body.time * body.slot.attack.shot_speed > i * _BEHIND:
				dot.paint(canvas, body.at - body.way * (i * _BEHIND + 3.0) + Vector2(0, AttackPaint.swing(own, i) * 2.0), i, Color(body.look.main, alpha))
		var picture: EffectPicture = body.look.fan
		var frame: int = floori(AttackPaint.noise(own) * picture.frames) if picture.varied else picture.frame_at(body.time + AttackPaint.noise(own), body.way)
		picture.paint(canvas, body.at, frame, Color(1.0, 1.0, 1.0, alpha), body.way.x < 0.0 and picture.directions == 1)
