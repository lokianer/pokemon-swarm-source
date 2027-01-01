extends "res://tests/pictures.gd"
## The parts of the finale: --view=two|tall --to=FOLDER [--scale=2] [--leader=6]


func _run() -> void:
	_folder = _option("--to")
	_prefix = _option("--view")
	RenderingServer.render_loop_enabled = false
	_main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	root.add_child(_main)
	await _wait(20)
	_show_large(maxi(1, int(_option("--scale"))))
	var setup: RoundSetup = Setups.round_of(101, int(_option("--leader")) if _option("--leader") else 6)
	setup.helpers = [133, 25, 7]
	_main.new_round(setup)
	var field: Battlefield = _main.field
	field.gift_levels(80)
	field.set_move(Vector2.RIGHT)
	await _wait(2)
	while field.state != Battlefield.State.RUNNING or field.progress.can_rise():
		if field.state == Battlefield.State.CHOOSING:
			field.hand.choose(0)
		await process_frame
	field.waves.stage = 8
	field.log_book._notes.stages = 9
	field.enter(Battlefield.State.RESTING)
	field.go_on(Profiles.evenings().finale(field.so_far()))
	while field.state == Battlefield.State.TRAVELLING:
		await process_frame
	await _wait(60)
	await _save("finale_0_start")
	var bot: Bot = Bot.new(_main, 5)
	root.add_child(bot)
	while field.swarm.boss == null or not field.swarm.boss.is_met:
		await process_frame
	await _wait(70)
	await _save("finale_1_meet")
	for part: Array in [[0.8, "finale_2_alone"], [0.58, "finale_3_called"], [0.24, "finale_4_mega"]]:
		var boss: Boss = field.swarm.boss
		field.swarm.hurt(boss, maxi(0, boss.hp - roundi(boss.max_hp * (part[0] as float))), Vector2.ZERO)
		for i: int in 130:
			field.player.hp = field.player.max_hp
			boss.hp = maxi(boss.hp, roundi(boss.max_hp * 0.1))
			await process_frame
		while not field.view().grow(-50).has_point(boss.position):
			field.player.hp = field.player.max_hp
			await process_frame
		await _save(part[1] as String)
	quit()
