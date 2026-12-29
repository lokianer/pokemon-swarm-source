extends TestCase
## The values of the leader and what a hit does.

const FIRE: PokeType.Kind = PokeType.Kind.FIRE
const NORMAL: PokeType.Kind = PokeType.Kind.NORMAL
const WATER: PokeType.Kind = PokeType.Kind.WATER
const BUG: PokeType.Kind = PokeType.Kind.BUG
const PHYSICAL: MoveRecord.Category = MoveRecord.Category.PHYSICAL
const SPECIAL: MoveRecord.Category = MoveRecord.Category.SPECIAL
## Levels at which all kinds are compared.
const LEVELS: Array[int] = [14, 25, 40]


func test_damage() -> void:
	equal(DamageRules.hit(10.0, NORMAL, 50.0, [FIRE], 50.0, [NORMAL]).amount, 10, "power counts fully with equal values")
	equal(DamageRules.hit(10.0, FIRE, 50.0, [FIRE], 50.0, [NORMAL]).amount, 15, "own type")
	equal(DamageRules.hit(10.0, NORMAL, 100.0, [FIRE], 50.0, [NORMAL]).amount, 20, "twice the attack")
	equal(DamageRules.hit(10.0, NORMAL, 50.0, [FIRE], 100.0, [NORMAL]).amount, 5, "twice the defense")
	equal(DamageRules.hit(0.1, NORMAL, 1.0, [FIRE], 500.0, [NORMAL]).amount, 1, "never less than one")


## Softer than in the games: the wrong type is a nuisance, not a wall (docs/design.md, section 4).
func test_types_count_less_than_in_the_games() -> void:
	var expected: Dictionary[float, float] = {4.0: 2.25, 2.0: 1.5, 1.0: 1.0, 0.5: 0.7, 0.25: 0.49, 0.0: 0.35}
	for effectiveness: float in expected:
		near(DamageRules.factor(effectiveness), expected[effectiveness], "factor for %s" % effectiveness)
	var hit: DamageRules.Hit = DamageRules.hit(100.0, FIRE, 50.0, [NORMAL], 50.0, [BUG, PokeType.Kind.STEEL])
	equal([hit.amount, hit.effectiveness], [225, 4.0], "fire on bug and steel, the display still says how it is in the games")
	equal(DamageRules.hit(100.0, NORMAL, 50.0, [FIRE], 50.0, [PokeType.Kind.GHOST]).amount, 35, "nobody is safe from an attack")


func test_values_of_anybody() -> void:
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var sheet: StatSheet = StatSheet.of(record, 5)
		var balance: float = AttackBook.balance_of(record)
		near(sheet.attack(PHYSICAL), (50.0 + record.attack * 0.5) * balance, "attack of " + record.title)
		near(sheet.attack(SPECIAL), (50.0 + record.special_attack * 0.5) * balance, "special attack of " + record.title)
		near(sheet.defense(PHYSICAL), 50.0 + record.defense * 0.5, "defense of " + record.title)
		near(sheet.defense(SPECIAL), 50.0 + record.special_defense * 0.5, "special defense of " + record.title)
		check(sheet.max_hp() >= 25 and sheet.max_hp() <= 120, "health of %s: %d" % [record.title, sheet.max_hp()])


func test_values_grow_with_the_level_and_items() -> void:
	var sheet: StatSheet = StatSheet.of(SpeciesBook.record(4), 5)
	var attack: float = sheet.attack()
	var defense: float = sheet.defense()
	var health: int = sheet.max_hp()
	check(sheet.attack(SPECIAL) > attack, "Glumanda is better at special attacks")
	var protein: StatUpgrade = load("res://data/items/protein.tres")
	sheet.add(protein)
	sheet.add(protein)
	equal(sheet.level_of(protein), 2, "items add up")
	near(sheet.attack(), attack * (1.0 + 2.0 * protein.amount), "attack with two items")
	near(sheet.defense(), defense, "defense stays")
	sheet.level = 15
	near(sheet.defense(), defense * 1.2, "ten levels make twenty percent")
	check(sheet.max_hp() > health * 1.3, "more health with the level: %d after %d" % [sheet.max_hp(), health])
	near(sheet.haste(), 1.0, "no haste without an item")


## A card or a level must never lead to somebody weaker. What the values themselves say is the business of the games.
func test_evolving_is_worth_it() -> void:
	var weaker: PackedStringArray = []
	var gains: PackedFloat32Array = []
	for number: int in range(1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		for evolution: EvolutionRecord in record.evolutions:
			var into: SpeciesRecord = SpeciesBook.record(evolution.into)
			var gain: float = _best(into) / _best(record)
			gains.append(gain)
			if gain < 0.999:
				weaker.append("%s to %s %.2f" % [record.title, into.title, gain])
	gains.sort()
	check(gains[gains.size() >> 1] > 1.1, "usual gain")
	check(gains[0] > 0.999, "weaker after evolving: " + ", ".join(weaker))


## The four best attacks of everybody at the same level: nobody may be hopeless, nobody unbeatable.
func test_all_kinds_are_close_together() -> void:
	for level: int in LEVELS:
		var least: float = INF
		var most: float = 0.0
		for number: int in range(1, SpeciesBook.count() + 1):
			var might: float = AttackBook.might_at(SpeciesBook.record(number), level) * AttackBook.balance_of(SpeciesBook.record(number))
			least = minf(least, might)
			most = maxf(most, might)
		check(most / least < 2.7, "spread at level %d: %.2f" % [level, most / least])


func _best(record: SpeciesRecord) -> float:
	var sheet: StatSheet = StatSheet.of(record, 5)
	return maxf(sheet.attack(PHYSICAL), sheet.attack(SPECIAL))
