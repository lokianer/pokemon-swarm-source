class_name Treasures
extends RefCounted
## The balls of a stage. They lie around the place where it began, the first ones close by and the others farther away. World, stage
## and number alone decide where. All of them are on the map from the beginning, see MiniMap.

const _EARLY: float = 40.0 # pixels outside of the view
const _TURN: float = 2.39996 # from one to the next, so that they lie in all directions

## Where balls are that nobody has come close to yet.
var hidden: Array[Vector2] = []
## So many more than usual in each arena.
var more: int = 0:
	set(next):
		if is_allowed:
			for i: int in next - more:
				_hide()
		more = next
var is_allowed: bool = false

var _data: RoundData
var _seed: int = 0
var _stage: int = 0
var _around: Vector2
var _made: int = 0
var _is_on_land: bool = false # no lake covers one of them


func begin(data: RoundData, world_seed: int, stage: int, allowed: bool, around: Vector2) -> void:
	_data = data
	_seed = world_seed
	_stage = stage
	_around = around
	_made = 0
	hidden = []
	is_allowed = allowed
	for i: int in data.treasures + more if is_allowed else 0:
		_hide()


## Puts there what comes into view now.
func step(view: Rect2, world: World, pickups: Pickups) -> void:
	if not _is_on_land:
		_is_on_land = true
		for i: int in hidden.size():
			hidden[i] = world.shore_near(hidden[i]).round()
	var area: Rect2 = view.grow(_EARLY)
	for i: int in range(hidden.size() - 1, -1, -1):
		if area.has_point(hidden[i]):
			pickups.leave(world.free_near(hidden[i], WorldGenerator.SOLID | WorldGenerator.WET), Pickups.Kind.BALL, 0)
			hidden.remove_at(i)


func to_table() -> Dictionary:
	return {"hidden": hidden.map(func(at: Vector2) -> Array: return [at.x, at.y]), "made": _made, "around": [_around.x, _around.y]}


## A round from before the map keeps the balls of a new stage.
func restore(data: Dictionary) -> void:
	if not data.has("hidden"):
		return
	_is_on_land = false
	hidden = []
	for one: Variant in SaveFile.take_list(data, "hidden"):
		var pair: Array = one if one is Array else []
		if pair.size() == 2 and pair.all(RoundMemory.is_number):
			hidden.append(RoundMemory.place(pair))
	_made = SaveFile.take_int(data, "made")
	var middle: Array = SaveFile.take_list(data, "around")
	if middle.size() == 2 and middle.all(RoundMemory.is_number):
		_around = RoundMemory.place(middle)


func _hide() -> void:
	_is_on_land = false
	var luck: RandomNumberGenerator = RandomNumberGenerator.new()
	luck.seed = hash([_seed, _stage, "balls"])
	var first: float = luck.randf() * TAU
	luck.seed = hash([_seed, _stage, _made, "ball"])
	var share: float = (_made % _data.treasures + luck.randf()) / _data.treasures
	hidden.append((_around + Vector2.from_angle(first + _made * _TURN + luck.randf_range(-0.4, 0.4)) * lerpf(_data.treasure_near, _data.treasure_far, share)).round())
	_made += 1
