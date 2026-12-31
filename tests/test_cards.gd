extends TestCase
## Which cards a level-up brings.

const _BERRY: StatUpgrade.Stat = StatUpgrade.Stat.HEAL

var _data: RoundData = load("res://data/round.tres")


func test_three_different_cards_for_everybody() -> void:
	for number: int in range(1, 1026, 9):
		for level: int in [6, 20, 52]:
			var at: CardDeck.Situation = _situation(number, level)
			var hand: Array[Card] = _draw(at, number + level)
			equal(hand.size(), 3, "%s at level %d gets three cards" % [at.sheet.record.title, level])
			var titles: Dictionary[String, bool] = {}
			for card: Card in hand:
				titles[card.title()] = true
				check(card.text() != "" and card.icon() != null and card.tag() != "", "%s has everything on it" % card.title())
				check(card.item == null or card.item.stat != _BERRY, "nobody needs a berry with full health")
			equal(titles.size(), 3, "no card twice")


func test_the_first_hand_brings_a_new_attack() -> void:
	for number: int in [1, 4, 7, 10, 129, 132]:
		for luck: int in 40:
			var hand: Array[Card] = _draw(_situation(number, 6), luck)
			check(hand.any(func(card: Card) -> bool: return card.kind == Card.Kind.NEW_ATTACK), "%d, luck %d" % [number, luck])


func test_the_sorts_differ() -> void:
	var at: CardDeck.Situation = _situation(4, 12)
	at.waiting = [25, 133]
	at.sheet.add(_item("Protein"))
	var mixed: int = 0
	for luck: int in 200:
		var kinds: Dictionary[int, bool] = {}
		for card: Card in _draw(at, luck):
			kinds[card.kind] = true
		mixed += 1 if kinds.size() >= 2 else 0
	check(mixed >= 190, "%d of 200 hands are mixed" % mixed)


func test_a_fifth_attack_is_better_than_the_weakest() -> void:
	var at: CardDeck.Situation = _situation(6, 40)
	at.slots.clear()
	for key: String in ["scratch", "ember", "flamethrower", "dragon_claw"]:
		at.slots.append(AttackSlot.new(AttackBook.for_move(SpeciesBook.move(key))))
	at.slots[0].level = 3
	var seen: int = 0
	for luck: int in 150:
		for card: Card in _draw(at, luck):
			if card.kind == Card.Kind.NEW_ATTACK:
				seen += 1
				card.slots = at.slots
				equal([card.level, card.tag(), card.detail()], [1, "NEU", "Ersetzt eine Attacke"], "it begins at the first rank, and the card says what it costs")
				check(CardDeck.worth(card.attack, at.sheet) > CardDeck.worth(at.slots[0].attack, at.sheet), card.title() + " is better")
	check(seen > 20, "%d new attacks in 150 hands" % seen)


func test_there_are_five_places_for_items() -> void:
	var at: CardDeck.Situation = _situation(4, 12)
	for title: String in ["Protein", "Eisen", "Carbon", "Überreste", "KP-Plus"]:
		at.sheet.add(_item(title))
	for luck: int in 100:
		for card: Card in _draw(at, luck):
			check(card.item == null or at.sheet.level_of(card.item) > 0, card.title() + " has a place already")


func test_only_what_is_of_use() -> void:
	var at: CardDeck.Situation = _situation(4, 12) # Kratzer or Glut
	at.slots = [AttackSlot.new(AttackBook.for_move(SpeciesBook.move("ember")))]
	var offered: Dictionary[String, bool] = {}
	for luck: int in 600:
		for card: Card in _draw(at, luck):
			if card.item:
				offered[card.item.title] = true
	check(offered.has("Holzkohle"), "Glut gets stronger with Holzkohle")
	check(not offered.has("Zauberwasser"), "nobody here uses water")
	check(offered.has("Schlauglas") and not offered.has("Muskelband"), "Glut is a special attack")
	check(not offered.has("Evolith"), "not without another stage")
	at.sheet.is_young = true
	var found: bool = false
	for luck: int in 400:
		found = found or _draw(at, luck).any(func(card: Card) -> bool: return card.title() == "Evolith")
	check(found, "but with one")


func test_a_berry_when_there_is_little_health() -> void:
	var at: CardDeck.Situation = _situation(4, 12)
	at.health = 0.35
	for luck: int in 40:
		equal(_draw(at, luck).filter(func(card: Card) -> bool: return card.item != null and card.item.stat == _BERRY).size(), 1, "one berry")
	at.health = 0.6
	for luck: int in 40:
		check(not _draw(at, luck).any(func(card: Card) -> bool: return card.item != null and card.item.stat == _BERRY), "no berry")


func test_helpers_come_from_the_collection() -> void:
	var at: CardDeck.Situation = _situation(4, 12)
	at.waiting = [25, 7, 133]
	var seen: Dictionary[String, int] = {}
	for luck: int in 300:
		for card: Card in _draw(at, luck):
			if card.kind == Card.Kind.NEW_HELPER:
				seen[card.title()] = seen.get(card.title(), 0) + 1
	equal(seen.size(), 3, "all three can come")
	check(seen["Pikachu"] > seen["Evoli"], "who is new comes first")
	for number: int in [25, 7, 133]:
		at.helpers.append(AttackSlot.new(AttackBook.for_helper(SpeciesBook.record(number)), SpeciesData.of(number)))
	at.waiting = [16]
	var stronger: int = 0
	for luck: int in 200:
		for card: Card in _draw(at, luck):
			check(card.kind != Card.Kind.NEW_HELPER, "three are enough")
			stronger += 1 if card.kind == Card.Kind.STRONGER_HELPER else 0
	check(stronger > 10, "%d stronger helpers" % stronger)


func test_when_there_is_nothing_left() -> void:
	var at: CardDeck.Situation = _situation(10, 12)
	at.slots.clear()
	var known: Array[AttackData] = AttackBook.learnable(at.sheet.record, 12)
	for i: int in 4: # fused ones cannot be fused again
		var slot: AttackSlot = AttackSlot.new(AttackBook.fuse(known[i % known.size()], known[(i + 1) % known.size()]))
		slot.level = 5
		at.slots.append(slot)
	for title: String in ["Protein", "Eisen", "Carbon", "Magnet", "KP-Plus"]:
		for i: int in _item(title).most_levels:
			at.sheet.add(_item(title))
	equal(_draw(at, 1).size(), 0, "no card at all with full health")
	at.health = 0.9
	equal(_draw(at, 1).size(), 1, "a berry otherwise")


func test_each_fused_attack_is_there_only_once() -> void:
	var at: CardDeck.Situation = _situation(1, 40)
	at.slots.clear()
	for move: String in ["razor_leaf", "energy_ball", "ember"]:
		at.slots.append(_complete(AttackBook.for_move(SpeciesBook.move(move))))
	equal(_fused(at), ["Urwald", "Waldbrand"], "one card for each name, although fire goes with both")
	at.slots.append(_complete(AttackBook.fuse(AttackBook.for_move(SpeciesBook.move("vine_whip")), AttackBook.for_move(SpeciesBook.move("solar_beam")))))
	equal(_fused(at), ["Waldbrand"], "and none that is known already")


func test_a_card_for_fusing_tells_what_becomes_one() -> void:
	var both: Array[AttackSlot] = []
	for move: String in ["razor_leaf", "energy_ball"]:
		both.append(_complete(AttackBook.for_move(SpeciesBook.move(move))))
	var card: Card = Card.for_fusion(both[0], both[1])
	for slot: AttackSlot in both:
		check(slot.attack.title in card.text(), "%s: %s" % [slot.attack.title, card.text()])


func _complete(attack: AttackData) -> AttackSlot:
	var slot: AttackSlot = AttackSlot.new(attack)
	slot.level = attack.levels.size()
	return slot


## The names on all cards for fusing that can come.
func _fused(at: CardDeck.Situation) -> Array[String]:
	var titles: Array[String] = []
	for luck: int in 200:
		for card: Card in _draw(at, luck):
			if card.kind == Card.Kind.FUSION and not card.title() in titles:
				titles.append(card.title())
			if card.kind == Card.Kind.FUSION:
				equal(_draw(at, luck).filter(func(other: Card) -> bool: return other.title() == card.title() and other.kind == Card.Kind.FUSION).size(), 1, "once in a hand")
	titles.sort()
	return titles


func _situation(number: int, level: int) -> CardDeck.Situation:
	var at: CardDeck.Situation = CardDeck.Situation.new(_data, StatSheet.new(SpeciesData.leader(number), level))
	at.slots.append(AttackSlot.new(AttackBook.first_for(at.sheet.record)))
	return at


func _draw(at: CardDeck.Situation, luck: int) -> Array[Card]:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = luck
	return CardDeck.draw(at, rng)


func _item(title: String) -> StatUpgrade:
	for item: StatUpgrade in _data.upgrades:
		if item.title == title:
			return item
	check(false, "there is no " + title)
	return null
