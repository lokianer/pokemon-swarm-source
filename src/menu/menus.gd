class_name Menus
extends Node
## The menus on both screens, on top of the battlefield and the control panel. Brings together what is open (MenuFlow), what
## the pages show (MenuPage) and how it looks (CutScreen), and reads fingers, stick and keys. Nothing outside of the menus
## is changed here: what is wanted leaves as a signal, and Main does it.

signal round_wanted(setup: RoundSetup)
signal saved_round_wanted
signal put_aside_wanted
signal go_on_wanted(stage: StageSetup)
signal go_home_wanted
signal give_up_wanted
signal leave_wanted
## The round has to stand still because the start menu lies over it. It goes on when nothing covers it any more.
signal pause_wanted
signal resume_wanted
## Whether anything of the battlefield can be seen behind the menus.
signal field_shown(is_seen: bool)

const _FIRST_WAIT: float = 0.36 # seconds until a held direction counts again
const _NEXT_WAIT: float = 0.14
const _PUSHED: float = 0.55 # how far the stick has to be moved
const _LET_GO: float = 0.35 # below this it is not held any more
const _TURNED: float = 1.5 # so much further to the side is another direction
const _GAP: float = 16.0 # game pixels between the two screens of a handheld
const _BACK: StringName = &"menu_back"

@export var arrangement: ScreenArrangement
@export var upper: CutScreen
@export var lower: CutScreen
@export var frozen: ColorRect
## Black surfaces in front of everything, for the light that the player has set.
@export var nights: Array[ColorRect] = []

## 1 is as bright as it can be.
var light: float = 1.0:
	set(value):
		light = value
		for night: ColorRect in nights:
			night.color.a = 1.0 - light
			night.visible = light < 1.0

var flow: MenuFlow

var _held: Vector2i = Vector2i.ZERO
var _is_stick_free: bool = true # not still pushed from steering in the round
var _wait: float = 0.0
var _upper_key: String = ""
var _camp: Camp # nobody ever sees this one, but as long as it is there its pictures stay loaded
var _is_still: bool = false # the world, behind the start menu
var _still_ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)
var _is_warm: bool = false


func _ready() -> void:
	process_priority = 1 # after the screens, so that the light on the world follows the cut without delay
	set_process(false)
	upper.cut_done.connect(_on_cut_done)
	for screen: CutScreen in [upper, lower]:
		screen.entry_touched.connect(func(entry: StringName) -> void: flow.mark(entry))
		screen.entry_pressed.connect(func(entry: StringName) -> void: flow.press(entry))
		screen.tapped.connect(_on_tapped)


func _exit_tree() -> void:
	if flow:
		flow.close_all()
	if _camp:
		_camp.queue_free()


## Shows the title. Main calls it once, when the screens have their places.
func begin(profile: Profile) -> void:
	flow = MenuFlow.new(profile)
	flow.moved.connect(_on_moved)
	flow.page_changed.connect(func(_page: MenuPage) -> void: _on_page_changed())
	flow.refreshed.connect(_renew)
	flow.picture_changed.connect(func() -> void: _cut_upper(lower.place_of(flow.marked())))
	flow.turned_over.connect(func() -> void: _show(lower.place_of(flow.marked())))
	flow.round_wanted.connect(round_wanted.emit)
	flow.saved_round_wanted.connect(saved_round_wanted.emit)
	flow.put_aside_wanted.connect(put_aside_wanted.emit)
	flow.go_on_wanted.connect(go_on_wanted.emit)
	flow.go_home_wanted.connect(go_home_wanted.emit)
	flow.give_up_wanted.connect(give_up_wanted.emit)
	flow.leave_wanted.connect(leave_wanted.emit)
	profile.changed.connect(func() -> void: flow.refresh())
	arrangement.mode_changed.connect(func(_mode: ScreenArrangement.Mode) -> void: _fit.call_deferred())
	arrangement.resized.connect(func() -> void: _fit.call_deferred())
	_fit()
	set_process(true)
	_warm_up()


func is_in_round() -> bool:
	return flow.page() is RoundPage


## A round begins without a choice in the menus, for example because of a switch on the command line.
func jump_into_round() -> void:
	flow.show_round()
	_finish_cuts()


## The boss of a stage is beaten.
func show_rest(so_far: RoundResult, rounds_in_a_row: int) -> void:
	flow.open(RestPage.new(so_far, rounds_in_a_row))


func show_result(reward: RoundReward, result: RoundResult) -> void:
	flow.open_main(ResultPage.new(reward, result) if result.defeated > 0 else null)


## Start opens the menu in a round and closes it again, but it does not interrupt an evolution or the end.
func press_start() -> void:
	if not is_in_round() or flow.field.state in [Battlefield.State.READY, Battlefield.State.RUNNING, Battlefield.State.CHOOSING, Battlefield.State.PAUSED]:
		flow.start()


## The graphics chip prepares for every kind of drawing when it meets it for the first time, and large books are read when
## somebody opens them for the first time. That takes a moment, which belongs before the title and not into the first cut.
func _warm_up() -> void:
	var page: MenuPage = MainPage.new()
	page.flow = flow
	page.profile = flow.profile
	page.room = flow.room
	page.read()
	var before: float = light
	light = 0.0
	upper.show_view(page.upper(&"leave"), 0.0, 1.0)
	lower.show_view(page.lower(&"leave"), 0.0, 1.0)
	frozen.show()
	add_child(CampWarmUp.new())
	_camp = Camp.make()
	AttackBook.first_for(SpeciesBook.record(GoalPosters.partner(flow.profile)))
	await get_tree().process_frame
	await get_tree().process_frame
	light = before
	_is_warm = true
	_upper_key = ""
	frozen.visible = _is_still
	_show(lower.place_of(flow.marked()))
	_finish_cuts()


## The screens have other places or sizes.
func _fit() -> void:
	upper.offset_right = -arrangement.covered()
	var room: MenuRoom = MenuRoom.new()
	room.upper = upper.size
	room.lower = lower.size
	if arrangement.mode == ScreenArrangement.Mode.TWO_SCREENS:
		room.lower_at = Vector2((upper.size.x - lower.size.x) * 0.5, upper.size.y + _GAP).floor()
	elif arrangement.is_over():
		room.lower_at = Vector2(upper.size.x, 0)
	else:
		room.lower_at = Vector2(0, upper.size.y)
		room.is_joined = true
	lower.origin = room.lower_at
	flow.room = room
	_upper_key = ""
	flow.refresh()


func _input(event: InputEvent) -> void:
	if flow and flow.page().listens() and flow.page().hear(event):
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if flow.page().listens():
		flow.page().step(delta)
		_is_stick_free = false
		return
	var direction: Vector2i = _read_direction(delta)
	flow.page().step(delta)
	if direction != Vector2i.ZERO and not is_in_round():
		flow.move(direction)
	if Input.is_action_just_pressed(_BACK):
		_go_back()
	elif Input.is_action_just_pressed("pause"):
		press_start()
	elif Input.is_action_just_pressed("confirm") and not is_in_round():
		if flow.marked() == &"":
			_on_tapped()
		else:
			flow.choose()
	if frozen.visible:
		_tell_frozen(&"reach", upper.reach())


## One step for each push of the stick, and more while it is held.
func _read_direction(delta: float) -> Vector2i:
	var stick: Vector2 = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var direction: Vector2i = aim(stick, _held)
	_is_stick_free = _is_stick_free or stick.length() < _PUSHED * 0.5
	if not _is_stick_free:
		return Vector2i.ZERO
	if direction != _held:
		_held = direction
		_wait = _FIRST_WAIT
		return direction
	_wait -= delta
	if direction != Vector2i.ZERO and _wait <= 0.0:
		_wait = _NEXT_WAIT
		return direction
	return Vector2i.ZERO


## The direction of the stick. The one that is held stays until it is clearly another one: a thumb is never quite still, and
## every change counts as a step.
static func aim(stick: Vector2, held: Vector2i) -> Vector2i:
	if stick.length() < (_PUSHED if held == Vector2i.ZERO else _LET_GO):
		return Vector2i.ZERO
	var along: float = stick.dot(Vector2(held))
	if along > 0.0 and absf(stick.cross(Vector2(held))) < along * _TURNED:
		return held
	return Vector2i(roundi(signf(stick.x)), 0) if absf(stick.x) > absf(stick.y) else Vector2i(0, roundi(signf(stick.y)))


func _go_back() -> void:
	if is_in_round():
		if not flow.field.hand.step_back(): # the cards have a way back of their own
			press_start()
	else:
		flow.back()


## A finger beside all entries, or the button for choosing on a page without any: the page and what it shows may need it.
func _on_tapped() -> void:
	flow.page().tap()
	for screen: CutScreen in [upper, lower]:
		screen.view.tap()


func _on_moved(entry: StringName) -> void:
	var from: float = lower.place_of(entry)
	if lower.view.show_mark(entry):
		_cut_upper(from)
	else:
		_show(from)


func _on_page_changed() -> void:
	_is_stick_free = false
	if flow.page() is StartPage and not _is_still:
		pause_wanted.emit()
	_show(lower.place_of(flow.marked()) if _is_warm and not lower.view.outlines().is_empty() else Slant.to_plane(lower.origin + lower.size * 0.5).x)


## Both screens are cut open from the same place.
func _show(from: float) -> void:
	if not _is_warm:
		return
	_cut_upper(from)
	lower.herd.startle(Vector2(from, 0.0) - lower.origin)
	lower.show_view(flow.page().lower(flow.marked()), from, _far(from))


## The upper picture stays when only the page for the thumb changes.
func _cut_upper(from: float) -> void:
	var key: String = flow.page().upper_key(flow.marked())
	if not _is_warm or key == _upper_key or key == "" and _upper_key != "":
		return
	_upper_key = key
	upper.herd.startle(Vector2(from, upper.size.y))
	upper.show_view(flow.page().upper(flow.marked()), from, _far(from))
	if upper.view.shows_field:
		field_shown.emit(true)
	_light_world(upper.view.shows_field and not is_in_round(), from)


## How far a cut has to open until everything is there.
func _far(from: float) -> float:
	var far: float = 0.0
	for screen: CutScreen in [upper, lower]:
		for corner: Vector2 in [Vector2.ZERO, Vector2(screen.size.x, 0), screen.size, Vector2(0, screen.size.y)]:
			far = maxf(far, absf(Slant.to_plane(screen.origin + corner).x - from))
	return far


## The same page with other contents, without a cut.
func _renew() -> void:
	if not _is_warm:
		return
	var from: float = lower.place_of(flow.marked())
	var was_cutting: bool = upper.is_cutting() or lower.is_cutting()
	_upper_key = flow.page().upper_key(flow.marked()) if flow.page().upper_key(flow.marked()) else _upper_key
	upper.show_view(flow.page().upper(flow.marked()), from, _far(from))
	lower.show_view(flow.page().lower(flow.marked()), from, _far(from))
	if not was_cutting:
		_finish_cuts()


func _finish_cuts() -> void:
	for screen: CutScreen in [upper, lower]:
		screen.finish_cut()


## The world stands still in the light of the menu as long as the start menu is open. The cut of the upper screen turns it.
func _light_world(still: bool, from: float) -> void:
	frozen.visible = still or _is_still
	_tell_frozen(&"still_before", _is_still)
	_tell_frozen(&"ramp_before", _still_ramp)
	_is_still = still
	_still_ramp = Ramp.of(upper.view.kind)
	_tell_frozen(&"still_after", _is_still)
	_tell_frozen(&"ramp_after", _still_ramp)
	_tell_frozen(&"size", frozen.size)
	_tell_frozen(&"origin", upper.origin)
	_tell_frozen(&"middle", roundf(from))
	_tell_frozen(&"reach", 0.0)


func _tell_frozen(title: StringName, value: Variant) -> void:
	(frozen.material as ShaderMaterial).set_shader_parameter(title, value)


## The round goes on only when nothing of the menu covers it any more.
func _on_cut_done() -> void:
	frozen.visible = _is_still
	field_shown.emit(upper.view.shows_field)
	if is_in_round():
		for screen: CutScreen in [upper, lower]:
			screen.finish_cut()
			screen.sleep()
		resume_wanted.emit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and flow: # the back button of Android
		if flow.page() is TitlePage:
			leave_wanted.emit()
		else:
			_go_back()
