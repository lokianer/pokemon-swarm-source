class_name World
extends Node2D
## The endless world of an arena: makes the chunks around the camera, forgets the far ones and knows what lies where.

const CELL: int = 16
const _LOOK_AHEAD: float = 6.0 # pixels between two places where something could be in the way
const _LAKE_RINGS: int = 20 # with three cells from one to the next
const _RINGS: int = 16 # cells around a point that are looked through for a free place
## Pixels loaded beyond the visible part.
const _AHEAD: float = 128.0
const _SIDE: int = WorldGenerator.CHUNK * CELL # pixels of a chunk
const _SHADER: Shader = preload("res://src/world/ground.gdshader")
const _NIGHT_NEAR: Color = Color(0.62, 0.66, 0.88) # factors on the light
const _NIGHT_FAR: Color = Color(0.36, 0.4, 0.64)
const _NIGHT_REACH: float = 150.0 # pixels
const _FALLING: float = 2.5 # seconds until it is night or day
const _TURNING: float = 0.12 # of the light in a second, when the weather changes
const _MIST: Texture2D = preload("res://assets/world/mist.png")
const _CLOUDS: Texture2D = preload("res://assets/world/clouds.png")

var arena: ArenaData
var generator: WorldGenerator

var _chunks: Dictionary[Vector2i, WorldGenerator.Chunk] = {}
var _pictures: Dictionary[Vector2i, Array] = {} # two sprites for each chunk
var _night: float = 0.0 # 1 at night, everything between in the evening
var _tint: Vector3 = Vector3.ONE # of the weather
var _sky: ArenaSky = ArenaSky.new()
var _unused: Array[Array] = []
var _below: ShaderMaterial = _make_material(false)
var _over: ShaderMaterial = _make_material(true)

@onready var _ground: Node2D = $Ground
@onready var _above: Node2D = $Above
@onready var _weather: Weather = $Weather


## Starts anew. The same number and the same arena always give the same world. Without a sky it is a dry day.
func begin(new_seed: int, new_arena: ArenaData, sky: ArenaSky = null) -> void:
	arena = new_arena
	_sky = sky if sky else ArenaSky.new()
	_night = _target_night()
	_tint = _target_tint()
	var book: TileBook = load(arena.tiles) as TileBook
	generator = WorldGenerator.new(new_seed, arena, book)
	for coords: Vector2i in _chunks.keys():
		_forget(coords)
	for material_: ShaderMaterial in [_below, _over]:
		material_.set_shader_parameter("sheet", book.sheets[_sheet_of(new_seed) if book.sheets.size() > 1 else 0])
		material_.set_shader_parameter("season", _sky.season if book.sheets.size() == 1 and Season.reaches(arena) else Season.Kind.NONE)
		material_.set_shader_parameter("still", book.still)
		material_.set_shader_parameter("moving", book.moving)
	_shine()
	_weather.begin(_air())


## Another sky over the same arena. The light changes little by little.
func change_sky(sky: ArenaSky) -> void:
	_sky = sky
	_weather.begin(_air())


## Loads what is missing around the visible part. One chunk per call is enough while walking.
func keep_around(view: Rect2, at_once: bool = false) -> void:
	_weather.view = view
	var area: Rect2 = view.grow(_AHEAD)
	var first: Vector2i = _chunk_at(area.position)
	var last: Vector2i = _chunk_at(area.end)
	for y: int in range(first.y, last.y + 1):
		for x: int in range(first.x, last.x + 1):
			if not _chunks.has(Vector2i(x, y)):
				_show(Vector2i(x, y))
				if not at_once:
					return
	for coords: Vector2i in _chunks:
		if coords.x < first.x - 2 or coords.y < first.y - 2 or coords.x > last.x + 2 or coords.y > last.y + 2:
			_forget(coords)
			return


## Special places take pieces of the land. What is loaded around them is made anew.
func set_places(blocks: Dictionary[Vector2i, Array]) -> void:
	generator.set_places(blocks)
	for piece: Vector2i in blocks:
		var around: Rect2 = Rect2(Vector2(piece) * _SIDE, Vector2.ZERO).grow(_SIDE * 1.5)
		for coords: Vector2i in _chunks.keys():
			if around.intersects(Rect2(coords * _SIDE, Vector2(_SIDE, _SIDE))):
				_forget(coords)


## All that are loaded.
func chunks() -> Array[Vector2i]:
	return _chunks.keys()


func chunk_count() -> int:
	return _chunks.size()


## What lies there. Decides which Pokémon come from this place.
func ground_at(at: Vector2) -> GroundData:
	var plot: Vector2i = Vector2i(floori(at.x * 0.03125), floori(at.y * 0.03125))
	var chunk: WorldGenerator.Chunk = _chunks.get(Vector2i(plot.x >> 3, plot.y >> 3))
	return arena.grounds[chunk.plots[(plot.y & 7) * 8 + (plot.x & 7)] if chunk else 0]


## How often each type comes from there, compared with each other.
func spawn_types(at: Vector2) -> Dictionary[PokeType.Kind, float]:
	return ground_at(at).types


## Flags of a cell. A place that is not loaded yet counts as free.
func flags_at(cell: Vector2i) -> int:
	var chunk: WorldGenerator.Chunk = _chunks.get(Vector2i(cell.x >> 4, cell.y >> 4))
	return chunk.flags[(cell.y & 15) * 16 + (cell.x & 15)] if chunk else 0


## Flags of a whole chunk, empty if it is not loaded.
func chunk_flags(coords: Vector2i) -> PackedByteArray:
	var chunk: WorldGenerator.Chunk = _chunks.get(coords)
	return chunk.flags if chunk else PackedByteArray()


## Its grounds, as places in ArenaData.grounds: 8 x 8 plots of 2 x 2 cells.
func chunk_plots(coords: Vector2i) -> PackedByteArray:
	return _chunks[coords].plots


func is_blocked(point: Vector2, blocked_by: int) -> bool:
	return flags_at(Vector2i(floori(point.x * 0.0625), floori(point.y * 0.0625))) & blocked_by != 0


## The closest place around a point where nothing blocks a body and that suits, the point itself if there is none far and wide.
func free_near(at: Vector2, blocked_by: int, suits: Callable = Callable()) -> Vector2:
	if not is_blocked(at, blocked_by):
		return at
	for ring: int in range(1, _RINGS):
		for i: int in 8 + ring * 2:
			var place: Vector2 = at + Vector2.from_angle(TAU * i / (8 + ring * 2)) * ring * CELL
			if not is_blocked(place, blocked_by) and (not suits.is_valid() or suits.call(place)):
				return place
	return at


## The closest place around a point that no large lake covers, also where nothing is loaded.
func shore_near(at: Vector2) -> Vector2:
	for ring: int in _LAKE_RINGS:
		for i: int in 1 if ring == 0 else 12:
			var place: Vector2 = at + Vector2.from_angle(TAU * i / 12.0) * ring * CELL * 3.0
			if not generator.is_lake(place):
				return place
	return at


## How many pixels a body can go in this direction before something stops it.
func free_way(from: Vector2, way: Vector2, most: float, half: Vector2, blocked_by: int) -> float:
	var far: float = 0.0
	while far < most:
		var next: Vector2 = from + way * minf(far + _LOOK_AHEAD, most)
		if slide(from + way * far, next - from - way * far, half, blocked_by).distance_squared_to(next) > 0.01:
			break
		far = minf(far + _LOOK_AHEAD, most)
	return far


## Moves a body with the given half size and lets it slide along what is in the way.
func slide(from: Vector2, way: Vector2, half: Vector2, blocked_by: int) -> Vector2:
	var to: Vector2 = from
	if way.x != 0.0:
		var edge: float = from.x + way.x + signf(way.x) * half.x
		var upper: bool = is_blocked(Vector2(edge, from.y - half.y), blocked_by)
		var lower: bool = is_blocked(Vector2(edge, from.y + half.y), blocked_by)
		if not (upper or lower):
			to.x += way.x
		elif upper != lower and absf(way.y) < absf(way.x) * 0.5: # only a corner is in the way: walk around it
			to.y += absf(way.x) * (0.7 if upper else -0.7)
	if way.y != 0.0:
		var edge: float = from.y + way.y + signf(way.y) * half.y
		var left: bool = is_blocked(Vector2(to.x - half.x, edge), blocked_by)
		var right: bool = is_blocked(Vector2(to.x + half.x, edge), blocked_by)
		if not (left or right):
			to.y += way.y
		elif left != right and absf(way.x) < absf(way.y) * 0.5:
			to.x += absf(way.y) * (0.7 if left else -0.7)
	if is_blocked(to, blocked_by) and not is_blocked(from, blocked_by):
		return from
	return to


func _process(delta: float) -> void:
	if arena and (_night != _target_night() or _tint != _target_tint()):
		_night = move_toward(_night, _target_night(), delta / _FALLING)
		_tint = _tint.move_toward(_target_tint(), delta * _TURNING)
		_shine()
	var viewport: Viewport = get_viewport()
	var middle: Vector2 = viewport.canvas_transform.affine_inverse() * (viewport.get_visible_rect().size * 0.5)
	for material_: ShaderMaterial in [_below, _over]:
		material_.set_shader_parameter("middle", middle)
		material_.set_shader_parameter("flash", _weather.flash)


func _chunk_at(point: Vector2) -> Vector2i:
	return Vector2i((point / _SIDE).floor())


func _show(coords: Vector2i) -> void:
	var chunk: WorldGenerator.Chunk = generator.build(coords)
	_chunks[coords] = chunk
	var picture: ImageTexture = ImageTexture.create_from_image(Image.create_from_data(WorldGenerator.CHUNK, WorldGenerator.CHUNK * 3, false, Image.FORMAT_RGBA8, chunk.cells.to_byte_array()))
	var sprites: Array = _unused.pop_back() if _unused else [_make_sprite(_ground, _below), _make_sprite(_above, _over)]
	for sprite: Sprite2D in sprites:
		sprite.texture = picture
		sprite.position = coords * _SIDE
		sprite.show()
	_pictures[coords] = sprites


func _forget(coords: Vector2i) -> void:
	for sprite: Sprite2D in _pictures[coords]:
		sprite.hide()
	_unused.append(_pictures[coords])
	_pictures.erase(coords)
	_chunks.erase(coords)


func _make_sprite(parent: Node2D, look: ShaderMaterial) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.centered = false
	sprite.region_enabled = true
	sprite.region_rect = Rect2(0, 0, WorldGenerator.CHUNK, WorldGenerator.CHUNK)
	sprite.scale = Vector2.ONE * CELL
	sprite.material = look
	parent.add_child(sprite)
	return sprite


func _make_material(above: bool) -> ShaderMaterial:
	var look: ShaderMaterial = ShaderMaterial.new()
	look.shader = _SHADER
	look.set_shader_parameter("above", above)
	look.set_shader_parameter("mist_picture", _MIST)
	look.set_shader_parameter("cloud_picture", _CLOUDS)
	return look


## Arenas where it is always night are dark already.
func _target_night() -> float:
	return 1.0 if _sky.is_night and arena.climate != ArenaData.Climate.NIGHT else 0.0


func _target_tint() -> Vector3:
	var coming: WeatherData = _sky.coming_over(arena)
	return Vector3(coming.tint.r, coming.tint.g, coming.tint.b) if coming else Vector3.ONE


## What falls or drifts there. Weather that comes takes the place of everything else.
func _air() -> WeatherData:
	var coming: WeatherData = _sky.coming_over(arena)
	if coming:
		return coming
	var seasonal: WeatherData = Season.air(_sky.season, arena)
	return seasonal if seasonal else arena.weather


## Of those for the four seasons. Without a date the world decides.
func _sheet_of(new_seed: int) -> int:
	return _sky.season - Season.Kind.SPRING if _sky.season != Season.Kind.NONE else WorldGenerator.season_of(new_seed)


func _shine() -> void:
	var light: LightData = arena.light if arena.light else LightData.new()
	var air: Color = Color(_tint.x, _tint.y, _tint.z)
	var near: Color = light.tint * air * Color.WHITE.lerp(_NIGHT_NEAR, _night)
	var far: Color = (light.far if light.reach > 0.0 else light.tint) * air * Color.WHITE.lerp(_NIGHT_FAR, _night)
	for look: ShaderMaterial in [_below, _over]:
		look.set_shader_parameter("tint", near)
		look.set_shader_parameter("far", far)
		look.set_shader_parameter("reach", light.reach if light.reach > 0.0 else _NIGHT_REACH if _night > 0.0 else 0.0)
		look.set_shader_parameter("hue", light.hue)
		look.set_shader_parameter("mist", light.mist)
		look.set_shader_parameter("mist_drift", light.mist_drift)
		look.set_shader_parameter("clouds", light.clouds)
