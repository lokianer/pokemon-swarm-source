class_name RivalVisit
extends TeamVisit
## The rival comes once in every few stages with a team that is as high as the own one and as large, with one more
## for each time it was beaten. Whoever beats all of it gets a chest. The first of the families is its partner.

## How often it was beaten, in all rounds.
var wins: int = 0

var _data: RoundData


## World and stage alone decide whether the rival comes and when. The partner is somebody whose type is strong against the leader.
func plan(data: RoundData, world_seed: int, stage: int, home: StageSetup, generation: int, leader: Array[PokeType.Kind], is_allowed: bool) -> void:
	_data = data
	stop()
	families.clear()
	_begins = INF
	if not is_allowed or posmod(hash([world_seed, "rival"]) + stage, data.rival_every) != 0:
		return
	var luck: RandomNumberGenerator = Luck.in_stage(world_seed, stage, "rival")
	_begins = luck.randf_range(data.rival_from, data.rival_until)
	var known: Array[int] = RivalBook.partners(generation)
	var strong: Array[int] = known.filter(func(number: int) -> bool: return PokeType.effectiveness(SpeciesBook.record(number).types[0], leader) > 1.0)
	var pool: Array[int] = known if strong.is_empty() else strong
	families.append(pool[luck.randi() % pool.size()])
	for i: int in data.rival_team - 1:
		families.append(home.family_on(luck.randi_range(0, PokeType.Kind.size() - 1) as PokeType.Kind, luck))


func _people() -> Array[SpeciesData]:
	return [SpeciesData.person("rival", "Rival")]


func _wanted(count: int) -> int:
	return count + wins


func _health() -> float:
	return _data.rival_health


func _touch() -> float:
	return _data.rival_touch


func _stay() -> float:
	return _data.rival_time


func _greeting() -> String:
	return Say.text("Dein Rivale fordert dich heraus!")


func _farewell() -> String:
	return Say.text("Dein Rivale geht.")


func _win() -> void:
	wins += 1
	if RivalBook.brings_egg(wins):
		told.emit(Say.text("Rivale besiegt! Du bekommst ein Ei."))
	else:
		told.emit(Say.text("Rivale besiegt! Siege bis zum Ei: %d") % (RivalBook.WINS_FOR_EGG - wins % RivalBook.WINS_FOR_EGG))
