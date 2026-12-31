extends TestCase
## The worlds of all arenas: complete descriptions, the same world for the same seed, room to run.

const _SIDE: int = 12 # chunks of the piece of world that is looked at
const _CELLS: int = _SIDE * WorldGenerator.CHUNK
const _MOST_BLOCKED: float = 0.2
const _BRIGHTEST: float = 0.64 # mean of a ground in the light of its arena
const _MOST_CONTRAST: float = 0.15


func _book(arena: ArenaData) -> TileBook:
	return load(arena.tiles) as TileBook


func test_every_type_has_arenas() -> void:
	var known: Dictionary[StringName, bool] = {}
	for arena: ArenaData in ArenaBook.all():
		check(not known.has(arena.id), "%s is there only once" % arena.id)
		known[arena.id] = true
		equal(arena.resource_path.get_file(), "%s.tres" % arena.id, "file of the arena")
		equal(ArenaBook.find(arena.id), arena, "%s can be found" % arena.id)
	for type: PokeType.Kind in PokeType.Kind.values():
		check(not ArenaBook.of_type(type).is_empty(), "there are arenas for %s" % PokeType.title(type))
	equal(ArenaBook.find(&"nowhere"), null, "an arena that does not exist")


## Every name in a description has to be in the tile book.
func test_descriptions_are_complete() -> void:
	for arena: ArenaData in ArenaBook.all():
		var book: TileBook = _book(arena)
		check(not (arena.title.is_empty() or arena.music.is_empty()), "%s has a title and music" % arena.id)
		check(arena.grounds.size() >= 3, "%s has at least three grounds" % arena.id)
		for i: int in arena.grounds.size():
			var ground: GroundData = arena.grounds[i]
			check(book.grounds.has(ground.tiles), "%s: tiles of %s" % [arena.id, ground.title])
			check(not ground.title.is_empty() and not ground.types.is_empty() and ground.types.values().min() > 0.0, "%s: something comes from %s" % [arena.id, ground.title])
			for lower: int in i:
				check(book.edges.has(ground.tiles) or book.edges.has("%s>%s" % [ground.tiles, arena.grounds[lower].tiles]), "%s: edge of %s" % [arena.id, ground.title])
		for layer: LayerData in arena.layers:
			check(layer.ground in arena.grounds if layer.ground else book.walls.has(layer.wall), "%s: layer of %s" % [arena.id, layer.ground.title if layer.ground else String(layer.wall)])
		for growth: GrowthData in arena.growths:
			for thing: StringName in growth.things:
				check(book.things.has(thing), "%s: thing %s" % [arena.id, thing])
				var side: int = 14 if growth.large else 6
				check(book.things.has(thing) and book.things[thing][0] <= side and book.things[thing][1] + book.things[thing][2] <= side, "%s: %s fits into its square" % [arena.id, thing])
		for decoration: DecorationData in arena.decorations:
			for thing: StringName in decoration.things:
				check(book.things.has(thing) and book.things[thing][0] * book.things[thing][1] == 1, "%s: decoration %s is one cell large" % [arena.id, thing])
		for landmark: LandmarkData in arena.landmarks + ([arena.start] if arena.start else []):
			_check_landmark(arena, book, landmark)


## Letters, sizes and masks of all pieces, and one for every ways and waters there can be.
func test_pieces_are_complete() -> void:
	for arena: ArenaData in ArenaBook.all():
		if arena.chunks == null:
			continue
		var tiles: TileBook = _book(arena)
		var book: ChunkBook = arena.chunks
		book.read()
		equal(book.mistakes.size(), 0, "%s: %s" % [arena.id, book.mistakes])
		check(book.pieces.size() >= 30, "%s: %d pieces" % [arena.id, book.pieces.size()])
		for letter: String in book.grounds:
			check(arena.grounds.any(func(ground: GroundData) -> bool: return ground.tiles == book.grounds[letter]), "%s: ground %s" % [arena.id, letter])
		for letter: String in book.walls:
			check(tiles.walls.has(book.walls[letter]), "%s: wall %s" % [arena.id, letter])
		for letter: String in book.things:
			for title: String in book.things[letter]:
				check(title == "-" or tiles.things.has(StringName(title)), "%s: thing %s" % [arena.id, title])
				check(title == "-" or tiles.things[StringName(title)].slice(0, 2) == tiles.things[StringName(book.things[letter][0])].slice(0, 2), "%s: %s is as large as the others" % [arena.id, title])
		var titles: Dictionary[String, bool] = {}
		for piece: ChunkBook.Piece in book.pieces:
			var name_of: String = "%s, %s" % [arena.id, piece.title]
			check(not titles.has(piece.title), name_of + " is there only once")
			titles[piece.title] = true
			equal(piece.floors.size(), piece.side, name_of + ": rows of the floor")
			equal(piece.things.size(), piece.side * 2, name_of + ": rows of things")
			for row: String in piece.floors:
				equal(row.length(), piece.side, name_of + ": floor " + row)
				for letter: String in row:
					check(book.grounds.has(letter) or book.walls.has(letter) or ChunkBook.side_of(letter) >= 0, name_of + ": letter " + letter)
			for y: int in piece.things.size():
				equal(piece.things[y].length(), piece.side * 2, name_of + ": things " + piece.things[y])
				for x: int in piece.things[y].length():
					var letter: String = piece.things[y][x]
					check(letter == "." or book.things.has(letter), name_of + ": thing " + letter)
					if book.things.has(letter):
						var thing: PackedInt32Array = tiles.things[StringName(book.things[letter][0])]
						check(x + thing[0] <= piece.side * 2 and y + thing[1] <= piece.side * 2, "%s: %s stays inside" % [name_of, letter])
						var floor_letter: String = piece.floors[y >> 1][x >> 1]
						var side: int = ChunkBook.side_of(floor_letter)
						var is_taken: bool = side >= 4 or side >= 0 and Array(piece.paths).any(func(mask: int) -> bool: return mask >> side & 1)
						check(floor_letter != "~" and not book.walls.has(floor_letter) and not is_taken, "%s: %s stands in a way or a brook" % [name_of, letter])
		for kind: ChunkBook.Kind in [ChunkBook.Kind.WAY, ChunkBook.Kind.PLACE]:
			for mask: int in range(1, 16):
				check(_fits(book, kind, mask, 0), "%s: nothing of kind %d for the ways %d" % [arena.id, kind, mask])
		for mask: int in [1, 2, 4, 3, 5, 6, 10]: # the others are mirrored
			check(_fits(book, ChunkBook.Kind.WATER, 0, mask), "%s: no brook %d" % [arena.id, mask])
		check(_fits(book, ChunkBook.Kind.WATER, 5, 10) and _fits(book, ChunkBook.Kind.WATER, 10, 5), "%s: bridges" % arena.id)


func _fits(book: ChunkBook, kind: ChunkBook.Kind, way: int, water: int) -> bool:
	return book.pieces.any(func(piece: ChunkBook.Piece) -> bool: return piece.kind == kind and (way in piece.paths or ChunkBook.Piece._turned(way) in piece.paths) and (water in piece.waters))


## Whatever leaves a piece goes on in the next one: ways and brooks have no loose ends, and no piece lies beside itself.
func test_pieces_fit_together() -> void:
	for arena: ArenaData in ArenaBook.all():
		if arena.chunks == null:
			continue
		var twins: int = 0
		var seen: Dictionary[String, int] = {}
		for world_seed: int in [1, 2, 3, 4, 5, 6]:
			var layout: ChunkLayout = ChunkLayout.new(world_seed, arena, _book(arena))
			for i: int in 20 * 20:
				var at: Vector2i = Vector2i(i % 20 - 10, floori(i / 20.0) - 10)
				var spot: ChunkLayout.Spot = layout.spot_at(at)
				seen[spot.title] = seen.get(spot.title, 0) + 1
				for axis: int in 2:
					var next: Vector2i = at + [Vector2i.RIGHT, Vector2i.DOWN][axis]
					var out: int = 1 if axis == 0 else 2
					var back: int = 3 if axis == 0 else 0
					equal(layout.way_at(at) >> out & 1, layout.way_at(next) >> back & 1, "way at %s" % at)
					equal(layout.brook_at(at) >> out & 1, layout.brook_at(next) >> back & 1, "brook at %s" % at)
					var other: ChunkLayout.Spot = layout.spot_at(next)
					if other != spot and other.title == spot.title and spot.cells.size.x == 16:
						twins += 1
		check(twins <= 6 * 20 * 20 * 0.03, "%s: %d times the same beside itself" % [arena.id, twins])
		for world_seed: int in range(7, 60): # some are rare
			if arena.chunks.pieces.all(func(piece: ChunkBook.Piece) -> bool: return seen.has(piece.title)):
				break
			var layout: ChunkLayout = ChunkLayout.new(world_seed, arena, _book(arena))
			for i: int in 20 * 20:
				seen[layout.spot_at(Vector2i(i % 20 - 10, floori(i / 20.0) - 10)).title] = 1
		for piece: ChunkBook.Piece in arena.chunks.pieces:
			check(seen.has(piece.title), "%s: %s never comes" % [arena.id, piece.title])


## Three cells are free on every way to every place, so nobody gets stuck in a crowd.
func test_pieces_leave_wide_ways() -> void:
	for arena: ArenaData in ArenaBook.all():
		if arena.chunks == null:
			continue
		for world_seed: int in [101, 102, 103]:
			var free: PackedByteArray = _free_cells(arena, world_seed)
			var wide: PackedByteArray = []
			wide.resize(free.size())
			for y: int in range(1, _CELLS - 1):
				for i: int in range(y * _CELLS + 1, y * _CELLS + _CELLS - 1):
					var all: int = free[i]
					for step: int in [-1, 1, -_CELLS, _CELLS, -_CELLS - 1, 1 - _CELLS, _CELLS - 1, _CELLS + 1]:
						all &= free[i + step]
					wide[i] = all
			var count: int = wide.count(1)
			var reached: int = _reach(wide, (_SIDE * 8 + 3) * _CELLS + _SIDE * 8)
			check(reached > count * 0.985, "%s, world %d: %d of %d wide places can be reached" % [arena.id, world_seed, reached, count])


func _check_landmark(arena: ArenaData, book: TileBook, landmark: LandmarkData) -> void:
	var title: String = "%s: landmark %s" % [arena.id, landmark.title]
	var size: Vector2i = landmark.size()
	check(size.x % 2 == 0 and size.y % 2 == 0 and size.x > 0, title + " has an even size")
	check(size.x <= arena.landmark_square - 8 and size.y <= arena.landmark_square - 8, title + " fits into its square")
	for row: String in landmark.floor_plan:
		equal(row.length() * 2, size.x, title + ", width of the floor")
		for letter: String in row:
			check(letter in ".-" or landmark.floor_signs.has(letter) or landmark.wall_signs.has(letter), "%s, letter %s of the floor" % [title, letter])
	for letter: String in landmark.floor_signs:
		check(landmark.floor_signs[letter] in arena.grounds, "%s, ground %s" % [title, letter])
	for letter: String in landmark.wall_signs:
		check(book.walls.has(landmark.wall_signs[letter]), "%s, wall %s" % [title, letter])
	if landmark.floor_plan and landmark.thing_plan:
		equal(landmark.thing_plan.size(), size.y, title + ", rows of things")
	for row: String in landmark.thing_plan:
		equal(row.length(), size.x, title + ", width of the things")
		for letter: String in row:
			check(letter == "." or book.things.has(landmark.thing_signs.get(letter, &"")), "%s, thing %s" % [title, letter])


func test_same_seed_same_world() -> void:
	var places: Array[Vector2i] = [Vector2i(0, 0), Vector2i(-3, 5), Vector2i(17, -9), Vector2i(-40, -40)]
	for arena: ArenaData in ArenaBook.all():
		var a: WorldGenerator = WorldGenerator.new(42, arena, _book(arena))
		var b: WorldGenerator = WorldGenerator.new(42, arena, _book(arena))
		var other: WorldGenerator = WorldGenerator.new(43, arena, _book(arena))
		var first: Array[WorldGenerator.Chunk] = []
		for place: Vector2i in places:
			first.append(a.build(place))
		var different: int = 0
		for i: int in range(places.size() - 1, -1, -1): # the other way round, on a second generator
			var again: WorldGenerator.Chunk = b.build(places[i])
			check(again.cells == first[i].cells and again.flags == first[i].flags and again.plots == first[i].plots, "%s: chunk %s is the same again" % [arena.id, places[i]])
			if other.build(places[i]).cells != first[i].cells:
				different += 1
		check(different >= 3, "%s: another seed gives another world" % arena.id)


## The first picture of a round is another one each time.
func test_starts_differ() -> void:
	for arena: ArenaData in ArenaBook.all():
		var places: Dictionary[String, bool] = {}
		var titles: Dictionary[String, bool] = {}
		for world_seed: int in 24:
			var generator: WorldGenerator = WorldGenerator.new(world_seed, arena, _book(arena))
			var stamp: WorldGenerator.Stamp = generator.first_landmark()
			titles[stamp.landmark.title if stamp else ""] = true
			var beside: WorldGenerator.Chunk = generator.build(Vector2i(-1, 0))
			if arena.chunks:
				titles[generator.first_piece()] = true
				places["%d" % hash(beside.cells)] = true
			else:
				places["%s %s" % [stamp.landmark.title, stamp.cells.position] if stamp else ""] = true
			var left: PackedByteArray = beside.flags
			var right: PackedByteArray = generator.build(Vector2i.ZERO).flags
			var blocked: int = 0
			for y: int in range(1, 6):
				for x: int in range(-2, 3):
					blocked += 1 if (left if x < 0 else right)[y * 16 + (x & 15)] != 0 else 0
			equal(blocked, 0, "%s, world %d: something is in the way at the start" % [arena.id, world_seed])
		check(titles.size() >= 3, "%s: %d different landmarks at the start" % [arena.id, titles.size()])
		check(places.size() >= 10, "%s: %d different starts in 24 worlds" % [arena.id, places.size()])


func test_every_season_comes() -> void:
	var seen: Dictionary[int, bool] = {}
	for i: int in 40:
		seen[WorldGenerator.season_of(i)] = true
	equal(seen.size(), 4, "seasons in 40 worlds")


## Whatever lies under everything else has no holes, and tops of walls neither.
func test_no_gaps() -> void:
	for arena: ArenaData in ArenaBook.all():
		var book: TileBook = _book(arena)
		var last: int = book.still + book.moving * TileBook.PHASES
		for sheet: Texture2D in book.sheets:
			var picture: Image = sheet.get_image()
			check(ceili(last / float(TileBook.COLUMNS)) * World.CELL == picture.get_height() and picture.get_height() <= 4096, "%s: size of the sheet" % arena.id)
			var full: Dictionary[int, bool] = {}
			for ground: GroundData in arena.grounds:
				for tile: int in book.grounds[ground.tiles]:
					full[tile] = true
			for title: StringName in book.walls:
				for tile: int in book.walls[title].slice(0, 16):
					full[tile] = true
			for tile: int in full:
				for phase: int in TileBook.PHASES if tile >= book.still else 1:
					var number: int = tile + phase * book.moving
					var part: Image = picture.get_region(Rect2i(number % TileBook.COLUMNS * 16, floori(number / float(TileBook.COLUMNS)) * 16, 16, 16))
					part.convert(Image.FORMAT_RGBA8)
					check(part.detect_alpha() == Image.ALPHA_NONE and tile > 0, "%s: tile %d has a hole" % [arena.id, number])


## The game is played in a dark room, and small figures have to stand out: no large area is bright or restless.
func test_grounds_are_calm() -> void:
	for arena: ArenaData in ArenaBook.all():
		var book: TileBook = _book(arena)
		for sheet: Texture2D in book.sheets:
			var picture: Image = sheet.get_image()
			picture.convert(Image.FORMAT_RGBA8)
			for ground: GroundData in arena.grounds:
				var sum: float = 0.0
				var squares: float = 0.0
				for i: int in 16 * 64: # every second pixel in both directions
					var tile: int = book.grounds[ground.tiles][i >> 6]
					var corner: Vector2i = Vector2i(tile % TileBook.COLUMNS, floori(tile / float(TileBook.COLUMNS))) * 16
					var light: float = (picture.get_pixelv(corner + Vector2i(i & 7, i >> 3 & 7) * 2) * arena.light.tint).get_luminance()
					sum += light
					squares += light * light
				var mean: float = sum / 1024.0
				check(mean <= _BRIGHTEST, "%s: %s is too bright, %.2f" % [arena.id, ground.title, mean])
				check(squares / 1024.0 - mean * mean <= _MOST_CONTRAST * _MOST_CONTRAST, "%s: %s is too restless, %.2f" % [arena.id, ground.title, sqrt(squares / 1024.0 - mean * mean)])


## Most ground belongs to the main type, and there is something else as well.
func test_ground_suits_the_type() -> void:
	for arena: ArenaData in ArenaBook.all():
		var suits: int = 0
		var plots: int = 0
		var kinds: Dictionary[int, bool] = {}
		for world_seed: int in [11, 12, 13]:
			var generator: WorldGenerator = WorldGenerator.new(world_seed, arena, _book(arena))
			for i: int in 100:
				for ground: int in generator.build(Vector2i(i % 10 - 5, floori(i / 10.0) - 5)).plots:
					var types: Dictionary[PokeType.Kind, float] = arena.grounds[ground].types
					plots += 1
					if types.get(arena.main_type, 0.0) >= types.values().max():
						suits += 1
					for type: int in types:
						kinds[type] = true
		check(suits >= plots * 0.5, "%s: %d %% of the ground suit the main type" % [arena.id, roundi(100.0 * suits / plots)])
		check(kinds.size() >= 2 and kinds.size() <= 7, "%s: %d types" % [arena.id, kinds.size()])


## Not too much in the way, and nobody gets locked in: nearly every free place can be reached from the start.
func test_room_to_run() -> void:
	for arena: ArenaData in ArenaBook.all():
		var all_blocked: float = 0.0
		var seeds: Array[int] = [101, 102, 103, 104]
		for world_seed: int in seeds:
			var free: PackedByteArray = _free_cells(arena, world_seed)
			var land: int = free.count(1)
			all_blocked += 1.0 - float(land) / free.size()
			var start: int = (_SIDE * 8 + 3) * _CELLS + _SIDE * 8
			equal(free[start], 1, "%s, world %d: the start is free" % [arena.id, world_seed])
			var reached: int = _reach(free, start)
			check(reached > land * 0.97, "%s, world %d: %d of %d free cells can be reached" % [arena.id, world_seed, reached, land])
		all_blocked /= seeds.size()
		check(all_blocked <= _MOST_BLOCKED, "%s: %.1f %% blocked" % [arena.id, all_blocked * 100.0])


func _free_cells(arena: ArenaData, world_seed: int) -> PackedByteArray:
	var generator: WorldGenerator = WorldGenerator.new(world_seed, arena, _book(arena))
	var free: PackedByteArray = []
	free.resize(_CELLS * _CELLS)
	for cy: int in _SIDE:
		for cx: int in _SIDE:
			var flags: PackedByteArray = generator.build(Vector2i(cx - (_SIDE >> 1), cy - (_SIDE >> 1))).flags
			for i: int in flags.size():
				if flags[i] == 0:
					free[(cy * 16 + (i >> 4)) * _CELLS + cx * 16 + (i & 15)] = 1
	return free


## Number of cells that can be reached. They are marked as not free.
func _reach(free: PackedByteArray, start: int) -> int:
	var queue: PackedInt32Array = [start]
	free[start] = 0
	var reached: int = 0
	while reached < queue.size():
		var i: int = queue[reached]
		reached += 1
		if i % _CELLS > 0 and free[i - 1] == 1:
			free[i - 1] = 0
			queue.append(i - 1)
		if i % _CELLS < _CELLS - 1 and free[i + 1] == 1:
			free[i + 1] = 0
			queue.append(i + 1)
		if i >= _CELLS and free[i - _CELLS] == 1:
			free[i - _CELLS] = 0
			queue.append(i - _CELLS)
		if i < free.size() - _CELLS and free[i + _CELLS] == 1:
			free[i + _CELLS] = 0
			queue.append(i + _CELLS)
	return reached


## Between walls there are always at least two plots, four cells. Nothing but the walls is looked at here. This is about the older way to build
## a map without pieces, which measure.gd and arena_pictures.gd compare with; for the pieces see test_pieces_leave_wide_ways.
func test_no_narrow_corridors() -> void:
	for arena: ArenaData in ArenaBook.all():
		var bare: ArenaData = arena.duplicate()
		bare.chunks = null
		bare.growths = []
		bare.landmarks = []
		bare.start = null
		var narrow: int = 0
		for world_seed: int in [201, 202]:
			var free: PackedByteArray = _free_cells(bare, world_seed)
			for i: int in range(2, _CELLS - 6):
				for j: int in range(0, _CELLS, 2):
					for step: Vector2i in [Vector2i(1, _CELLS), Vector2i(_CELLS, 1)]: # sideways, downwards
						var at: int = i * step.x + j * step.y
						if free[at - step.x] == 0 and free[at] == 1 and free[at + 3 * step.x] == 0:
							narrow += 1
		equal(narrow, 0, "%s: places with less than four free cells between two walls" % arena.id)


## A chunk has to be made between two pictures, and a handheld is slower than this computer.
func test_chunks_are_made_quickly() -> void:
	for arena: ArenaData in ArenaBook.all():
		var generator: WorldGenerator = WorldGenerator.new(7, arena, _book(arena))
		var times: PackedInt32Array = []
		for i: int in 90:
			var started: int = Time.get_ticks_usec()
			generator.build(Vector2i(i % 9, floori(i / 9.0)))
			times.append(Time.get_ticks_usec() - started)
		times.sort()
		check(times[45] < 1500, "%s: %d us for a chunk" % [arena.id, times[45]])


func test_world_knows_what_lies_where() -> void:
	var world: World = (load("res://src/world/world.tscn") as PackedScene).instantiate()
	tree.root.add_child(world)
	for arena: ArenaData in ArenaBook.all().slice(0, 3):
		world.begin(5, arena)
		world.keep_around(Rect2(-240, -135, 480, 270), true)
		check(world.chunk_count() >= 9, "chunks around the start: %d" % world.chunk_count())
		equal(world.flags_at(Vector2i(0, 3)), 0, "%s: the start is free" % arena.id)
		var chunk: WorldGenerator.Chunk = world.generator.build(Vector2i(-1, 0))
		for i: int in 64:
			var at: Vector2 = Vector2(-256 + (i & 7) * 32 + 9, (i >> 3) * 32 + 30)
			equal(world.ground_at(at), arena.grounds[chunk.plots[i]], "%s: ground at %s" % [arena.id, at])
			equal(world.spawn_types(at), arena.grounds[chunk.plots[i]].types, "%s: types at %s" % [arena.id, at])
	world.free()


func test_every_type_has_three_arenas() -> void:
	for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		equal(ArenaBook.of_type(type).size(), 3, "arenas of %s" % PokeType.title(type))
