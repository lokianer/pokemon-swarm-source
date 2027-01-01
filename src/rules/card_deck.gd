class_name CardDeck
extends RefCounted
## Draws the cards for a level-up: different sorts, nothing twice and nothing that is of no use.

## In the order of RoundData.card_weights.
enum Sort { NEW_ATTACK, STRONGER_ATTACK, NEW_ITEM, STRONGER_ITEM, NEW_HELPER, STRONGER_HELPER, FORM, FUSION, ITEM_FUSION }

const _NEW_FORM: float = 1.6 # a form that is not there yet comes more often
const _BETTER: float = 1.1 # a fifth attack has to be worth so many times as much as the weakest one
## Of no use where nothing heals.
const _HEALING: Array[StatUpgrade.Stat] = [StatUpgrade.Stat.HEAL, StatUpgrade.Stat.REGENERATION, StatUpgrade.Stat.DRAIN, StatUpgrade.Stat.ROOT, StatUpgrade.Stat.EMERGENCY, StatUpgrade.Stat.BERRIES]
const _WAITING: int = 3 # helpers to choose from at a time


## What the cards depend on.
class Situation:
	extends RefCounted
	var data: RoundData
	var sheet: StatSheet
	## Attacks of the leader.
	var slots: Array[AttackSlot] = []
	## Attacks of the helpers that walk along.
	var helpers: Array[AttackSlot] = []
	## National numbers of those that could.
	var waiting: Array[int] = []
	var shiny: Array[int] = []
	## Share of the health that is left.
	var health: float = 1.0
	## It has taken another form already.
	var has_form: bool = false
	## Balls lie around in this round.
	var has_treasures: bool = true
	var most_attacks: int = AttackBook.rules().slots
	## See Challenge.
	var has_items: bool = true
	var can_heal: bool = true
	## Subjects of the cards that do not come any more.
	var locked: Array[String] = []

	func _init(round_data: RoundData, leader: StatSheet) -> void:
		data = round_data
		sheet = leader


## Fewer than `count` if there is nothing else that helps, none at all when everything is complete.
static func draw(at: Situation, rng: RandomNumberGenerator, count: int = 3) -> Array[Card]:
	var pools: Array[Array] = _pools(at)
	var weights: PackedFloat32Array = at.data.card_weights.duplicate()
	var berry: Card = _berry(at)
	var hungry: bool = berry != null and at.health < at.data.berry_below
	var hand: Array[Card] = []
	if at.slots.size() == 1 and at.sheet.items.is_empty() and not pools[Sort.NEW_ATTACK].is_empty(): # the very first cards
		hand.append(_take(pools[Sort.NEW_ATTACK], rng))
		weights[Sort.NEW_ATTACK] *= at.data.card_again
	while hand.size() < (count - 1 if hungry else count):
		var chances: PackedFloat32Array = []
		var sum: float = 0.0
		for sort: int in pools.size():
			chances.append(0.0 if pools[sort].is_empty() else weights[sort])
			sum += chances[sort]
		if sum <= 0.0:
			break
		var chosen: int = rng.rand_weighted(chances)
		hand.append(_take(pools[chosen], rng))
		weights[chosen] *= at.data.card_again
	if berry and hand.size() < count and at.health < 1.0:
		hand.append(berry)
	return hand


## Nothing but a berry is left.
static func is_complete(at: Situation) -> bool:
	return _pools(at).all(func(pool: Array) -> bool: return pool.is_empty())


## Another card for one place of a hand, null if there is nothing else.
static func instead(at: Situation, hand: Array[Card], place: int, rng: RandomNumberGenerator) -> Card:
	var usual: Array[String] = at.locked
	at.locked = usual.duplicate()
	for i: int in hand.size():
		if i != place:
			at.locked.append(hand[i].subject())
	var found: Array[Card] = draw(at, rng, 1)
	at.locked = usual
	return found[0] if not found.is_empty() else null


## The cards with these subjects, for a hand that lay there before. Fewer if one of them is not possible any more.
static func find(at: Situation, subjects: Array) -> Array[Card]:
	var all: Array[Card] = []
	for pool: Array in _pools(at):
		all.append_array(pool)
	var berry: Card = _berry(at)
	if berry:
		all.append(berry)
	var hand: Array[Card] = []
	for subject: Variant in subjects:
		for card: Card in all:
			if card.subject() == str(subject):
				hand.append(card)
				break
	return hand


## Items to choose from for somebody who has found a ball: new ones or a higher level. Fewer if there are not so many of use.
static func found_items(at: Situation, rng: RandomNumberGenerator, count: int) -> Array[Card]:
	var pool: Array[Card] = _items(at, false) + _items(at, true)
	pool = pool.filter(func(card: Card) -> bool: return not card.item.is_cursed and not card.subject() in at.locked)
	var hand: Array[Card] = []
	while hand.size() < count and not pool.is_empty():
		hand.append(_take(pool, rng))
		hand[-1].is_found = true
	return hand


## Only the ones with a dark side, for the graves.
static func cursed_items(at: Situation, rng: RandomNumberGenerator, count: int) -> Array[Card]:
	return _some((_items(at, false) + _items(at, true)).filter(func(card: Card) -> bool: return card.item.is_cursed), rng, count)


## What only the market has. Who carries as many as possible gets only what works at once.
static func sold_items(at: Situation, rng: RandomNumberGenerator, count: int) -> Array[Card]:
	var pool: Array[Card] = []
	for item: StatUpgrade in at.data.upgrades:
		if item.price > 0 and _is_of_use(item, at) and (item.most_levels == 0 or not at.sheet.holds(item) and at.sheet.items.size() < at.data.item_slots):
			pool.append(Card.for_item(item, 1))
	return _some(pool, rng, count)


## Two levels at once, for the shrine.
static func better_items(at: Situation, rng: RandomNumberGenerator, count: int) -> Array[Card]:
	var pool: Array[Card] = (_items(at, false) + _items(at, true)).filter(func(card: Card) -> bool: return not card.item.is_cursed and card.level < card.item.most_levels)
	for card: Card in pool:
		card.times = 2
		card.level += 1
	return _some(pool, rng, count)


## Each attack that is not complete, one level higher.
static func stronger_attacks(at: Situation) -> Array[Card]:
	return _stronger_attacks(at)


## Those that are here get stronger. Without one somebody comes along.
static func helpers(at: Situation) -> Array[Card]:
	return _stronger_helpers(at) if not at.helpers.is_empty() else _new_helpers(at)


static func _some(pool: Array[Card], rng: RandomNumberGenerator, count: int) -> Array[Card]:
	var hand: Array[Card] = []
	while hand.size() < count and not pool.is_empty():
		hand.append(_take(pool, rng))
	return hand


static func _pools(at: Situation) -> Array[Array]:
	var pools: Array[Array] = [_new_attacks(at), _stronger_attacks(at), _items(at, false), _items(at, true), _new_helpers(at), _stronger_helpers(at), _forms(at), _fusions(at), _item_fusions(at)]
	for i: int in pools.size():
		pools[i] = pools[i].filter(func(card: Card) -> bool: return not card.subject() in at.locked)
	return pools


## How much an attack does for this leader, compared to others.
static func worth(attack: AttackData, sheet: StatSheet) -> float:
	var own: float = AttackBook.rules().own_type if attack.type in sheet.record.types else 1.0
	return AttackBook.strength_of(attack.move) * attack.factor * sheet.attack(attack.category()) * own


static func _new_attacks(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	var weakest: AttackSlot = null
	var forms: Dictionary[AttackData.Form, bool] = {}
	for slot: AttackSlot in at.slots:
		forms[slot.attack.form] = true
		if weakest == null or worth(slot.attack, at.sheet) < worth(weakest.attack, at.sheet):
			weakest = slot
	var is_full: bool = at.slots.size() >= at.most_attacks
	for attack: AttackData in AttackBook.learnable(at.sheet.record, at.sheet.level):
		if at.slots.any(func(slot: AttackSlot) -> bool: return attack.key in slot.attack.keys()):
			continue
		if is_full and worth(attack, at.sheet) < worth(weakest.attack, at.sheet) * _BETTER:
			continue
		var card: Card = Card.for_attack(attack, 1)
		card.weight = pow(worth(attack, at.sheet), 1.5) * (1.0 if forms.has(attack.form) else _NEW_FORM)
		found.append(card)
	return found


static func _stronger_attacks(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	for slot: AttackSlot in at.slots:
		if not slot.is_complete():
			found.append(Card.for_attack(slot.attack, slot.level + 1, slot))
	return found


static func _items(at: Situation, known: bool) -> Array[Card]:
	var found: Array[Card] = []
	if not known and at.sheet.items.size() >= at.data.item_slots:
		return found
	for item: StatUpgrade in at.data.upgrades:
		var level: int = at.sheet.level_of(item)
		if level == 0 and at.sheet.holds(item): # it is a part of a fused one
			continue
		if item.price == 0 and item.most_levels > 0 and (level > 0) == known and level < item.most_levels and _is_of_use(item, at):
			found.append(Card.for_item(item, level + 1))
			found[-1].weight = at.data.cursed_weight if item.is_cursed else 1.0
			if _fits(item, at):
				found[-1].weight *= at.data.partner_weight
	return found


## Whether it can become one with something that is carried.
static func _fits(item: StatUpgrade, at: Situation) -> bool:
	return at.data.fusions.any(func(fused: StatUpgrade) -> bool: return fused.first == item and at.sheet.items.has(fused.second) or fused.second == item and at.sheet.items.has(fused.first))


static func _is_of_use(item: StatUpgrade, at: Situation) -> bool:
	if not at.has_items or not at.can_heal and item.stat in _HEALING:
		return false
	match item.stat:
		StatUpgrade.Stat.TYPE:
			return at.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.has_type(item.type))
		StatUpgrade.Stat.PHYSICAL:
			return at.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.category() == MoveRecord.Category.PHYSICAL)
		StatUpgrade.Stat.SPECIAL:
			return at.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.category() == MoveRecord.Category.SPECIAL)
		StatUpgrade.Stat.YOUNG:
			return at.sheet.is_young
		StatUpgrade.Stat.COUNT:
			return at.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.levels[slot.level - 1].count > 1)
		StatUpgrade.Stat.STAY:
			return at.slots.any(func(slot: AttackSlot) -> bool: return slot.attack.form == AttackData.Form.POOL)
		StatUpgrade.Stat.SHARP:
			return at.sheet.bonus(StatUpgrade.Stat.CRITICAL) > 0.0
		StatUpgrade.Stat.FROZEN:
			return at.slots.any(func(slot: AttackSlot) -> bool: return _freezes(slot.attack))
		StatUpgrade.Stat.ROOT:
			return at.sheet.bonus(StatUpgrade.Stat.DRAIN) > 0.0 or at.slots.any(func(slot: AttackSlot) -> bool: return _drains(slot.attack))
		StatUpgrade.Stat.TRAINING:
			return at.slots.any(func(slot: AttackSlot) -> bool: return not slot.is_complete())
		StatUpgrade.Stat.HELPERS:
			return not at.helpers.is_empty()
		StatUpgrade.Stat.TREASURES:
			return at.has_treasures
		StatUpgrade.Stat.SLUDGE:
			return PokeType.Kind.POISON in at.sheet.record.types
	return true


static func _drains(attack: AttackData) -> bool:
	return attack.move and attack.move.drain > 0.0 or attack.parts.any(func(part: AttackData) -> bool: return part.move.drain > 0.0)


static func _freezes(attack: AttackData) -> bool:
	if attack.show and attack.show.extra.kind == MoveExtra.Kind.FREEZE:
		return true
	var moves: Array[MoveRecord] = []
	if attack.move:
		moves.append(attack.move)
	for part: AttackData in attack.parts:
		moves.append(part.move)
	return moves.any(func(move: MoveRecord) -> bool: return move.extras.any(func(extra: MoveExtra) -> bool: return extra.kind in [MoveExtra.Kind.FREEZE, MoveExtra.Kind.ANY]))


static func _new_helpers(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	if at.helpers.size() < at.data.most_helpers:
		for i: int in mini(_WAITING, at.waiting.size()):
			var card: Card = Card.for_helper(at.waiting[i], at.waiting[i] in at.shiny)
			card.weight = _WAITING - i
			found.append(card)
	return found


static func _stronger_helpers(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	for slot: AttackSlot in at.helpers:
		if not slot.is_complete():
			found.append(Card.for_stronger_helper(slot))
	return found


static func _forms(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	if not at.has_form and not at.sheet.is_young and at.sheet.level >= at.data.form_level:
		for form: SpeciesForm in SpeciesForm.of(at.sheet.record.number):
			if form.lasting: # the others need their stone
				found.append(Card.for_form(form))
	return found


## Any two attacks that are complete and were not fused before. Each fused attack is there only once: none that is known already,
## and of several pairs that would become the same one only the strongest.
static func _fusions(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	var ready: Array[AttackSlot] = at.slots.filter(func(slot: AttackSlot) -> bool: return slot.is_complete() and slot.attack.parts.is_empty() and slot.attack.move != null)
	ready.sort_custom(func(a: AttackSlot, b: AttackSlot) -> bool: return worth(a.attack, at.sheet) > worth(b.attack, at.sheet))
	var known: Dictionary[String, bool] = {}
	for slot: AttackSlot in at.slots:
		if not slot.attack.parts.is_empty():
			known[FusionBook.pair(slot.attack.parts[0].type, slot.attack.parts[1].type)] = true
	for i: int in ready.size():
		for k: int in range(i + 1, ready.size()):
			var pair: String = FusionBook.pair(ready[i].attack.type, ready[k].attack.type)
			if not known.has(pair):
				known[pair] = true
				found.append(Card.for_fusion(ready[i], ready[k]))
	return found


## What two complete items can become.
static func _item_fusions(at: Situation) -> Array[Card]:
	var found: Array[Card] = []
	for fused: StatUpgrade in at.data.fusions:
		if at.sheet.level_of(fused.first) >= fused.first.most_levels and at.sheet.level_of(fused.second) >= fused.second.most_levels:
			found.append(Card.for_item_fusion(fused))
	return found


static func _berry(at: Situation) -> Card:
	if not at.can_heal:
		return null
	for item: StatUpgrade in at.data.upgrades:
		if item.stat == StatUpgrade.Stat.HEAL:
			var card: Card = Card.for_item(item, 1)
			return card if not card.subject() in at.locked else null
	return null


static func _take(pool: Array, rng: RandomNumberGenerator) -> Card:
	var weights: PackedFloat32Array = []
	for card: Card in pool:
		weights.append(card.weight)
	return pool.pop_at(rng.rand_weighted(weights))
