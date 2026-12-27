extends SceneTree
## How long does one moment take with so many enemies around a player who stands still?
##   godot --headless --path . --script res://tests/crowd_speed.gd -- 140 250 400
## Prints the middle and the slow end (95 %) in milliseconds: only the crowd, then crowd and attacks together.

const _WARM_UP: int = 90 # ticks, until everybody has arrived
const _MEASURED: int = 180
## Four full attacks each, together all forms but the two simple ones, and three helpers.
const _MOVES: Array[Array] = [["ember", "sludge_bomb", "rollout", "razor_leaf"], ["earthquake", "thunder_shock", "stone_edge", "ice_beam"]]


func _initialize() -> void:
	AudioServer.set_bus_volume_linear(0, 0.01) # somebody may sit beside it
	_run.call_deferred()


func _run() -> void:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	for argument: String in OS.get_cmdline_user_args():
		if not argument.is_valid_int():
			continue
		for build: int in _MOVES.size():
			await _measure(main, argument.to_int(), build)
	quit()


func _fill(field: Battlefield, wanted: int) -> void:
	field.swarm.most = wanted
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.species = SpeciesData.of(10)
	order.count = wanted - field.swarm.enemies.size()
	if order.count > 0:
		field.swarm.spawn(order, field.player, field.view())


func _text(times: PackedFloat32Array) -> String:
	times.sort()
	return "%.1f (%.1f) ms" % [times[times.size() >> 1], times[floori(times.size() * 0.95)]]


func _measure(main: Main, count: int, build: int) -> void:
	main.new_round(Setups.round_of(101))
	await process_frame
	var field: Battlefield = main.field
	field.set_physics_process(false)
	field.attacks.slots.clear()
	for key: String in _MOVES[build]:
		for i: int in 5:
			field.attacks.learn(AttackBook.for_move(SpeciesBook.move(key)))
	for number: int in [25, 7, 133]:
		field.helpers.add(number, field.player, 30)
	var crowd: PackedFloat32Array = []
	var both: PackedFloat32Array = []
	for tick: int in _WARM_UP + 2 * _MEASURED:
		_fill(field, count)
		var started: int = Time.get_ticks_usec()
		field.swarm.step(1.0 / 60.0, field.player, field.view())
		var crowd_done: int = Time.get_ticks_usec()
		if tick >= _WARM_UP + _MEASURED:
			field.attacks.step(1.0 / 60.0, field.sheet)
			both.append((Time.get_ticks_usec() - started) / 1000.0)
		elif tick >= _WARM_UP:
			crowd.append((crowd_done - started) / 1000.0)
	print("%d enemies, %s: crowd %s, with attacks %s, %d alive" % [count, ", ".join(_MOVES[build]), _text(crowd), _text(both), field.swarm.enemies.size()])
