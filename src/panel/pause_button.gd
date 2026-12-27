class_name PauseButton
extends TouchButton
## The slanted button that a thumb finds without looking.

var plan: PanelPlan = PanelPlan.new(ScreenPlan.PANEL)
var ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)

var _is_down: bool = false


func lay_out(new_plan: PanelPlan, new_ramp: PackedColorArray) -> void:
	plan = new_plan
	ramp = new_ramp
	queue_redraw()


func _has_point(at: Vector2) -> bool:
	return plan.pause.grow(3.0).has_point(Slant.to_plane(at))


func _look_pressed(down: bool) -> void:
	_is_down = down
	queue_redraw()


func _draw() -> void:
	var area: Rect2 = plan.pause
	Slant.fill(self, Rect2(area.position.x - 6.0, area.position.y, 3.0, area.size.y), ramp[Ramp.MID])
	Slant.fill(self, area, ramp[Ramp.MID] if _is_down else ramp[Ramp.DEEP])
	var middle: Vector2 = plan.middle_of(area)
	var at: Vector2 = Slant.to_plane(middle)
	for side: float in [-6.0, 3.0]:
		Slant.fill(self, Rect2(at.x + side, at.y - 8.0, 5.0, 16.0), ramp[Ramp.GLOW])
