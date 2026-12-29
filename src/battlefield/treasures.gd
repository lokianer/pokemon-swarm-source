class_name Treasures
extends RefCounted
## Balls and chests that lie somewhere in the world. Only those who walk find them. World, stage and place alone decide where they are.

const _EARLY: float = 40.0 # pixels outside of the view
const _DENSER: float = 0.25 # they lie so much closer together for each one more

var left: int = 0
## So many more than usual in each arena.
var more: int = 0:
	set(next):
		if is_allowed:
			left = maxi(0, left + next - more)
		more = next
var is_allowed: bool = false

var _data: RoundData
var _seed: int = 0
var _stage: int = 0
var _seen: Dictionary[Vector2i, bool] = {} # squares whose treasure has been put there


func begin(data: RoundData, world_seed: int, stage: int, allowed: bool) -> void:
	_data = data
	_seed = world_seed
	_stage = stage
	_seen.clear()
	is_allowed = allowed
	left = data.treasures + more if is_allowed else 0


## Puts there what comes into view now.
func step(view: Rect2, world: World, pickups: Pickups) -> void:
	if left <= 0:
		return
	var area: Rect2 = view.grow(_EARLY)
	var first: Vector2i = Vector2i((area.position / _data.treasure_square).floor())
	var last: Vector2i = Vector2i((area.end / _data.treasure_square).floor())
	for y: int in range(first.y, last.y + 1):
		for x: int in range(first.x, last.x + 1):
			var square: Vector2i = Vector2i(x, y)
			if _seen.has(square):
				continue
			var luck: RandomNumberGenerator = RandomNumberGenerator.new()
			luck.seed = hash([_seed, _stage, x, y, "treasure"])
			var at: Vector2 = (Vector2(square) + Vector2(luck.randf(), luck.randf())) * _data.treasure_square
			if luck.randf() >= _data.treasure_chance * (1.0 + _DENSER * more) or not area.has_point(at):
				continue
			_seen[square] = true
			if left > 0 and not world.is_blocked(at, WorldGenerator.SOLID | WorldGenerator.WET):
				left -= 1
				pickups.leave(at, Pickups.Kind.CHEST if luck.randf() < _data.chest_share else Pickups.Kind.BALL, 0)


func to_table() -> Dictionary:
	return {"left": left, "seen": _seen.keys().map(func(square: Vector2i) -> Array: return [square.x, square.y])}


func restore(data: Dictionary) -> void:
	left = clampi(SaveFile.take_int(data, "left"), 0, _data.treasures + more)
	for one: Variant in SaveFile.take_list(data, "seen"):
		var pair: Array = one if one is Array else []
		if pair.size() == 2 and pair.all(RoundMemory.is_number):
			_seen[Vector2i(int(pair[0] as float), int(pair[1] as float))] = true
