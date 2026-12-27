class_name Glass
extends CanvasLayer
## What lies over the round on a single screen: the leader in the corner, a stick wherever the thumb comes down, and a button
## for the menu. Stick and button are not to be seen until a finger comes, and go when somebody steers with a real stick.

signal stick_moved(direction: Vector2)
signal pause_pressed

const _HIGH: float = 26.0 # button, in pixels
const _WIDE: float = 32.0
const _EDGE: float = 5.0

var badge: LeaderBadge = LeaderBadge.new()
var stick: TouchStick = TouchStick.new()
var _pause: PauseButton = PauseButton.new()


func _init() -> void:
	layer = 5 # over the field, under the menus
	for part: Control in [badge, stick, _pause]:
		add_child(part)
		part.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pause.flat = true
	_pause.focus_mode = Control.FOCUS_NONE
	stick.is_away = true
	stick.moved.connect(stick_moved.emit)
	stick.needed.connect(func() -> void: _pause.show())
	_pause.pressed.connect(pause_pressed.emit)
	_pause.resized.connect(_lay_out)


func _ready() -> void:
	_pause.visible = OS.has_feature("mobile")
	_lay_out()


## Somebody steers with a real stick or with keys.
func put_away() -> void:
	if not stick.is_held():
		stick.is_away = true
		_pause.hide()


func light_with(ramp: PackedColorArray) -> void:
	badge.ramp = ramp
	badge.queue_redraw()
	stick.ramp = ramp
	_pause.ramp = ramp
	stick.queue_redraw()
	_pause.queue_redraw()


func _process(_delta: float) -> void:
	if not stick.is_held() and not stick.is_away: # here it does not wait in the middle of the picture
		stick.is_away = true


func _lay_out() -> void:
	if _pause.size.x < 1.0:
		return
	var plan: PanelPlan = PanelPlan.new(_pause.size)
	var top: float = _EDGE + _pause.size.x * Slant.RISE
	plan.pause = Rect2(plan.right(top + _HIGH * 0.5) - _WIDE, top, _WIDE + _pause.size.y, _HIGH)
	_pause.lay_out(plan, _pause.ramp)
