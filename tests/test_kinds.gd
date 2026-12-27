extends TestCase
## The values that every kind of Pokémon has in a round: one formula for all of them.

const WALK: SpeciesData.Way = SpeciesData.Way.WALK
const SWIM: SpeciesData.Way = SpeciesData.Way.SWIM
const FLY: SpeciesData.Way = SpeciesData.Way.FLY
const PASS: SpeciesData.Way = SpeciesData.Way.PASS


func test_everybody_can_be_an_enemy() -> void:
	var slowest_leader: float = INF
	for number: int in range(1, SpeciesBook.count() + 1):
		slowest_leader = minf(slowest_leader, SpeciesData.leader(number).speed)
	for number: int in range(1, SpeciesBook.count() + 1):
		var kind: SpeciesData = SpeciesData.of(number)
		var title: String = kind.title
		equal(kind.number, number, "number")
		check(kind.max_hp >= 2.0 and kind.max_hp <= 60.0, "%s has %.1f health" % [title, kind.max_hp])
		check(kind.speed >= 25.0 and kind.speed < slowest_leader + 8.0, "%s walks %.0f pixels per second" % [title, kind.speed])
		check(kind.radius >= 5.0 and kind.radius <= 18.0, "%s has a radius of %.1f" % [title, kind.radius])
		check(kind.experience >= 1 and kind.experience <= 8, "%s leaves %d points" % [title, kind.experience])
		check(kind.attack > 50.0 and kind.defense > 50.0 and kind.special_defense > 50.0, title + " has attack and defense")
		check(kind.touch_type in kind.types, title + " touches with a type of its own")


func test_nobody_is_like_the_other() -> void:
	var rattfratz: SpeciesData = SpeciesData.of(19)
	var kleinstein: SpeciesData = SpeciesData.of(74)
	check(rattfratz.speed > kleinstein.speed * 1.3, "Rattfratz (%.0f) is much quicker than Kleinstein (%.0f)" % [rattfratz.speed, kleinstein.speed])
	check(kleinstein.max_hp * kleinstein.defense > rattfratz.max_hp * rattfratz.defense * 1.5, "Kleinstein is much tougher")
	check(SpeciesData.of(113).max_hp > 3.0 * SpeciesData.of(50).max_hp, "Chaneira has far more health than Digda")
	check(SpeciesData.of(6).experience > SpeciesData.of(4).experience, "Glurak is worth more than Glumanda")
	check(SpeciesData.of(321).radius > SpeciesData.of(10).radius * 1.5, "Wailord is larger than Raupy")


func test_the_same_kind_is_made_once() -> void:
	check(SpeciesData.of(10) == SpeciesData.of(10), "enemies of one kind share their values")
	check(SpeciesData.of(10) != SpeciesData.leader(10), "a leader has others")
	check(SpeciesData.of(10, true) != SpeciesData.of(10) and SpeciesData.of(10, true).shiny, "a shiny one has another picture")
	check(SpeciesData.of(10, true).sheet != SpeciesData.of(10).sheet, "really another picture")
	equal(SpeciesData.of(10, true).max_hp, SpeciesData.of(10).max_hp, "but it is not stronger")


func test_the_types_say_how_it_moves() -> void:
	var expected: Dictionary[int, SpeciesData.Way] = {10: WALK, 60: SWIM, 16: FLY, 92: PASS, 130: FLY, 74: WALK, 41: FLY, 7: SWIM}
	for number: int in expected:
		equal(SpeciesData.of(number).way, expected[number], "way of " + SpeciesData.of(number).title)
	equal(SpeciesData.of(10).blocked_by, WorldGenerator.SOLID | WorldGenerator.WET, "Raupy goes around trees and water")
	equal(SpeciesData.of(60).blocked_by, WorldGenerator.SOLID, "Quapsel swims")
	equal(SpeciesData.of(16).blocked_by, 0, "Taubsi flies over everything")
	equal(SpeciesData.of(92).blocked_by, 0, "Nebulak goes through everything")
	check(SpeciesData.of(16).height > 0.0 and SpeciesData.of(10).height == 0.0, "only who flies is above the ground")


func test_everybody_can_lead() -> void:
	var weakest: float = INF
	var strongest: float = 0.0
	for number: int in range(1, SpeciesBook.count() + 1):
		var kind: SpeciesData = SpeciesData.leader(number)
		check(kind.speed >= 62.0 and kind.speed <= 92.0, "%s walks %.0f pixels per second" % [kind.title, kind.speed])
		check(kind.radius >= 5.0 and kind.radius <= 8.0, "%s is not hit much more easily because it is large: %.1f" % [kind.title, kind.radius])
		check(kind.max_hp >= 25.0, "%s has %.0f health" % [kind.title, kind.max_hp])
		weakest = minf(weakest, kind.attack)
		strongest = maxf(strongest, kind.attack)
	check(strongest <= weakest * 3.0, "nobody is out of reach: attack from %.0f to %.0f" % [weakest, strongest])


## Any of them has to look right as a boss: clearly larger than the others, but not larger than the screen.
func test_everybody_can_be_a_boss() -> void:
	for number: int in range(1, SpeciesBook.count() + 1):
		var kind: SpeciesData = SpeciesData.boss(number)
		var tall: int = kind.record().body.size.y * kind.picture_scale
		var wide: int = kind.record().body.size.x * kind.picture_scale
		check(maxi(tall, wide) >= 32 and tall <= 96 and wide <= 100, "%s is %d x %d pixels as a boss" % [kind.title, wide, tall])
		check(kind.radius >= 10.0 and kind.radius <= 26.0, "%s has a radius of %.1f as a boss" % [kind.title, kind.radius])
