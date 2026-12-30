extends SceneTree
## Takes the pictures of rounds that the guide shows, as FOLDER/shooter.png and so on:
##   python tools/hidden.py 90 godot --path . --fixed-fps 60 --disable-vsync --script res://tests/guide_pictures.gd -- --to=FOLDER [--language=en] [--only=mega]
## Needs real rendering, so not with --headless. tools/guide_site.py puts them into the pages.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield
var _date: int = 0 # of the round, for its season


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	Say.is_english = _option("--language") == "en"
	for title: String in ["walk", "winter", "shooter", "thrower", "cloud", "charger", "rocket", "legend", "mega", "blast", "fire", "poison", "ice", "sparks"]:
		if _option("--only") in ["", title]:
			await call("_take_" + title)
	quit()


## The first minutes: weak enemies around the leader.
func _take_walk() -> void:
	_date = 20260615
	_begin(4, &"village_green", 20.0)
	for i: int in 9:
		_put([16, 19, 10][i % 3] as int, Vector2.from_angle(i * 2.3) * (60.0 + 12.0 * i))
	for i: int in 3:
		_field.swarm.hurt(_field.swarm.enemies[i], 9999999, Vector2.ZERO)
	_steps(24)
	await _save("walk")


func _take_winter() -> void:
	_date = 20261224
	_begin(25, &"country_road", 60.0)
	_date = 0
	for i: int in 8:
		_put([16, 43, 86][i % 3] as int, Vector2.from_angle(i * 2.3) * (70.0 + 12.0 * i))
	_steps(40)
	await _save("winter", 90)


func _take_shooter() -> void:
	_begin(7, &"coast", 125.0)
	_put(116, Vector2(105, -30))
	_put(120, Vector2(-110, 25))
	_put(60, Vector2(70, 70))
	_steps(80)
	await _save("shooter")


func _take_charger() -> void:
	_begin(25, &"village_green", 125.0)
	_put(128, Vector2(95, -20))
	_put(77, Vector2(-70, 75))
	_steps(50)
	await _save("charger")


func _take_thrower() -> void:
	_begin(25, &"village_green", 125.0)
	_put(74, Vector2(100, -40))
	_put(104, Vector2(-90, 40))
	_steps(72)
	await _save("thrower")


func _take_cloud() -> void:
	_begin(4, &"village_green", 125.0)
	for i: int in 3:
		_field.swarm.hurt(_put([109, 43, 88][i], [Vector2(70, -30), Vector2(-75, -20), Vector2(20, 65)][i] as Vector2), 9999999, Vector2.ZERO)
	_put(109, Vector2(120, 30))
	_steps(70)
	await _save("cloud")


func _take_rocket() -> void:
	_begin(25, &"village_green", 60.0)
	var visit: GangVisit = _field.visits.gang
	var data: RoundData = _field.round_data.duplicate()
	data.gang_chance = 1.0
	visit.plan(data, 1, 0, Gang.of_generations([1]), true)
	_field.waves.time = visit._begins
	_field.visits.step_gang(0.0, _field.view())
	var places: Array[Vector2] = [Vector2(70, 34), Vector2(420, -40), Vector2(-90, -30)]
	for i: int in visit.team.size():
		visit.team[i].position = _field.player.position + places[i]
	for i: int in visit.trainers.size():
		visit.trainers[i].position = _field.player.position + Vector2(100, -40 + 26 * i)
	_field.hud.point_to(visit.team, _field.view(), visit.gang.letter)
	await _save("rocket")


## Zapdos shows where it is going to strike.
func _take_legend() -> void:
	_begin(25, &"power_plant" if ArenaTable.find(&"power_plant") else &"village_green", 239.9, 145)
	for i: int in 60 * 40:
		_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)
		var boss: Boss = _field.swarm.boss
		for enemy: Enemy in _field.swarm.enemies: # nobody else stands in front of it
			if enemy != boss:
				enemy.position = _field.player.position + Vector2(900, 0)
		if boss and boss.mood == Boss.Mood.WARN and boss._time < 0.35 and _field.clock > 16.0:
			break
	await _save("legend", 240)


func _take_mega() -> void:
	_begin(6, &"village_green", 100.0)
	for i: int in 14:
		_put(16 if i % 2 else 19, Vector2.from_angle(i * 1.9) * (70.0 + 6.0 * i))
	_field.shape.form = SpeciesForm.find("charizard_mega_x")
	_field.shape.change(true)
	_field.attacks.step(_TICK, _field.sheet)
	for i: int in 16:
		_field.marks.step(_TICK)
		_field.swarm.step(_TICK, _field.player, _field.view())
		_field.attacks.step(_TICK, _field.sheet)
	await _save("mega")


## Relaxo gathers strength.
func _take_blast() -> void:
	_begin(25, &"village_green", 239.9, 143)
	await _fight("blast", func(boss: Boss) -> bool: return boss.is_charging() and boss.time_left() < 1.4)


func _take_fire() -> void:
	_begin(7, &"village_green", 239.9, 6)
	await _fight("fire", _has_traces)


func _take_poison() -> void:
	_begin(25, &"village_green", 239.9, 89)
	await _fight("poison", _has_traces)


func _take_ice() -> void:
	_begin(25, &"village_green", 239.9, 144)
	await _fight("ice", _has_traces)


func _take_sparks() -> void:
	_begin(25, &"village_green", 239.9, 145)
	await _fight("sparks", func(_boss: Boss) -> bool: return _field.traces.traces.any(func(trace: BossTraces.Trace) -> bool: return trace.time > 1.5 and trace.time < 1.55))


func _has_traces(_boss: Boss) -> bool:
	return _field.traces.traces.size() >= 3 and _field.traces.traces[-1].time > 1.0


## Alone with the boss until this moment. It loses health, but too little to break anything off.
func _fight(title: String, is_there: Callable) -> void:
	_field.attacks.slots.clear()
	var since: int = 0
	for i: int in 60 * 60:
		_field.player.hp = _field.player.max_hp
		_field._physics_process(_TICK)
		var boss: Boss = _field.swarm.boss
		for enemy: Enemy in _field.swarm.enemies:
			if enemy != boss:
				enemy.position = _field.player.position + Vector2(900, 0)
		if boss and boss.is_charging():
			boss.hp = mini(boss.hp, boss._hp_before - roundi(boss.max_hp * 0.02))
		since += 1 if boss else 0
		if since > 60 * 5 and is_there.call(boss): # its name has been read
			break
	await _save(title, 420)


func _begin(leader: int, arena: StringName, seconds: float, boss: int = 0) -> void:
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	_screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	var setup: RoundSetup = Setups.round_of(101, leader, arena if ArenaTable.find(arena) else &"village_green")
	setup.date = _date
	if boss:
		setup.stage.boss = boss
		setup.stage.boss_is_legend = true
	_field.begin(setup)
	_field.hud.hide_title()
	_field.waves.time = seconds
	_field.enter(Battlefield.State.RUNNING)


func _put(who: int, away: Vector2) -> Enemy:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(who)
	order.count = 1
	order.strength = 1000.0
	order.touch = 0.01
	_field.swarm.spawn(order, _field.player, _field.view())
	var enemy: Enemy = _field.swarm.enemies.back()
	enemy.position = _field.player.position + away
	return enemy


func _steps(count: int) -> void:
	for i: int in count:
		_field.world.keep_around(_field.view())
		_field.player.step(_TICK, 0.0, _field.world)
		_field.swarm.step(_TICK, _field.player, _field.view())
		_field.fire.step(_TICK, _field.view())


func _save(title: String, frames: int = 20) -> void:
	for i: int in frames:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture: Image = _screen.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	DirAccess.make_dir_recursive_absolute(_option("--to"))
	picture.save_png(_option("--to").path_join(title + ".png"))
	root.remove_child(_screen)
	_screen.free()


func _option(title: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return ""
