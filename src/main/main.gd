class_name Main
extends Control
## The root of the app: the save of the player, both screens with the battlefield and the control panel, and the menus over
## them. The parts only meet here, through their signals, and what the menus want is done here.

const _BATTLEFIELD: PackedScene = preload("res://src/battlefield/battlefield.tscn")
const _WORLDS: int = 1000000 # worlds have a number up to here
const _NOTE_TIME: float = 10.0 # seconds of a round between two checkpoints
const _SHAKE_PAUSE: int = 450 # milliseconds between two hits that can be felt
const _LONG_BREAK: int = 45 * 60 * 1000 # milliseconds between two rounds that do not belong together any more

## The round that is played, or the last one. Null before the first.
var field: Battlefield
var panel: ControlPanel
## Only the app itself reads and writes the save of the player. In a test or a tool it is empty and never written; another
## one can be put in here before the scene enters the tree.
var profile: Profile
## Set by a test or a bot instead of the player's hands.
var steering: Vector2 = Vector2.ZERO

var _stick: Vector2 = Vector2.ZERO
var _glass: Glass = Glass.new() # only for one wide screen
var _since_note: float = 0.0
var _health: int = 0 # of the leader, as far as it was told
var _last_shake: int = 0
var _rounds: int = 0 # one after the other
var _last_end: int = 0

@onready var arrangement: ScreenArrangement = $Arrangement
@onready var menus: Menus = $Menus
@onready var soundtrack: Soundtrack = $Soundtrack


func _ready() -> void:
	if profile == null:
		profile = Profile.load_or_new() if get_tree().current_scene == self else Profile.new()
	panel = arrangement.panel.viewport.get_node("ControlPanel")
	panel.stick_moved.connect(func(direction: Vector2) -> void: _stick = direction)
	panel.pause_pressed.connect(menus.press_start)
	_glass.stick_moved.connect(func(direction: Vector2) -> void: _stick = direction)
	_glass.pause_pressed.connect(menus.press_start)
	arrangement.field.viewport.add_child(_glass)
	panel.card_chosen.connect(func(index: int) -> void: field.hand.choose(index))
	panel.card_chosen.connect(func(_index: int) -> void: soundtrack.card_chosen())
	panel.card_locked.connect(func(index: int) -> void: field.hand.lock(index))
	panel.redraw_wanted.connect(func() -> void: field.hand.redraw())
	panel.back_wanted.connect(func() -> void: field.hand.step_back())
	panel.card_marked.connect(soundtrack.card_marked)
	menus.round_wanted.connect(_begin)
	menus.saved_round_wanted.connect(_go_on_with_saved)
	menus.put_aside_wanted.connect(_put_aside)
	menus.go_on_wanted.connect(func(stage: StageSetup) -> void: field.go_on(stage))
	menus.go_home_wanted.connect(func() -> void: field.go_home())
	menus.give_up_wanted.connect(func() -> void: field.go_home())
	menus.pause_wanted.connect(_hold.bind(true))
	menus.resume_wanted.connect(_hold.bind(false))
	menus.field_shown.connect(_show_field)
	menus.leave_wanted.connect(func() -> void: get_tree().quit())
	# A PC gets one window, unless somebody asks for two. A device gets as many screens as it has. Tests start with two.
	var wants_two: bool = _option("--view") == "two" or _option("--view") == "" and (OS.has_feature("mobile") or get_tree().current_scene != self)
	arrangement.show_mode(ScreenArrangement.Mode.TWO_SCREENS if wants_two else ScreenArrangement.Mode.ONE_SCREEN)
	if profile.settings.language != "" or get_tree().current_scene == self: # tests and tools stay with German
		Say.is_english = profile.settings.language == "en" or profile.settings.language == "" and OS.get_locale_language() != "de"
	profile.settings.changed.connect(_apply_settings)
	arrangement.mode_changed.connect(func(_mode: ScreenArrangement.Mode) -> void: _apply_settings())
	profile.changed.connect(panel.renew)
	_apply_settings()
	menus.begin(profile)
	menus.flow.tells_news = get_tree().current_scene == self
	soundtrack.begin(menus, profile.settings)
	if _option("--leader") or _option("--arena") or _option("--world"):
		new_round(_wanted_setup())
	if profile.settings.updates and get_tree().current_scene == self: # tests and tools stay offline
		_look_for_updates()
	if get_tree().current_scene == self and DiscordStatus.is_possible():
		var status: DiscordStatus = DiscordStatus.new()
		status.source = _discord_news
		add_child(status)


## What Discord may show. Nothing if the player does not want it.
func _discord_news() -> Dictionary:
	if not profile.settings.discord:
		return {}
	return DiscordStatus.activity(field if menus.flow.is_in_round() else null, floori(Time.get_unix_time_from_system()))


func _look_for_updates() -> void:
	var check: UpdateCheck = UpdateCheck.new()
	check.found.connect(profile.renew)
	add_child(check)
	if UpdateLoader.is_possible():
		UpdateLoader.current = UpdateLoader.new()
		UpdateLoader.current.changed.connect(profile.renew)
		UpdateLoader.current.replaced.connect(func() -> void: get_tree().quit())
		add_child(UpdateLoader.current)
	check.ask()


## A round at once, without a choice in the menus.
func new_round(setup: RoundSetup) -> void:
	_begin(setup)
	menus.jump_into_round()


## For trying something out: --leader=25 --arena=volcano --world=101, each of them can be left out.
func _wanted_setup() -> RoundSetup:
	var arena: StringName = StringName(_option("--arena")) if _option("--arena") else ArenaBook.pick(randi() % _WORLDS).id
	var setup: RoundSetup = profile.setup_for(int(_option("--leader")) if _option("--leader") else 4, arena)
	setup.world_seed = int(_option("--world")) if _option("--world") else randi() % _WORLDS
	return setup


func _begin(setup: RoundSetup) -> void:
	profile.drop_run()
	_make_field()
	field.begin(setup)


## Exactly from where it was put aside, or where the app was closed. If that fails it still waits: only the player gives it up.
func _go_on_with_saved() -> void:
	_make_field()
	if not field.resume(profile.run):
		field.put_aside()
		menus.flow.open_main()


## Keeps the round for later.
func _put_aside() -> void:
	_note_down()
	field.put_aside()
	profile.save()
	menus.flow.open_main()


func _make_field() -> void:
	if field:
		field.queue_free()
		arrangement.field.viewport.remove_child(field)
	field = _BATTLEFIELD.instantiate()
	arrangement.field.viewport.add_child(field)
	field.state_changed.connect(_on_state_changed)
	field.species_changed.connect(func(species: SpeciesData) -> void:
		panel.call_leader(field.setup.nickname)
		panel.show_species(species)
		_glass.badge.show_species(species)
		_glass.light_with(panel.ramp))
	field.health_changed.connect(_glass.badge.show_health)
	field.coins_changed.connect(_glass.badge.show_coins)
	field.experience_changed.connect(_glass.badge.show_experience)
	field.health_changed.connect(panel.show_health)
	field.coins_changed.connect(panel.show_coins)
	field.experience_changed.connect(panel.show_experience)
	field.clock_changed.connect(panel.show_clock)
	field.score_changed.connect(panel.show_score)
	field.build_changed.connect(panel.show_build)
	field.shares_changed.connect(panel.show_shares)
	field.helpers_changed.connect(panel.show_helpers)
	field.choices_changed.connect(panel.show_choices)
	field.cards_offered.connect(panel.show_cards)
	field.stage_started.connect(func(number: int, stage: StageSetup, _arena: ArenaData) -> void: panel.show_stage(number, stage))
	field.wave_started.connect(panel.show_wave)
	field.families_changed.connect(panel.show_families)
	field.family_counted.connect(panel.show_family)
	field.boss_expected.connect(panel.show_boss_time)
	field.boss_appeared.connect(panel.show_boss)
	field.boss_health_changed.connect(panel.show_boss_health)
	field.boss_changed.connect(panel.show_next_boss)
	field.boss_gone.connect(func(_was_beaten: bool) -> void: panel.show_boss_gone())
	field.experience_changed.connect(_on_experience_changed)
	field.rest_started.connect(_on_rest_started)
	field.round_ended.connect(_on_round_ended)
	field.health_changed.connect(_on_health_changed)
	field.boss_appeared.connect(func(_number: int, _is_legend: bool) -> void: _shake(0.25, 0.8))
	field.second_wind_used.connect(_shake.bind(0.4, 1.0))
	menus.flow.field = field
	soundtrack.follow(field)
	_apply_settings()
	_health = 0
	_since_note = 0.0


func _process(delta: float) -> void:
	if Input.is_action_just_pressed("switch_arrangement") and not (menus.flow and menus.flow.page().listens()):
		arrangement.switch_mode()
	_uncover()
	if field and menus.is_in_round():
		_play(delta)


## With one wide screen the round has all of it. The panel only comes with the cards, and the menus lie over the world.
func _uncover() -> void:
	var is_over: bool = arrangement.is_over()
	var is_playing: bool = field != null and menus.is_in_round()
	panel.visible = not is_over or panel.is_choosing() and is_playing
	if arrangement.mode == ScreenArrangement.Mode.ONE_SCREEN:
		arrangement.panel.visible = not is_over or panel.visible or menus.lower.visible and (not is_playing or menus.lower.is_cutting())
		arrangement.panel.viewport.transparent_bg = is_over # the world can be seen through the cut
	_glass.visible = is_over and is_playing and field.state in [Battlefield.State.READY, Battlefield.State.RUNNING]
	if not _glass.visible:
		_glass.stick.release()
	if field:
		field.hud.make_room(LeaderBadge.WIDE if is_over else 0.0)


func _play(delta: float) -> void:
	var direction: Vector2 = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if direction == Vector2.ZERO:
		direction = _stick if _stick != Vector2.ZERO else steering
	else:
		_glass.put_away()
	field.set_move(direction)
	if Input.is_action_just_pressed("card_left") or panel.is_choosing() and Input.is_action_just_pressed("move_up"):
		panel.move_selection(-1)
	if Input.is_action_just_pressed("card_right") or panel.is_choosing() and Input.is_action_just_pressed("move_down"):
		panel.move_selection(1)
	for i: int in 3:
		if Input.is_action_just_pressed("card_%d" % (i + 1)):
			panel.choose(i)
	if Input.is_action_just_pressed("switch_map") and not panel.is_choosing():
		profile.settings.map = (profile.settings.map + 1) % MiniMap.Mode.size()
	if Input.is_action_just_pressed("confirm"):
		panel.confirm()
	if Input.is_action_just_pressed("card_redraw"):
		panel.redraw_cards()
	if Input.is_action_just_pressed("card_lock"):
		panel.switch_locking()
	if field.state != Battlefield.State.RUNNING:
		return
	_since_note += delta
	if _since_note >= _NOTE_TIME:
		_note_down()


## The menus have their own pages for a round that stands still, rests or is over, the panel only shows the others.
func _on_state_changed(state: Battlefield.State) -> void:
	if state == Battlefield.State.PAUSED:
		if menus.is_in_round():
			menus.press_start()
	elif state != Battlefield.State.RESTING and state != Battlefield.State.ENDED:
		panel.show_state(state)
		if menus.flow.is_in_round() and not menus.is_in_round():
			menus.flow.back_to_round()


func _on_rest_started(so_far: RoundResult) -> void:
	_note_down()
	menus.show_rest(so_far, _rounds_before() + 1)


## Won or lost: what it has brought is booked at once.
func _on_round_ended(result: RoundResult) -> void:
	_rounds = _rounds_before() + 1
	_last_end = Time.get_ticks_msec()
	menus.show_result(profile.finish_round(result), result)


func _rounds_before() -> int:
	return _rounds if Time.get_ticks_msec() - _last_end < _LONG_BREAK else 0


func _hold(still: bool) -> void:
	if field and field.state == (Battlefield.State.RUNNING if still else Battlefield.State.PAUSED):
		field.toggle_pause()


## What the player has set works at once, also in a round.
func _apply_settings() -> void:
	menus.light = profile.settings.light
	KeyBook.apply(profile.settings)
	SettingsPage.can_turn = arrangement.mode == ScreenArrangement.Mode.ONE_SCREEN
	arrangement.upright = profile.settings.upright or _option("--view") == "tall"
	if OS.has_feature("mobile"):
		DisplayServer.screen_set_orientation(DisplayServer.SCREEN_SENSOR if not SettingsPage.can_turn else DisplayServer.SCREEN_SENSOR_PORTRAIT if arrangement.upright else DisplayServer.SCREEN_SENSOR_LANDSCAPE)
	panel.set_stick_size(profile.settings.stick_size)
	if field:
		field.numbers.visible = profile.settings.damage_numbers
		field.hud.map.mode = profile.settings.map as MiniMap.Mode
	if get_tree().current_scene == self: # tests and tools go as fast as they can
		Engine.max_fps = profile.settings.frame_rate


## The nest counts every level of this round, although it only gets them at the end.
func _on_experience_changed(level: int, _points: int, _needed: int) -> void:
	var mark: int = GrowthRules.values().mark_levels
	panel.show_nest((profile.nest.levels + level) % mark, mark)


func _on_health_changed(hp: int, _max_hp: int) -> void:
	if hp < _health and Time.get_ticks_msec() - _last_shake > _SHAKE_PAUSE:
		_shake(0.04, 0.4)
	_health = hp


## Both the handheld itself and a pad that is connected to it.
func _shake(seconds: float, strength: float) -> void:
	if not profile.settings.vibration:
		return
	_last_shake = Time.get_ticks_msec()
	Input.vibrate_handheld(roundi(seconds * 1000.0), strength)
	for pad: int in Input.get_connected_joypads():
		Input.start_joy_vibration(pad, strength * 0.5, strength, seconds)


## Behind a page that covers it nothing of the field is drawn or computed.
func _show_field(is_seen: bool) -> void:
	if field == null:
		return
	field.visible = is_seen
	field.hud.visible = is_seen and menus.is_in_round() # its messages would peep out from under the surfaces
	field.process_mode = Node.PROCESS_MODE_INHERIT if is_seen else Node.PROCESS_MODE_DISABLED


## If the app is closed now, the round goes on from here the next time.
func _note_down() -> void:
	_since_note = 0.0
	if field and field.state != Battlefield.State.ENDED:
		profile.checkpoint(field.so_far(), field.remember())


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		_note_down()
	elif what == NOTIFICATION_APPLICATION_PAUSED and field:
		_note_down()
		if menus.is_in_round() and field.state == Battlefield.State.RUNNING:
			menus.press_start()


## Value of a switch such as --world=1234 after a lone "--" on the command line.
func _option(title: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return ""
