extends SceneTree
## Measures who finds the way to a player who stands still behind trees or water:
##   godot --headless --path . --script res://tests/way_finding.gd [-- --part=1/4 --places=2 --show]
## In every arena it looks for places with something solid or wet close by. From all around, walkers, swimmers and a boss that
## never attacks set out one by one. Who has not arrived after 1.6 times the shortest way (and 3 seconds) counts as stuck.

const _TICK: float = 1.0 / 60.0
const _KINDS: Dictionary[String, int] = {"walkers": 19, "swimmers": 60, "bosses": 68}
const _STARTS: int = 10
const _FAR: float = 210.0 # pixels

var _world: World
var _swarm: Swarm
var _player: Player
var _sums: Dictionary[String, Array] = {}
var _used: int = 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	physics_interpolation = false
	var part: PackedStringArray = _option("part", "1/1").split("/")
	var places: int = _option("places", "2").to_int()
	var files: PackedStringArray = ResourceLoader.list_directory("res://data/arenas")
	for kind: String in _KINDS:
		_sums[kind] = [0, 0, 0.0]
	for i: int in range(part[0].to_int() - 1, files.size(), part[1].to_int()):
		if files[i].ends_with(".tres"):
			for number: int in places:
				_try(load("res://data/arenas/" + files[i]) as ArenaData, 100 + number, files[i])
	for kind: String in _sums:
		var sum: Array = _sums[kind]
		print("%s: %d of %d stuck, %.2f times the shortest way" % [kind, sum[0], sum[1], (sum[2] as float) / maxf(1.0, (sum[1] as int) - (sum[0] as int))])
	print("%.2f ms for each step of the swarm" % (_used / 1000.0 / maxf(1.0, _steps)))
	quit()


var _steps: int = 0


func _try(arena: ArenaData, number: int, file: String) -> void:
	_world = (load("res://src/world/world.tscn") as PackedScene).instantiate()
	root.add_child(_world)
	_world.begin(number, arena)
	_world.keep_around(Rect2(-700, -600, 1400, 1200), true)
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = number
	_player = (load("res://src/battlefield/player.tscn") as PackedScene).instantiate()
	root.add_child(_player)
	_player.show_species(SpeciesData.leader(25))
	_player.position = _hidden_place(rng)
	_swarm = Swarm.new()
	root.add_child(_swarm)
	_swarm.setup(_world, rng)
	var view: Rect2 = Rect2(_player.position - Vector2(500, 500), Vector2(1000, 1000)) # nobody is ever out of sight and replaced
	for i: int in 12: # so that the field is known
		_swarm.step(_TICK, _player, view)
	for kind: String in _KINDS:
		_walk_all(kind, rng, view, file)
	for node: Node in [_swarm, _player, _world]:
		node.free()


func _walk_all(kind: String, rng: RandomNumberGenerator, view: Rect2, file: String) -> void:
	var species: SpeciesData = SpeciesData.boss(_KINDS[kind]) if kind == "bosses" else SpeciesData.of(_KINDS[kind])
	var lengths: Dictionary[Vector2i, float] = _lengths(species.blocked_by)
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.level = 20
	order.strength = 1.0
	for i: int in _STARTS:
		var at: Vector2 = _player.position + Vector2.from_angle(TAU * i / _STARTS + rng.randf() * 0.5) * _FAR
		var cell: Vector2i = Vector2i((at / World.CELL).floor())
		if _world.is_blocked(at, species.blocked_by) or not lengths.has(cell):
			continue
		var enemy: Enemy
		if kind == "bosses":
			var boss: Boss = _swarm.spawn_boss(species, order, _player, view)
			boss.is_met = false
			enemy = boss
		else:
			enemy = _swarm.spawn_for_trainer(species, order, at)
		enemy.position = at
		var straight: float = maxf(lengths[cell], at.distance_to(_player.position))
		var most: int = roundi((3.0 + 1.6 * straight / species.speed) * 60.0)
		var walked: float = 0.0
		var arrived: bool = false
		for step: int in most:
			var before: Vector2 = enemy.position
			var begun: int = Time.get_ticks_usec()
			_swarm.step(_TICK, _player, view)
			_used += Time.get_ticks_usec() - begun
			_steps += 1
			walked += enemy.position.distance_to(before)
			if enemy.position.distance_to(_player.position) < species.radius + _player.species.radius + 2.0:
				arrived = true
				break
		_sums[kind][1] += 1
		if arrived:
			_sums[kind][2] += walked / maxf(1.0, straight - species.radius - _player.species.radius)
		else:
			_sums[kind][0] += 1
			if "--show" in OS.get_cmdline_user_args():
				print("%s %s: from %s to %s, stuck at %s" % [file, kind, at.round(), _player.position.round(), enemy.position.round()])
		if kind == "bosses":
			_swarm.forget_boss()
		else:
			_swarm.remove(enemy)


## A free place that something stands close to, on two sides if possible.
func _hidden_place(rng: RandomNumberGenerator) -> Vector2:
	var best: Vector2 = Vector2.ZERO
	var most: int = -1
	for i: int in 400:
		var cell: Vector2i = Vector2i(rng.randi_range(-18, 18), rng.randi_range(-14, 14))
		var at: Vector2 = (Vector2(cell) + Vector2(0.5, 0.5)) * World.CELL
		if _world.flags_at(cell) or _lengths_from(cell, WorldGenerator.SOLID | WorldGenerator.WET, 500) < 500:
			continue
		var count: int = 0
		for y: int in range(-2, 3):
			for x: int in range(-2, 3):
				count += 1 if _world.flags_at(cell + Vector2i(x, y)) else 0
		if count > most:
			most = count
			best = at
	return best


func _lengths_from(cell: Vector2i, blocked_by: int, enough: int) -> int:
	var known: Dictionary[Vector2i, bool] = {cell: true}
	var open: Array[Vector2i] = [cell]
	while not open.is_empty() and known.size() < enough:
		var from: Vector2i = open.pop_front()
		for way: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if not known.has(from + way) and not _world.flags_at(from + way) & blocked_by:
				known[from + way] = true
				open.append(from + way)
	return known.size()


## Pixels of the shortest way from every cell around, along the eight directions.
func _lengths(blocked_by: int) -> Dictionary[Vector2i, float]:
	var grid: AStarGrid2D = AStarGrid2D.new()
	var middle: Vector2i = Vector2i((_player.position / World.CELL).floor())
	grid.region = Rect2i(middle - Vector2i(22, 22), Vector2i(45, 45))
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	grid.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	grid.update()
	for y: int in range(grid.region.position.y, grid.region.end.y):
		for x: int in range(grid.region.position.x, grid.region.end.x):
			if _world.flags_at(Vector2i(x, y)) & blocked_by:
				grid.set_point_solid(Vector2i(x, y))
	var found: Dictionary[Vector2i, float] = {}
	for i: int in 200:
		var cell: Vector2i = Vector2i(((_player.position + Vector2.from_angle(TAU * i / 200.0) * _FAR) / World.CELL).floor())
		if found.has(cell) or grid.is_point_solid(cell):
			continue
		var way: Array[Vector2i] = grid.get_id_path(cell, middle)
		if way.is_empty():
			continue
		var length: float = 0.0
		for k: int in range(1, way.size()):
			length += Vector2(way[k] - way[k - 1]).length() * World.CELL
		found[cell] = length
	return found


func _option(title: String, otherwise: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("--%s=" % title):
			return argument.trim_prefix("--%s=" % title)
	return otherwise
