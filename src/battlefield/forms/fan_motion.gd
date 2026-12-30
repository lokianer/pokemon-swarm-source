class_name FanMotion
extends FlyingMotion
## Several slim things in a row side by side, which opens on its way.

const _ROW: float = 7.0 # pixels between two of them at the start
const _MOST_ROW: float = 14.0
const _WIDER: float = 0.5 # pixels a thick one hits further for each pixel of a wider row, so that it is as strong as the others
const _BEHIND: float = 9.0 # pixels between the small things that follow


func use(slot: AttackSlot) -> bool:
	var values: AttackLevel = slot.values()
	var from: Vector2 = _field.user(slot).middle()
	var targets: Array[Enemy] = _field.swarm.nearest(from, slot.attack.reach)
	if targets.is_empty():
		return false
	var way: Vector2 = (targets[0].middle() - from).normalized()
	var row: float = _ROW
	var look: TypeLook = TypeLook.of_attack(slot.attack)
	if look.own.has(EffectBook.Part.FAN): # coins, whirls and tails are thicker than leaves and needles
		row = clampf(maxf(look.fan.size.x, look.fan.size.y), _ROW, _MOST_ROW)
	for i: int in values.count:
		var place: float = i - (values.count - 1) * 0.5
		var body: Body = _launch(slot, way.rotated(place * _shared.spread), -place * row)
		body.size += (row - _ROW) * _WIDER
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
		picture.paint(canvas, body.at, frame, Color(1.0, 1.0, 1.0, alpha), body.way.x < 0.0 and picture.directions == 1, false, body.large)
