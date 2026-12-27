extends TestCase

const FIRE: PokeType.Kind = PokeType.Kind.FIRE
const NORMAL: PokeType.Kind = PokeType.Kind.NORMAL
const WATER: PokeType.Kind = PokeType.Kind.WATER
const BUG: PokeType.Kind = PokeType.Kind.BUG

var _round: RoundData = load("res://data/round.tres")


func test_type_table() -> void:
	equal(PokeType.effectiveness(FIRE, [BUG]), 2.0, "fire on bug")
	equal(PokeType.effectiveness(FIRE, [WATER]), 0.5, "fire on water")
	equal(PokeType.effectiveness(WATER, [FIRE]), 2.0, "water on fire")
	equal(PokeType.effectiveness(NORMAL, [BUG]), 1.0, "normal on bug")
	equal(PokeType.effectiveness(BUG, [FIRE]), 0.5, "bug on fire")
	equal(PokeType.effectiveness(FIRE, [BUG, WATER]), 1.0, "two types are multiplied")
	equal(PokeType.effectiveness(NORMAL, [PokeType.Kind.GHOST, BUG]), 0.0, "normal does nothing to a ghost")
	equal(PokeType.effectiveness(PokeType.Kind.ICE, [PokeType.Kind.DRAGON, PokeType.Kind.FLYING]), 4.0, "ice on Dragoran")
	equal(PokeType.effectiveness(PokeType.Kind.GHOST, [PokeType.Kind.STEEL]), 1.0, "newest rules: ghost on steel")


func test_all_types() -> void:
	equal(PokeType.Kind.size(), 18, "number of types")
	var count: Dictionary[float, int] = {}
	for attack: PokeType.Kind in PokeType.Kind.values():
		check(PokeType.TITLES.has(attack) and PokeType.COLORS.has(attack), "name and colour of type %d" % attack)
		for defender: PokeType.Kind in PokeType.Kind.values():
			var factor: float = PokeType.effectiveness(attack, [defender])
			count[factor] = count.get(factor, 0) + 1
	equal(count, {1.0: 204, 0.5: 61, 0.0: 8, 2.0: 51} as Dictionary[float, int], "how often each factor is in the table")


func test_round_data() -> void:
	for item: StatUpgrade in _round.upgrades:
		check(item.icon != null and item.title != "" and item.text != "" and item.amount > 0.0, item.title + " is complete")
	equal(_round.card_weights.size(), CardDeck.Sort.size(), "a weight for every sort of card")
	equal(_round.waves.size(), 6, "waves of a stage")
