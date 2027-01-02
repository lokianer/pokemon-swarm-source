extends SceneTree
## Shows how bosses fight, one row for each, from the first warning to the rest afterwards:
##   python tools/hidden.py 60 godot --path . --fixed-fps 60 --disable-vsync --script res://tests/boss_pictures.gd -- "--to=FILE.png" --bosses=143,128,3,94
## [--moves=FAN,NOVA] [--arena=volcano] [--cell=300x200] [--film=FOLDER: every third picture of one attack instead]
## [--old: as it was before 1.4, when a boss stood still while it attacked]. Needs real rendering, so not with --headless.

const _TICK: float = 1.0 / 60.0
const _MOMENTS: int = 6
## Seconds since each mood began.
const _WHEN: Dictionary[BossMove.Kind, Array] = {
	BossMove.Kind.STOMP: [0.25, 0.95, 0.02, 0.15, 0.32],
	BossMove.Kind.RAM: [0.25, 0.8, 0.1, 0.3, 0.5],
	BossMove.Kind.THROW: [0.25, 0.75, 0.1, 0.4, 0.8],
	BossMove.Kind.LEAP: [0.4, 0.58, 0.3, 0.8, 1.12],
	BossMove.Kind.FAN: [0.25, 0.9, 0.03, 0.15, 0.3],
	BossMove.Kind.NOVA: [0.25, 0.9, 0.1, 0.7, 1.3],
	BossMove.Kind.QUAKE: [0.25, 0.85, 0.1, 0.35, 0.7],
	BossMove.Kind.DASH: [0.25, 0.9, 0.2, 0.6, 1.0],
	BossMove.Kind.HOPS: [0.4, 0.5, 0.4, 1.6, 2.8],
	BossMove.Kind.CIRCLE: [0.4, 0.85, 0.3, 1.0, 1.65],
	BossMove.Kind.VOLLEY: [0.25, 0.85, 0.1, 0.55, 1.4],
	BossMove.Kind.TRAIL: [0.25, 0.85, 0.1, 0.8, 1.6],
	BossMove.Kind.WAVE: [0.25, 0.9, 0.15, 0.6, 1.1],
	BossMove.Kind.HUNT: [0.4, 0.85, 0.8, 2.0, 3.8],
	BossMove.Kind.STRIPES: [0.25, 0.9, 0.1, 0.8, 1.02],
	BossMove.Kind.SHELTER: [0.5, 1.5, 0.03, 0.2, 0.4],
	BossMove.Kind.SWEEP: [0.25, 0.9, 0.2, 0.6, 1.1],
	BossMove.Kind.PULL: [0.4, 1.5, 0.05, 0.2, 0.35],
}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	if "--old" in OS.get_cmdline_user_args():
		BossRules.values().throw_pace = 0.0
		BossRules.values().circles_within = 0.0
	var numbers: PackedStringArray = _option("--bosses", "143,128,3,94").split(",")
	var cell: Vector2i = Vector2i(_option("--cell", "300x200").get_slice("x", 0).to_int(), _option("--cell", "300x200").get_slice("x", 1).to_int())
	var sheet: Image = Image.create_empty(_MOMENTS * (cell.x + 4), numbers.size() * (cell.y + 4), false, Image.FORMAT_RGB8)
	for row: int in numbers.size():
		var pictures: Array[Image] = await _fight(numbers[row].to_int(), cell, _option("--moves", "").get_slice(",", row))
		for column: int in pictures.size():
			sheet.blit_rect(pictures[column], Rect2i(Vector2i.ZERO, cell), Vector2i(column * (cell.x + 4), row * (cell.y + 4)))
	sheet.save_png(_option("--to", "user://bosses.png"))
	for line: String in errors.found:
		print("ENGINE: ", line)
	print("done, %d errors" % errors.found.size())
	quit(0 if errors.found.is_empty() else 1)


## Warning at the beginning and at the end, three moments of the attack, and the rest after the third one.
func _fight(number: int, cell: Vector2i, wanted_move: String) -> Array[Image]:
	var screen: SubViewport = SubViewport.new()
	screen.size = ScreenPlan.FIELD
	screen.disable_3d = true
	screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	var setup: RoundSetup = Setups.round_of(number, 4, StringName(_option("--arena", "village_green")))
	setup.stage.boss = number
	field.begin(setup)
	field.hud.visible = false
	field.attacks.slots.clear()
	field.swarm.most = 0
	field.set_move(Vector2.RIGHT)
	field.waves.time = 239.95
	var found: Array[Image] = []
	var boss: Boss = null
	var time: float = 0.0
	var before: Boss.Mood = Boss.Mood.WALK
	var kind: BossMove.Kind = BossMove.Kind[wanted_move] if wanted_move else BossMove.kind_for(SpeciesBook.record(number))
	var when: Array = _WHEN[kind]
	var wanted: Array[Array] = [[Boss.Mood.WARN, when[0]], [Boss.Mood.WARN, when[1]], [Boss.Mood.ACT, when[2]], [Boss.Mood.ACT, when[3]], [Boss.Mood.ACT, when[4]], [Boss.Mood.TIRED, 0.5]]
	var folder: String = _option("--film", "")
	var shot: int = 0
	for i: int in 60 * 40:
		field.player.hp = field.player.max_hp
		if boss != null: # only the boss counts
			field.swarm.most = 0
			field.fire.shots.clear()
			for enemy: Enemy in field.swarm.enemies.duplicate():
				if not enemy is Boss:
					enemy.position = boss.position + Vector2(3000, 0)
		field._physics_process(_TICK)
		boss = field.swarm.boss
		if boss == null:
			continue
		if boss.moves.size() > 1:
			boss.learn([kind] as Array[BossMove.Kind])
		field.set_move(Vector2.ZERO if boss.mood == Boss.Mood.WALK else Vector2.RIGHT * 0.2)
		time = time + _TICK if boss.mood == before else 0.0
		before = boss.mood
		if folder:
			if boss.move == boss.moves[0] and boss._attacks < 2 and i % 3 == 0:
				(await _picture(screen, field, boss, cell)).save_png("%s/%s_%03d.png" % [folder, BossMove.Kind.keys()[kind], shot])
				shot += 1
			if boss._attacks >= 2 or shot >= 200:
				break
			continue
		if boss.mood == wanted[found.size()][0] and time >= (wanted[found.size()][1] as float):
			found.append(await _picture(screen, field, boss, cell))
			if found.size() == wanted.size():
				break
	root.remove_child(screen)
	screen.free()
	return found


func _picture(screen: SubViewport, field: Battlefield, boss: Boss, cell: Vector2i) -> Image:
	for i: int in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture: Image = screen.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	var middle: Vector2 = (boss.position + field.player.position) * 0.5 - field.view().position
	var corner: Vector2 = (middle - Vector2(cell) * 0.5).floor().clamp(Vector2.ZERO, Vector2(ScreenPlan.FIELD - cell))
	return picture.get_region(Rect2i(Vector2i(corner), cell))


func _option(title: String, otherwise: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return otherwise
