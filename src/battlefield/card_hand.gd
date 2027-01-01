class_name CardHand
extends RefCounted
## The cards that a new level brings, and what the player does with them: choose one, draw others or lock one. Whether somebody
## evolves is a question of the same kind, what to do with a TM, and which item to take out of a ball. A fifth attack asks which one has to go for it. The
## player can go back from there, and can also take no card at all.

const _WAYS: int = 3 # evolutions on a page

signal offered(cards: Array[Card])
signal choices_changed(redraws: int, locks: int)

var cards: Array[Card] = []
## How often the cards can still be drawn again, and how many can be locked.
var redraws: int = 0
var locks: int = 0
## Subjects of cards that do not come any more.
var locked: Array[String] = []
## The attack of the TM that the player is asked about, null if it is about something else.
var machine: AttackData

var _put_aside: Array[String] = [] # subjects of the cards that lay there before a question about them
var _is_find: bool = false # what lay there in a saved round came out of a ball
var _ask_from: int = 0 # level at which evolving is offered again after it was declined
var _dice_before: int = 0 # their state, before the cards were drawn
var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field


func begin() -> void:
	redraws = _field.round_data.redraws
	locks = _field.round_data.locks
	locked = []
	machine = null
	_ask_from = 0


func to_table() -> Dictionary:
	var is_find: bool = not cards.is_empty() and cards[0].is_found
	var hand: Array = cards.map(func(card: Card) -> String: return card.subject()) if can_change() or is_find else _put_aside.duplicate()
	return {
		"ask_from": _ask_from,
		"redraws": redraws,
		"locks": locks,
		"locked": locked.duplicate(),
		"machine": machine.key if machine else "",
		"hand": hand,
		"find": is_find,
		"dice": str(_dice_before if _field.state == Battlefield.State.CHOOSING and hand.is_empty() else _field.dice.state), # as a text, it is too long for a number in JSON
	}


## Everything but the cards themselves, see lay_out().
func restore(data: Dictionary) -> void:
	_ask_from = SaveFile.take_int(data, "ask_from")
	redraws = clampi(SaveFile.take_int(data, "redraws"), 0, _field.round_data.redraws)
	locks = clampi(SaveFile.take_int(data, "locks"), 0, _field.round_data.locks)
	for subject: Variant in SaveFile.take_list(data, "locked"):
		locked.append(str(subject))
	_is_find = SaveFile.take_bool(data, "find", false)
	var key: String = SaveFile.take_text(data, "machine")
	machine = AttackBook.for_key(key) if key else null


## The same cards as before the round was put aside.
func lay_out(subjects: Array) -> void:
	if _field.places.asking:
		_is_find = false
		machine = null
		if not _field.places.ask():
			_field.carry_on()
	elif machine:
		offer_machine(machine)
	elif _is_find:
		_is_find = false
		var found: Array[Card] = CardDeck.find(situation(), subjects)
		for card: Card in found:
			card.is_found = true
		offer_find(found)
	elif subjects.is_empty():
		offer_evolution()
	else:
		_show(CardDeck.find(situation(), subjects))


func choose(index: int) -> void:
	if _field.state != Battlefield.State.CHOOSING or index < 0 or index >= cards.size():
		return
	var card: Card = cards[index]
	var before: Array[Card] = cards
	cards = []
	match card.kind:
		Card.Kind.NEW_ATTACK, Card.Kind.STRONGER_ATTACK:
			if card.kind == Card.Kind.NEW_ATTACK and _is_full():
				_ask_what_to_forget(card.attack)
				_put_aside.assign(before.map(func(one: Card) -> String: return one.subject()))
				return
			_field.attacks.learn(card.attack)
			_note(card.attack)
		Card.Kind.FUSION:
			_field.attacks.fuse(card.slot, card.other, card.attack)
			_field.log_book.took_card(card.attack)
			_field.say(Say.text("Attacken verschmolzen!"))
		Card.Kind.ITEM_FUSION:
			_field.fuse_items(card.item)
			_field.say(Say.text("Items verschmolzen!"))
		Card.Kind.NEW_HELPER:
			_field.helpers.add(card.helper.number, _field.player, _field.progress.level)
		Card.Kind.STRONGER_HELPER:
			_field.helpers.strengthen(card.slot)
		Card.Kind.ITEM:
			if card.item.price > _field.places.coins():
				_field.say(Say.text("Zu wenig Münzen."))
				_field.places.ask()
				return
			for i: int in card.times:
				_field.take_item(card.item)
			if card.is_found:
				_field.say(Say.text("Gefunden: %s") % card.item.title)
		Card.Kind.FORM:
			_field.shape.form = card.form
			_field.shape.change(true)
		Card.Kind.EVOLVE:
			_field.evolve(card.helper)
			return
		Card.Kind.MORE:
			offer_evolution(card.level % card.most)
			return
		Card.Kind.STAY:
			_ask_from = _field.progress.level + _field.round_data.ask_again
			offer()
			return
		Card.Kind.BERRY:
			_field.places.eat(card.berry)
		Card.Kind.REROLL:
			_field.places.reroll()
			return
		Card.Kind.MACHINE:
			machine = card.attack
			if _is_full():
				_ask_what_to_forget(machine)
				return
			_field.attacks.learn(card.attack)
			_note(machine)
			_field.say(Say.text("%s gelernt!") % machine.title)
		Card.Kind.FORGET:
			for key: String in card.slot.attack.keys(): # what the player gave up does not come back as a card
				locked.append(key)
			_field.attacks.swap(card.slot, card.machine, 1)
			_note(card.machine)
			_field.say(Say.text("%s gelernt!") % card.machine.title)
		Card.Kind.BACK:
			lay_out(_put_aside.duplicate())
			return
		Card.Kind.DECLINE:
			for one: Card in before:
				if one.kind == Card.Kind.NEW_ATTACK: # those of a TM may come again
					locked.append(one.subject())
	machine = null
	_put_aside = []
	if not _field.places.answer(card):
		_field.carry_on()


## From the question which attack has to go back to what was offered before, and from the cards to the question whether to take
## none of them. Says whether there was such a step.
func step_back() -> bool:
	if _field.state != Battlefield.State.CHOOSING or cards.is_empty():
		return false
	if cards[0].kind == Card.Kind.FORGET or cards[0].kind == Card.Kind.BACK:
		lay_out(_put_aside.duplicate())
		return true
	if not can_change():
		return false
	var before: Array[Card] = cards
	_ask([Card.for_going_back(), Card.for_skipping()])
	_put_aside.assign(before.map(func(one: Card) -> String: return one.subject()))
	return true


## The question whether to evolve stays as it is, and that about a TM.
func can_change() -> bool:
	return _field.state == Battlefield.State.CHOOSING and not cards.is_empty() and cards[0].can_change()


## Three other cards.
func redraw() -> void:
	if redraws > 0 and can_change():
		redraws -= 1
		_show(CardDeck.draw(situation(), _field.dice))


## This card does not come any more in this round. Another one takes its place.
func lock(index: int) -> void:
	if locks <= 0 or not can_change() or index < 0 or index >= cards.size() or cards[index].subject() == "":
		return
	locks -= 1
	locked.append(cards[index].subject())
	var hand: Array[Card] = cards.duplicate()
	var other: Card = CardDeck.instead(situation(), hand, index, _field.dice)
	if other:
		hand[index] = other
	else:
		hand.remove_at(index)
	_show(hand)


## Asks first: the player can also stay with who leads now.
## With several ways it is the player who decides. More than fit are on further pages.
func offer_evolution(page: int = 0) -> void:
	var ways: Array[int] = _field.setup.stages(_field.sheet.species.number, _field.progress.level)
	if ways.is_empty() or _field.progress.level < _ask_from:
		offer()
		return
	_dice_before = _field.dice.state
	var hand: Array[Card] = []
	for next: int in ways.slice(page * _WAYS, (page + 1) * _WAYS):
		hand.append(Card.for_evolution(SpeciesData.leader(next, _field.setup.shiny)))
	if ways.size() > _WAYS:
		hand.append(Card.for_more(_field.sheet.species, page + 1, ceili(float(ways.size()) / _WAYS)))
	hand.append(Card.for_staying(_field.sheet.species, _field.progress.level + _field.round_data.ask_again))
	_ask(hand)


## Learn it or not. Who has no free place says after that which attack has to go.
func offer_machine(attack: AttackData) -> void:
	machine = attack
	_dice_before = _field.dice.state
	_ask([Card.for_machine(attack), Card.for_declining(attack)])


## What lies in a ball: one of these items, or nothing.
func offer_find(found: Array[Card]) -> void:
	_dice_before = _field.dice.state
	_ask(found + ([Card.for_leaving()] as Array[Card]))


## What a special place gives, and to leave it there.
func offer_place(hand: Array[Card]) -> void:
	_dice_before = _field.dice.state
	_ask(hand)


func _ask_what_to_forget(offered_one: AttackData) -> void:
	var hand: Array[Card] = []
	for slot: AttackSlot in _field.attacks.slots:
		hand.append(Card.for_forgetting(slot, offered_one))
	_ask(hand)


func _is_full() -> bool:
	return _field.attacks.slots.size() >= _field.setup.most_attacks()


func _note(attack: AttackData) -> void:
	_field.log_book.learned(attack.key)
	_field.log_book.took_card(attack)


## Not every level brings cards.
func offer() -> void:
	if not _field.round_data.gives_card(_field.progress.level):
		_field.carry_on()
		return
	_dice_before = _field.dice.state
	_show(CardDeck.draw(situation(), _field.dice))


## Everything the cards depend on at this moment.
func situation() -> CardDeck.Situation:
	var at: CardDeck.Situation = CardDeck.Situation.new(_field.round_data, _field.sheet)
	at.slots = _field.attacks.slots
	at.helpers = _field.attacks.guests
	at.waiting = _field.helpers.waiting
	at.shiny = _field.helpers.shiny
	at.has_form = _field.shape.form != null
	at.has_treasures = _field.setup.is_wide()
	at.most_attacks = _field.setup.most_attacks()
	at.has_items = not _field.setup.has_rule(Challenge.Rule.NO_ITEMS)
	at.can_heal = _field.player.can_heal
	at.health = float(_field.player.hp) / _field.player.max_hp
	at.locked = locked
	return at


## Cards that can neither be drawn again nor locked.
func _ask(hand: Array[Card]) -> void:
	_take_up(hand)
	_field.enter(Battlefield.State.CHOOSING)
	choices_changed.emit(0, 0)
	offered.emit(cards)


func _take_up(hand: Array[Card]) -> void:
	cards = hand
	_put_aside = []
	for card: Card in cards:
		card.sheet = _field.sheet
		card.slots = _field.attacks.slots
		card.most_attacks = _field.setup.most_attacks()


## If nothing but new attacks is left and each would cost another one, the player can also keep them all.
func _show(hand: Array[Card]) -> void:
	hand = hand.filter(func(card: Card) -> bool: return card.kind != Card.Kind.DECLINE)
	if _is_full() and not hand.is_empty() and hand.all(func(card: Card) -> bool: return card.kind == Card.Kind.NEW_ATTACK):
		hand.append(Card.for_declining(hand[0].attack))
	_take_up(hand)
	if cards.is_empty(): # everything is complete
		_field.carry_on()
		return
	_field.enter(Battlefield.State.CHOOSING)
	choices_changed.emit(redraws, locks)
	offered.emit(cards)
