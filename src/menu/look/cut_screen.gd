class_name CutScreen
extends ColorRect
## One screen of the menus. It has two sheets, drawn in game pixels. A new view comes on the sheet that is not to be seen,
## then a slanted cut opens and shows it. Another choice during a cut simply starts the next one.

## A finger lies on an entry, a finger has been lifted from it, a tap beside all entries.
signal entry_touched(entry: StringName)
signal entry_pressed(entry: StringName)
signal tapped
signal cut_done

const CUT_TIME: float = 0.32
const _OPEN: float = 9999.0
const _SLOWEST: float = 1.0 / 30.0 # a frame that takes longer makes the cut longer instead of hiding it

## Top left corner on the plane that both screens share.
var origin: Vector2 = Vector2.ZERO
var herd: Herd = Herd.new()
var view: PageView

var _front: int = 0
var _shown_in: int = -1 # the frame of the last change
var _age: float = CUT_TIME
var _far: float = 0.0
var _under: StringName = &"" # the entry below the finger
var _is_tap: bool = false

@onready var _ports: Array[SubViewport] = [$A as SubViewport, $B as SubViewport]
@onready var _sheets: Array[Sheet] = [$A/Sheet as Sheet, $B/Sheet as Sheet]
@onready var _stages: Node = $Stages
@onready var _touch: TouchField = $Touch


func _ready() -> void:
	resized.connect(_fit)
	_touch.touched.connect(_on_touched)
	_touch.dragged.connect(_on_dragged)
	_touch.lifted.connect(_on_lifted)
	_touch.lost.connect(func() -> void: _is_tap = false)
	_fit()


## Cuts to another view. `from` is where the cut starts and `far` how far it has to open, both on the shared plane.
func show_view(next: PageView, from: float, far: float) -> void:
	_wake()
	if _shown_in != Engine.get_process_frames(): # otherwise nobody has seen the last one, so this one takes its sheet
		_ports[_front].render_target_update_mode = SubViewport.UPDATE_DISABLED # what is cut away stands still
		_sheets[_front].set_process(false)
		_tell(&"before", _ports[_front].get_texture())
		_front = 1 - _front
	_shown_in = Engine.get_process_frames()
	view = next
	view.size = size
	_sheets[_front].show_view(view, herd, _stage_of(view.living).get_texture() if view.living else null)
	_light_stages()
	_touch.mouse_filter = Control.MOUSE_FILTER_IGNORE if view.is_empty else Control.MOUSE_FILTER_STOP
	_ports[_front].render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_tell(&"after", _ports[_front].get_texture())
	_tell(&"middle", roundf(from))
	_tell(&"origin", origin)
	_tell(&"edge", view.ramp[Ramp.GLOW])
	_tell(&"rim", view.ramp[Ramp.LIGHT])
	_age = 0.0
	_far = far
	_tell(&"reach", 0.0)


func is_cutting() -> bool:
	return _age < CUT_TIME


## How far the cut is open at this moment.
func reach() -> float:
	return floorf(_far * (1.0 - pow(1.0 - clampf(_age / CUT_TIME, 0.0, 1.0), 2.2))) if is_cutting() else _OPEN


func finish_cut() -> void:
	if is_cutting():
		_age = CUT_TIME
		_open_up()


func _open_up() -> void:
	_tell(&"reach", _OPEN)
	_sheets[1 - _front].forget()
	_light_stages()
	cut_done.emit()


## Nothing is to be seen and nothing is computed until the next view comes.
func sleep() -> void:
	hide()
	set_process(false)
	_sheets[_front].set_process(false)
	_ports[_front].render_target_update_mode = SubViewport.UPDATE_DISABLED
	for stage: SubViewport in _stages.get_children():
		_light(stage, false)


## Where an entry lies, on the shared plane. The middle of the screen if there is none.
func place_of(entry: StringName) -> float:
	var middle: Vector2 = size * 0.5
	if view and view.outlines().has(entry):
		middle = Vector2.ZERO
		for corner: Vector2 in view.outlines()[entry]:
			middle += corner.clamp(Vector2.ZERO, size) * 0.25
	return Slant.to_plane(origin + middle).x


func _process(delta: float) -> void:
	herd.step(delta)
	if is_cutting():
		_age += minf(delta, _SLOWEST)
		if is_cutting():
			_tell(&"reach", reach())
		else:
			_open_up()


func _wake() -> void:
	show()
	set_process(true)


func _fit() -> void:
	if size.x < 1.0 or size.y < 1.0:
		return
	for port: SubViewport in _ports:
		port.size = Vector2i(size)
	for stage: SubViewport in _stages.get_children():
		stage.size = Vector2i(size)
	_tell(&"size", size)


## The viewport in which a living picture is drawn. It stays there from view to view, so it is never interrupted.
func _stage_of(living: Control) -> SubViewport:
	var stage: SubViewport = living.get_parent() as SubViewport
	if stage and stage.get_parent() == _stages:
		return stage
	if living.get_parent():
		living.get_parent().remove_child(living)
	stage = SubViewport.new()
	stage.disable_3d = true
	stage.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	stage.size = Vector2i(size)
	_stages.add_child(stage)
	stage.add_child(living)
	living.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return stage


## Only the living picture of this view goes on, the others stand still. Whoever made one frees it, then its stage goes, too.
func _light_stages() -> void:
	for stage: SubViewport in _stages.get_children():
		if stage.get_child_count() == 0 or stage.get_child(0).is_queued_for_deletion():
			stage.queue_free()
		else:
			_light(stage, stage.get_child(0) == view.living)


static func _light(stage: SubViewport, on: bool) -> void:
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	stage.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED


func _on_touched(at: Vector2) -> void:
	_is_tap = true
	_under = view.entry_at(at)
	view.touched(at)
	if _under != &"" and view.marks_at_once(_under):
		entry_touched.emit(_under)


func _on_dragged(at: Vector2, way: Vector2) -> void:
	if view.dragged(at, way):
		_is_tap = false


func _on_lifted(at: Vector2) -> void:
	view.lifted()
	if not _is_tap:
		return
	if _under == &"":
		tapped.emit()
	elif view.entry_at(at) == _under and not view.pressed(at):
		entry_pressed.emit(_under)


func _tell(title: StringName, value: Variant) -> void:
	(material as ShaderMaterial).set_shader_parameter(title, value)
