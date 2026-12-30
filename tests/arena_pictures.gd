extends SceneTree
## Saves pictures of arenas with a crowd of Pokémon on them, several worlds side by side:
##   godot --path . --script res://tests/arena_pictures.gd -- --arenas=volcano,village_green --worlds=1,2 --to=FOLDER [--size=480x270] [--scale=2] [--at=0,60] [--count=70]
## --pieces=0 makes an arena without its ChunkBook, --count=0 leaves them empty, --sky=night,rain (or sun, sandstorm, hail) gives them another sky,
## --day=20261224 another season.
## Needs real rendering, so not with --headless.

const _ENEMY: PackedScene = preload("res://src/battlefield/enemy.tscn")

var _viewport: SubViewport = SubViewport.new()
var _world: World
var _actors: Node2D = Node2D.new()


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	var numbers: PackedFloat64Array = _option("--size", "480x270").split_floats("x")
	var middle: PackedFloat64Array = _option("--at", "8,60").split_floats(",")
	_viewport.size = Vector2i(roundi(numbers[0]), roundi(numbers[1]))
	_viewport.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_viewport)
	_world = (load("res://src/world/world.tscn") as PackedScene).instantiate()
	_viewport.add_child(_world)
	_actors.y_sort_enabled = true
	_viewport.add_child(_actors)
	var view: Rect2 = Rect2(Vector2(middle[0], middle[1]) - Vector2(_viewport.size) * 0.5, _viewport.size)
	_viewport.canvas_transform = Transform2D(0.0, -view.position)
	var worlds: PackedStringArray = _option("--worlds", "1").split(",")
	var factor: int = int(_option("--scale", "1"))
	for arena: ArenaData in ArenaBook.all():
		if not String(arena.id) in _option("--arenas", String(arena.id)).split(","):
			continue
		if _option("--pieces", "1") == "0":
			arena.chunks = null
		var columns: int = mini(worlds.size(), int(_option("--columns", "2")))
		var all: Image = Image.create_empty(columns * (_viewport.size.x * factor + 8) - 8, ceili(worlds.size() / float(columns)) * (_viewport.size.y * factor + 8) - 8, false, Image.FORMAT_RGB8)
		for i: int in worlds.size():
			_world.begin(int(worlds[i]), arena, _sky())
			_world.keep_around(view, true)
			_place_crowd(view, int(worlds[i]), int(_option("--count", "70")))
			for frame: int in 4:
				await process_frame
			await RenderingServer.frame_post_draw
			var picture: Image = _viewport.get_texture().get_image()
			picture.convert(Image.FORMAT_RGB8)
			picture.resize(picture.get_width() * factor, picture.get_height() * factor, Image.INTERPOLATE_NEAREST)
			all.blit_rect(picture, Rect2i(Vector2i.ZERO, picture.get_size()), Vector2i(i % columns, floori(float(i) / columns)) * (picture.get_size() + Vector2i(8, 8)))
		all.save_png("%s/%s.png" % [_option("--to", "user://"), arena.id])
	for line: String in errors.found:
		print("ENGINE: ", line)
	print("done, %d errors" % errors.found.size())
	quit(0 if errors.found.is_empty() else 1)


func _sky() -> ArenaSky:
	var sky: ArenaSky = ArenaSky.new()
	sky.season = Season.of_day(int(_option("--day", "0")))
	sky.is_night = "night" in _option("--sky", "")
	for kind: String in WeatherData.Kind:
		if kind.to_lower() in _option("--sky", ""):
			sky.weather = WeatherData.Kind[kind]
	return sky


## Every Pokémon stands where its type comes from.
func _place_crowd(view: Rect2, luck: int, count: int) -> void:
	for child: Node in _actors.get_children():
		child.free()
	if count == 0:
		return
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = luck
	_add_pokemon(4, view.get_center(), Vector2.DOWN)
	for i: int in count:
		var at: Vector2 = view.position + Vector2(rng.randf(), rng.randf()) * view.size
		var types: Dictionary[PokeType.Kind, float] = _world.spawn_types(at)
		var type: PokeType.Kind = types.keys()[rng.rand_weighted(PackedFloat32Array(types.values()))]
		if _world.is_blocked(at, WorldGenerator.SOLID) or (_world.is_blocked(at, WorldGenerator.WET) and type != PokeType.Kind.WATER) or at.distance_to(view.get_center()) < 24.0:
			continue
		var records: Array[SpeciesRecord] = SpeciesBook.of_type(type, 1)
		if not records.is_empty(): # nobody of the first 151 is of the type Unlicht
			_add_pokemon(records[rng.randi() % records.size()].number, at, Vector2.from_angle(rng.randf() * TAU))


func _add_pokemon(number: int, at: Vector2, direction: Vector2) -> void:
	var pokemon: Walker = _ENEMY.instantiate()
	_actors.add_child(pokemon)
	pokemon.show_species(SpeciesData.of(number))
	pokemon.position = at.round()
	pokemon.turn(direction)
	pokemon.walk(direction * 0.1)


func _option(title: String, otherwise: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return otherwise
