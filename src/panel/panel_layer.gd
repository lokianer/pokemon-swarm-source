class_name PanelLayer
extends Control
## One layer of the lower screen in the round. All of them are as large as the screen and draw on the same slanted plane.
## As on the pages of the menus, the colour of a drawing order is a light and its alpha says how much it covers of a picture's
## own colours, so everything else has to be drawn without transparency.

const _TINT: Shader = preload("res://src/menu/look/tint.gdshader")

static var _paint: ShaderMaterial

var plan: PanelPlan = PanelPlan.new(ScreenPlan.PANEL)
## The light of the leader's type.
var ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)


func _init() -> void:
	if _paint == null:
		_paint = ShaderMaterial.new()
		_paint.shader = _TINT
	material = _paint


func lay_out(new_plan: PanelPlan, new_ramp: PackedColorArray) -> void:
	plan = new_plan
	ramp = new_ramp
	queue_redraw()
