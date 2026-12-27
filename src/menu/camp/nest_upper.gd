class_name NestUpper
extends PosterUpper
## The nest at night. The marked egg stands beside the fire, as large as a tree, and the words are on the usual surface.

var _camp: Camp
var _friends: Array[int]
var _profile: Profile
var _number: int
var _share: float
var _is_ready: bool
var _is_golden: bool


## `number`: whose egg it is, 0 for nobody's. `share`: how much of it is paid. `is_ready`: a mark waits, it can hatch now.
func _init(words: Poster, camp: Camp, friends: Array[int], profile: Profile, number: int, share: float, is_ready: bool = false, is_golden: bool = false) -> void:
	words.living = camp
	super(words)
	_camp = camp
	_friends = friends
	_profile = profile
	_number = number
	_share = share
	_is_ready = is_ready
	_is_golden = is_golden


## Of the nest. Where there is little room, the water is below the picture.
func _feet() -> Vector2:
	if is_wide():
		return Vector2(roundf(size.x * 0.735), size.y - 44.0)
	return Vector2(size.x - 70.0, size.y + 26.0) if is_small() else Vector2(roundf(size.x * 0.64), size.y - 30.0)


func _long() -> float:
	return minf(180.0, size.x - 100.0)


func set_up() -> void:
	super()
	_camp.stay_at_the_nest(_friends, _profile, _feet())
	_camp.show_egg(_number, _share, _is_ready, _is_golden)
