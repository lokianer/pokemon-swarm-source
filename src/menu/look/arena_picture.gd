class_name ArenaPicture
extends Control
## The world in which the next round begins, for PageView.living. It glides past slowly, and whoever lives there walks
## around in it.

const _GLIDE: float = 18.0 # pixels per second
const _START: Vector2 = Vector2(8, 60) # where a round begins
const _EACH: float = 3400.0 # square pixels for each of them
const _HALF: Vector2 = Vector2(5, 3)
const _OUTSIDE: float = 40.0 # pixels from the edge at which they are out of sight
const _CHUNKS: int = 4 # that are made in a frame


class Local:
	extends RefCounted
	var species: SpeciesData
	var at: Vector2
	var way: Vector2 = Vector2.ZERO
	var look: int = 0
	var pace: float = 0.0
	var until: float = 0.0


var _arena: ArenaData
var _seed: int = 0
var _sky: ArenaSky
var _wildlife: Wildlife
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _world: World = (load("res://src/world/world.tscn") as PackedScene).instantiate()
var _camera: Camera2D = Camera2D.new()
var _folk: Node2D = Node2D.new()
var _locals: Array[Local] = []
var _time: float = 0.0
var _chunks: int = -1


## `day` as LocalText.day_number() gives it.
func _init(stage: StageSetup, generation: int, world_seed: int, day: int = 0) -> void:
	_arena = ArenaBook.find(stage.arena)
	_seed = world_seed
	_sky = ArenaSky.over(_arena, load("res://data/round.tres") as RoundData, world_seed, 0, day)
	_wildlife = Wildlife.new(stage, generation, load("res://data/round.tres") as RoundData, _rng)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_camera.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	add_child(_world)
	add_child(_folk)
	add_child(_camera)
	_folk.draw.connect(_draw_folk)


func _ready() -> void:
	_world.begin(_seed, _arena, _sky)
	_process(0.0)


func _view() -> Rect2:
	return Rect2((_START - size * 0.5 + Vector2(_GLIDE * _time, 0)).round(), size)


func _process(delta: float) -> void:
	if size.x < 1.0:
		return
	_time += delta
	var view: Rect2 = _view()
	_camera.position = view.position
	for i: int in _CHUNKS:
		_world.keep_around(view)
	if _locals.is_empty() and _world.chunk_count() == _chunks: # everything is there
		for i: int in ceili(view.get_area() / _EACH):
			_locals.append(Local.new())
			_settle(_locals[i], view.grow(16.0))
	_chunks = _world.chunk_count()
	for local: Local in _locals:
		_walk(local, view, delta)
	_locals.sort_custom(func(a: Local, b: Local) -> bool: return a.at.y < b.at.y)
	_folk.queue_redraw()


## Somebody who comes from the ground there, on a place where it can stand.
func _settle(local: Local, area: Rect2) -> void:
	for tries: int in 12:
		local.at = area.position + Vector2(_rng.randf(), _rng.randf()) * area.size
		local.species = _wildlife.somebody(_world.spawn_types(local.at), _rng.randi_range(4, 42))
		if not _world.is_blocked(local.at, local.species.blocked_by | WorldGenerator.SOLID):
			break
	local.until = 0.0


func _walk(local: Local, view: Rect2, delta: float) -> void:
	if not view.grow(_OUTSIDE).has_point(local.at):
		_settle(local, Rect2(view.end.x + 12.0, view.position.y, _OUTSIDE - 16.0, view.size.y))
	local.until -= delta
	if local.until <= 0.0:
		local.until = _rng.randf_range(0.7, 2.6)
		local.look = _rng.randi_range(0, 3)
		local.pace = 0.0 if _rng.randf() < 0.3 else _rng.randf_range(14.0, 30.0)
		local.way = [Vector2.DOWN, Vector2.UP, Vector2.LEFT, Vector2.RIGHT][local.look]
	if local.pace > 0.0:
		var to: Vector2 = _world.slide(local.at, local.way * local.pace * delta, _HALF, local.species.blocked_by | WorldGenerator.SOLID)
		if to == local.at:
			local.until = 0.0
		local.at = to


func _draw_folk() -> void:
	for local: Local in _locals:
		var second: bool = fmod(_time * (2.0 + local.pace * 0.2) + local.at.y, 2.0) >= 1.0
		Herd.paint(_folk, local.species.number, local.look, second, local.at + Vector2(0, 4), Color.WHITE, local.species.shiny)
