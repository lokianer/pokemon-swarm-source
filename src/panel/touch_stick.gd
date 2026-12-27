class_name TouchStick
extends Control
## A stick for the thumb. It appears where the finger touches down.

signal moved(direction: Vector2)
## A finger wants it back.
signal needed

const _RING: Texture2D = preload("res://assets/effects/ring.png")
const _KNOB: Texture2D = preload("res://assets/items/poke_ball.png")
const _REACH: float = 38.0 # pixels from the middle to full speed
const _STILL: float = 0.14 # share of the way that does not count yet

## How large the ring is, and with it the way to full speed. The player can set it.
var large: float = 1.0:
	set(value):
		large = value
		queue_redraw()

## Without a plan the whole area is for the thumb, otherwise everything below what the leader has learned.
var plan: PanelPlan
var ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)

## Somebody plays with a real stick, so this one is not to be seen until a finger comes.
var is_away: bool = false:
	set(value):
		is_away = value
		queue_redraw()

var _finger: int = -1
var _middle: Vector2
var _knob: Vector2


func _gui_input(event: InputEvent) -> void:
	var touch: InputEventScreenTouch = event as InputEventScreenTouch
	var drag: InputEventScreenDrag = event as InputEventScreenDrag
	if touch and touch.pressed and _finger < 0:
		_finger = touch.index
		if is_away:
			is_away = false
			needed.emit()
		_middle = touch.position
		_follow(touch.position)
	elif touch and not touch.pressed and touch.index == _finger:
		release()
	elif drag and drag.index == _finger:
		_follow(drag.position)


func lay_out(new_plan: PanelPlan, new_ramp: PackedColorArray) -> void:
	plan = new_plan
	ramp = new_ramp
	queue_redraw()


func _has_point(at: Vector2) -> bool:
	return plan == null or Slant.to_plane(at).y > plan.play.position.y


func is_held() -> bool:
	return _finger >= 0


## Lets go, for example when the cards come up.
func release() -> void:
	if _finger >= 0:
		_finger = -1
		moved.emit(Vector2.ZERO)
		queue_redraw()


## Direction for a finger that far from the middle of a stick that is so `large`.
static func direction_for(offset: Vector2, large_stick: float = 1.0) -> Vector2:
	var share: float = offset.length() / (_REACH * large_stick)
	if share < _STILL:
		return Vector2.ZERO
	return offset.normalized() * minf(1.0, share * 1.3)


func _follow(finger: Vector2) -> void:
	var offset: Vector2 = finger - _middle
	var reach: float = _REACH * large
	if offset.length() > reach * 1.4: # the ring comes along, so the way back is never long
		_middle = finger - offset.limit_length(reach * 1.4)
	_knob = _middle + offset.limit_length(reach)
	moved.emit(direction_for(offset, large))
	queue_redraw()


func _draw() -> void:
	if is_away:
		return
	var resting: bool = _finger < 0
	var home: Vector2 = Vector2(size.x * 0.5, plan.middle_of(plan.play).y) if plan else size * 0.5
	var middle: Vector2 = home.floor() if resting else _middle
	var knob: Vector2 = middle if resting else _knob
	var side: Vector2 = (_RING.get_size() * 2.0 * large).round()
	draw_texture_rect(_RING, Rect2((middle - side * 0.5).round(), side), false, Color(ramp[Ramp.LIGHT], 0.4 if resting else 0.85))
	side = _KNOB.get_size() * 2.0
	draw_texture_rect(_KNOB, Rect2((knob - side * 0.5).round(), side), false, Color(1, 1, 1, 0.55 if resting else 1.0))
