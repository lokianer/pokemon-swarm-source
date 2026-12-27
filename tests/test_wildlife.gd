extends TestCase
## Who appears: the ground decides the type, the type the family, the wild level its stage.

const WATER: PokeType.Kind = PokeType.Kind.WATER
const BUG: PokeType.Kind = PokeType.Kind.BUG

var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _wildlife(stage: StageSetup, generation: int = 1) -> Wildlife:
	_rng.seed = 3
	return Wildlife.new(stage, generation, load("res://data/round.tres") as RoundData, _rng)


func test_the_ground_decides_the_type() -> void:
	var wildlife: Wildlife = _wildlife(Setups.stage_of(7))
	var count: Dictionary[bool, int] = {true: 0, false: 0}
	for i: int in 300:
		var kind: SpeciesData = wildlife.somebody({WATER: 3.0, BUG: 1.0}, 5)
		var first: SpeciesRecord = kind.record().first_stage(1)
		check(first.number in wildlife.stage.families[WATER] or first.number in wildlife.stage.families[BUG], kind.title + " lives on this ground")
		count[first.number in wildlife.stage.families[WATER]] += 1
	check(count[true] > 180 and count[true] < 270, "three of four come out of the water: %d of 300" % count[true])


func test_only_the_families_of_the_stage_come() -> void:
	var stage: StageSetup = Setups.stage_of(7)
	stage.families[BUG] = [10, 13]
	var seen: Dictionary[int, bool] = {}
	var wildlife: Wildlife = _wildlife(stage)
	for i: int in 200:
		seen[wildlife.somebody({BUG: 1.0}, 3).number] = true
	equal(seen.keys().size(), 2, "two families, both small: %s" % [seen.keys()])
	check(seen.has(10) and seen.has(13), "Raupy and Hornliu")


func test_they_grow_with_the_wild_level() -> void:
	var wildlife: Wildlife = _wildlife(Setups.stage_of(7))
	equal(wildlife.grown(10, 3), 10, "Raupy")
	equal(wildlife.grown(10, 7), 11, "Safcon from level 7")
	equal(wildlife.grown(10, 40), 12, "Smettbo from level 10")
	equal(wildlife.grown(147, 29), 147, "Dratini")
	equal(wildlife.grown(147, 54), 148, "Dragonir")
	equal(wildlife.grown(147, 55), 149, "Dragoran")
	equal(wildlife.grown(37, 27), 37, "Vulpix needs a stone")
	equal(wildlife.grown(37, 28), 38, "so Vulnona comes at 28")
	equal(wildlife.grown(63, 35), 64, "Kadabra has to be traded")
	equal(wildlife.grown(63, 36), 65, "so Simsala comes at 36")
	equal(wildlife.grown(131, 90), 131, "Lapras stays Lapras")


func test_nobody_from_a_later_generation() -> void:
	var wildlife: Wildlife = _wildlife(Setups.stage_of(7))
	equal(wildlife.grown(41, 90), 42, "Golbat stays Golbat while only generation 1 is open")
	check(_wildlife(Setups.stage_of(7), 2).grown(41, 90) == 169, "with generation 2 it becomes Iksbat")
	var seen: Dictionary[int, bool] = {}
	for i: int in 200:
		var evolved: int = wildlife.grown(133, 40)
		check(SpeciesBook.since(evolved) == 1, "Evoli becomes %d" % evolved)
		seen[evolved] = true
	equal(seen.size(), 3, "Evoli becomes each of its three")


## A profile that is not filled yet, or a type nobody has, must not stop a round.
func test_an_empty_stage_still_has_somebody() -> void:
	var wildlife: Wildlife = _wildlife(StageSetup.new())
	for type: PokeType.Kind in PokeType.Kind.values():
		var kind: SpeciesData = wildlife.somebody({type: 1.0}, 5)
		check(SpeciesBook.since(kind.number) == 1, "somebody lives on %s: %s" % [PokeType.title(type), kind.title])
	var boss: int = wildlife.boss()
	check(SpeciesBook.record(boss).total() >= 470 and SpeciesBook.since(boss) == 1, "a strong boss: %s" % SpeciesBook.record(boss).title)


func test_a_shiny_one_can_take_more() -> void:
	var wildlife: Wildlife = _wildlife(Setups.stage_of(7))
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.level = 12
	order.strength = 3.0
	order.touch = 0.07
	equal(wildlife.order_for(SpeciesData.of(16), order), order, "nothing changes for the others")
	var tough: WaveDirector.Order = wildlife.order_for(SpeciesData.of(16, true), order)
	equal([tough.level, tough.strength, tough.touch, order.strength], [12, 30.0, 0.07, 3.0], "ten times the health, and only for this one")


func test_a_hunt_makes_them_shine() -> void:
	var wildlife: Wildlife = _wildlife(Setups.stage_of(7))
	var family: int = wildlife.somebody({BUG: 1.0}, 3).number
	family = SpeciesBook.record(family).first_stage(9).number
	var before: int = wildlife.shiny_every(family)
	wildlife.note_beaten(family, 400)
	equal(wildlife.shiny_every(family), roundi(before / 2.0), "twice as likely after four hundred")
	for number: int in SpeciesBook.numbers_up_to(9):
		wildlife.note_beaten(number, 9200)
	var shiny: int = 0
	for i: int in 20000:
		shiny += 1 if wildlife.somebody({BUG: 1.0}, 3).shiny else 0
	check(shiny > 20, "%d of 20000 are shiny" % shiny)
