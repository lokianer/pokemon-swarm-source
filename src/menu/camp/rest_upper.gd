class_name RestUpper
extends PosterUpper
## A rest after a boss: the leader and its friends at the fire by the lake. It grows calmer the longer one stays.

var _camp: Camp
var _guests: Array[int]
var _profile: Profile


## `guests`: see Camp.guests(). The camp is a living picture that the page keeps.
func _init(words: Poster, camp: Camp, guests: Array[int], profile: Profile) -> void:
	words.hero = null # it sits at the fire, and nobody else runs through the camp
	words.flock = PackedInt32Array()
	words.living = camp
	super(words)
	_camp = camp
	_guests = guests
	_profile = profile


## Of the fire.
func _feet() -> Vector2:
	if is_wide():
		return Vector2(roundf(size.x * 0.52), size.y - 42.0)
	return Vector2(90.0, size.y - 14.0) if is_small() else Vector2(86.0, size.y - 40.0)


func set_up() -> void:
	super()
	_camp.gather(_guests, _profile, _feet())
