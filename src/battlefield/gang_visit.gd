class_name GangVisit
extends TeamVisit
## Two grunts of a gang come once in some stages with Pokémon that only this gang has. Later in a journey its head comes instead
## of them now and then.

const _FULLY: int = 100 # everybody has reached the last stage at this level

var gang: Gang
## The head itself is there.
var has_head: bool = false

var _wants: int = 0
var _data: RoundData


## World and stage alone decide whether somebody comes, when, who of these gangs it is and with whom.
func plan(data: RoundData, world_seed: int, stage: int, gangs: Array[Gang], is_allowed: bool) -> void:
	_data = data
	stop()
	families.clear()
	_begins = INF
	var luck: RandomNumberGenerator = Luck.in_stage(world_seed, stage, "rocket")
	if not is_allowed or gangs.is_empty() or luck.randf() >= data.gang_chance:
		return
	gang = gangs[luck.randi() % gangs.size()]
	_begins = luck.randf_range(data.gang_from, data.gang_until)
	has_head = stage >= data.gang_head_from and luck.randf() < data.gang_head_chance
	_wants = mini(data.gang_team + floori(stage / 2.0), data.gang_most)
	var pool: Array[int] = (gang.head_families if has_head else gang.families).duplicate()
	while families.size() < _wants and not pool.is_empty():
		families.append(pool.pop_at(luck.randi() % pool.size()) as int)


## Who is there now, for all to read.
func title() -> String:
	return gang.head_title() if has_head else gang.title()


func _people() -> Array[SpeciesData]:
	if has_head:
		return [SpeciesData.person(gang.head, title())]
	var found: Array[SpeciesData] = []
	for picture: String in gang.grunts:
		found.append(SpeciesData.person(picture, title()))
	return found


func _wanted(_count: int) -> int:
	return _wants


## The head has nobody who could still evolve.
func _grown_at(level: int) -> int:
	return _FULLY if has_head else level


func _health() -> float:
	return _data.gang_head_health if has_head else _data.gang_health


func _touch() -> float:
	return _data.gang_touch


func _stay() -> float:
	return _data.gang_time


func _greeting() -> String:
	return Say.text("%s greift an!") % title()


func _farewell() -> String:
	return Say.text("%s haut ab.") % title()


func _win() -> void:
	told.emit(Say.text("%s besiegt!") % title())
