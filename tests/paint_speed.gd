extends SceneTree
## Measures how long the painting of the attacks takes in a frame: four attacks at level 5 against a crowd of 170 on the real
## world. Needs real rendering, so not with --headless but unseen:
##   python tools/hidden.py 55 godot --path . --disable-vsync --script res://tests/paint_speed.gd
## With --part=2/3 only the second third of the fused attacks, one after the other or they slow each other down. With --each it measures every form and every fused attack with a show of its own alone.

const _CROWD: int = 170
const _FRAMES: int = 360
const _WARM: int = 40 # frames before it counts
const _LIMIT: float = 1.5 # milliseconds
## Four attacks at a time, those with many pictures together.
const _SETS: Array[Dictionary] = [
	{AttackData.Form.QUAKE: PokeType.Kind.FIRE, AttackData.Form.BEAM: PokeType.Kind.WATER, AttackData.Form.POOL: PokeType.Kind.POISON, AttackData.Form.IMPACT: PokeType.Kind.NORMAL},
	{AttackData.Form.CHAIN: PokeType.Kind.ELECTRIC, AttackData.Form.ORBIT: PokeType.Kind.ROCK, AttackData.Form.RUSH: PokeType.Kind.DRAGON, AttackData.Form.FAN: PokeType.Kind.GRASS},
	{AttackData.Form.BEAM: PokeType.Kind.NORMAL, AttackData.Form.QUAKE: PokeType.Kind.GROUND, AttackData.Form.SHOT: PokeType.Kind.ICE, AttackData.Form.SLASH: PokeType.Kind.DARK},
]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	physics_interpolation = false
	if "--each" in OS.get_cmdline_user_args():
		for form: AttackData.Form in AttackData.Form.values():
			await _measure([FormBench.attack(form, PokeType.Kind.NORMAL)])
		for pair: String in FusionShow.all():
			await _measure([FormBench.fused(pair)])
		quit()
		return
	await _measure([])
	var worst: float = 0.0
	for four: Dictionary in _SETS:
		var usual: Array[AttackData] = []
		for form: AttackData.Form in four:
			usual.append(FormBench.attack(form, four[form] as PokeType.Kind))
		worst = maxf(worst, await _measure(usual))
	var fused: Array[AttackData] = []
	var pairs: Array = _part_of(FusionShow.all().keys())
	for pair: String in pairs:
		fused.append(FormBench.fused(pair))
		if fused.size() == 4 or pair == pairs[-1]:
			worst = maxf(worst, await _measure(fused))
			fused.clear()
	print("%s: %.2f ms in the most expensive case, %.1f ms allowed" % ["ok" if worst <= _LIMIT else "TOO SLOW", worst, _LIMIT])
	quit(0 if worst <= _LIMIT else 1)


func _part_of(pairs: Array) -> Array:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("--part="):
			var part: PackedStringArray = argument.trim_prefix("--part=").split("/")
			var fours: float = ceilf(pairs.size() / 4.0) / part[1].to_int() # whole groups, so that they are the same in every split
			return pairs.slice(ceili(fours * (part[0].to_int() - 1)) * 4, ceili(fours * part[0].to_int()) * 4)
	return pairs


## Milliseconds of all _draw in a frame that only one of a hundred frames exceeds.
func _measure(attacks: Array[AttackData]) -> float:
	var bench: FormBench = FormBench.new(root, 6, _CROWD, 4, 102, Vector2(420, 260), 1000000.0)
	var names: PackedStringArray = []
	for attack: AttackData in attacks:
		bench.learn(attack, 5)
		names.append(attack.title)
	bench.gather(200)
	# whoever asks first is painted first: one asks before the attacks and one after them
	var clock: PackedInt64Array = [0, 0]
	var watches: Array[Node2D] = [Node2D.new(), Node2D.new()]
	for i: int in 2:
		bench.field.add_child(watches[i])
		watches[i].draw.connect(func() -> void: clock[i] = Time.get_ticks_usec())
	var view: RID = bench.screen.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	var times: Array[float] = []
	var sum: float = 0.0
	var renderer: float = 0.0
	var draws: int = 0
	for i: int in _FRAMES + _WARM:
		watches[0].queue_redraw()
		bench.step()
		bench.field.numbers._process(FormBench.TICK)
		watches[1].queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		if i >= _WARM:
			times.append((clock[1] - clock[0]) * 0.001)
			sum += times[times.size() - 1]
			renderer += RenderingServer.viewport_get_measured_render_time_cpu(view)
			draws += RenderingServer.viewport_get_render_info(view, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
	bench.free_all()
	times.sort()
	var high: float = times[floori(_FRAMES * 0.99)]
	print("%s: painting %.2f ms in the mean, %.2f ms at most; renderer %.2f ms, %d draw calls" % [", ".join(names) if not names.is_empty() else "Nobody attacks", sum / _FRAMES, high, renderer / _FRAMES, roundi(draws / float(_FRAMES))])
	return high
