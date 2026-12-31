class_name Places
extends RefCounted
## The special places of a stage: where they stand, who has been there and what happens inside. World and stage alone decide where. Each
## one gives something once. Who takes nothing can come back.

const REACH: float = 13.0 ## Pixels from the door.
const REROLL: int = 50 ## Coins for three other TMs.

const _NEAR: float = 900.0 # pixels from where the stage began
const _FAR: float = 2600.0
const _APART: float = 1200.0
const _TURN: float = 0.6 # of a circle in three parts, so far from the middle of its own part
const _FROM_BALLS: float = 200.0
const _TRIES: int = 60
const _ON_A_WAY: int = 40 # tries in which it has to be beside a way
const _PIECE: float = 256.0 # pixels
const _SEEN: float = 190.0 # pixels, then it tells what it is
const _MENDING: float = 30.0 # seconds
const _MENDS: float = 0.03 # of all health in a second
const _HAUNTING: float = 30.0
const _PRICE: float = 0.25 # of all health, for a better item
const _GUARDS: int = 6
const _GUARDS_HEALTH: float = 3.0 # times as much as others have
const _MASTER_HEALTH: float = 14.0
const _GHOSTS: Array[int] = [92, 200, 353, 355]
const _WATCHMEN: Array[int] = [100, 81]
const _MASTERS: Array[int] = [66, 56, 106, 107]
const _GLOW: float = 0.8 # seconds from one ring at the door to the next


class Place:
	extends RefCounted
	var kind: PlaceBook.Kind
	var piece: Vector2i ## Of the ChunkLayout.
	var is_used: bool = false
	var is_seen: bool = false
	var is_won: bool = false ## Its guards are gone, what they had is not taken yet.
	var is_sold: bool = false ## The market has sold one of its items.
	var rerolls: int = 0
	var picture: Sprite2D

	func foot() -> Vector2:
		return Vector2(piece) * _PIECE

	func door() -> Vector2:
		return foot() + PlaceBook.door(kind)


var places: Array[Place] = []
## The one that asks something now, or whose guards are here.
var asking: Place
var fighting: Place
var haunting: float = 0.0 ## Seconds in which nobody but ghosts comes.
var ghost: int = 0
var mending: float = 0.0
var is_all_known: bool = false ## Of the map.

var _guards: Array[Enemy] = []
var _haunted: Place
var _is_at_shelf: bool = false # the market asks about its items, not about its TMs
var _inside: Place # it has asked, and asks again only after the leader has gone away
var _boost: float = 0.0
var _cost: int = 0 # health that the cards of the shrine name
var _count: String = "" # what the upper edge says
var _glow: float = 0.0
var _saved: Array = []
var _field: Battlefield
var _ground: Node2D


func _init(field: Battlefield, ground: Node2D) -> void:
	_field = field
	_ground = ground


## A new arena: before anything of it is loaded. In a saved round they stand where they stood.
func begin(stage: int, around: Vector2, is_allowed: bool, is_new: bool = true) -> void:
	clear()
	if not is_new:
		_take_back()
	elif is_allowed:
		_plan(stage, around)
	_put_up()


## The next stage in the same arena: what is there stays, and others come.
func go_on(stage: int, around: Vector2, is_allowed: bool) -> void:
	_stop_visits()
	is_all_known = false
	if is_allowed:
		_plan(stage, around)
	_put_up()


func clear() -> void:
	_stop_visits()
	for place: Place in places:
		if place.picture:
			place.picture.queue_free()
	places = []
	mending = 0.0
	_set_boost(0.0)
	is_all_known = false
	_inside = null


func step(delta: float, seen: Rect2) -> void:
	_glow -= delta
	if mending > 0.0:
		mending -= delta
		_field.player.mend(_field.player.max_hp * _MENDS * delta)
		if _glow <= 0.0:
			_field.marks.spread(_field.player.position, 16.0, Finds.HEALED, 0.6, 3.0)
	if _boost > 0.0:
		_set_boost(_boost - delta)
	if haunting > 0.0:
		haunting -= delta
		if haunting <= 0.0:
			_field.say(Say.text("Die Geister sind weg!"))
			_haunted.is_won = true
	var at: Vector2 = _field.player.position
	for place: Place in places:
		if place.is_used:
			continue
		var gap: float = place.door().distance_to(at)
		if not place.is_seen and gap < _SEEN:
			place.is_seen = true
			_field.say("%s: %s" % [PlaceBook.title(place.kind), PlaceBook.hint(place.kind)])
		if _glow <= 0.0 and seen.has_point(place.door()) and place != fighting:
			_field.marks.spread(place.door(), 14.0, Palette.GOLD, 0.7, 3.0)
	if _glow <= 0.0:
		for enemy: Enemy in _guards:
			_field.marks.spread(enemy.position, 20.0, Color("ff4a3c"), 0.65, 5.0)
		_glow = _GLOW
	_tell_time()


## Seconds that are left of what a place gives, at the upper edge.
func _tell_time() -> void:
	var text: String = ""
	if haunting > 0.0:
		text = Say.text("Geister: %d s") % ceili(haunting)
	elif mending > 0.0:
		text = Say.text("Heilung: %d s") % ceili(mending)
	elif _boost > 0.0:
		text = (Say.text("Schneller: %d s") if _field.sheet.swiftness > 1.0 else Say.text("Stärker: %d s")) % ceili(_boost)
	if text != _count:
		_count = text
		_field.hud.show_count(text)


## Says whether there is a question now. At the end of a moment, like the one about a ball.
func enter() -> bool:
	if _haunted and _haunted.is_won and not _haunted.is_used:
		asking = _haunted
		_haunted = null
		return ask()
	if fighting and _guards.is_empty():
		asking = fighting
		fighting.is_won = true
		fighting = null
		return ask()
	var at: Vector2 = _field.player.position
	if _inside and _inside.door().distance_to(at) > REACH * 2.0:
		_inside = null
	for place: Place in places:
		if not place.is_used and place != _inside and place != fighting and place != _haunted and place.door().distance_to(at) < REACH:
			_inside = place
			return _visit(place)
	return false


func _visit(place: Place) -> bool:
	match place.kind:
		PlaceBook.Kind.CENTER:
			mending = _MENDING
			_field.say(Say.text("30 Sekunden Heilung!"))
			_use(place)
		PlaceBook.Kind.RADIO:
			is_all_known = true
			_field.visits.call_rare(_field.view())
			_use(place)
		PlaceBook.Kind.GRAVES:
			if place.is_won:
				asking = place
				return ask()
			if haunting <= 0.0:
				_haunted = place
				haunting = _HAUNTING
				ghost = _GHOSTS[0] if _field.setup.generation < 3 else _GHOSTS[_luck(place).randi() % _GHOSTS.size()]
				_field.say(Say.text("Geister! Halte 30 Sekunden durch."))
		PlaceBook.Kind.LAB, PlaceBook.Kind.DOJO:
			if place.is_won:
				asking = place
				return ask()
			if fighting == null:
				_call_guards(place)
		_:
			asking = place
			_is_at_shelf = place.is_won
			return ask()
	return false


## Lays out what the place offers. The same cards however often the leader comes in.
func ask() -> bool:
	_cost = _price()
	var hand: Array[Card] = _offer(asking)
	if hand.is_empty() and asking.kind == PlaceBook.Kind.MARKET and not _is_at_shelf: # no TM is left to learn
		_is_at_shelf = true
		asking.is_won = true
		hand = _offer(asking)
	if hand.is_empty():
		var is_poor: bool = asking.kind == PlaceBook.Kind.SHRINE and _field.player.hp <= _cost
		if is_poor:
			_field.say(Say.text("Zu wenig KP für den Schrein."))
		else: # it has everything that this place can give
			_field.say(Say.text("Gefunden: EP für ein Level"))
			_use(asking)
			_field.gift_levels(1)
			_field.tell_experience()
		asking = null
		return false
	hand.append(Card.for_leaving())
	hand[-1].note = Say.text("Du kannst wiederkommen.")
	for card: Card in hand:
		card.is_found = true
		card.is_brief = hand.size() > 4
	_field.hand.offer_place(hand)
	return true


## A card of the place that asks was chosen. Says whether there is another question.
func answer(card: Card) -> bool:
	if asking == null:
		return false
	if asking.kind == PlaceBook.Kind.MARKET:
		return _go_on_shopping(card)
	if card.kind != Card.Kind.LEAVE:
		if asking.kind == PlaceBook.Kind.SHRINE:
			_field.player.hurt_to(_field.player.hp - _cost)
			_field.player.heal(0) # tells it
		_use(asking)
	asking = null
	return false


## First the TMs, then the items. The market has nothing more when both are gone.
func _go_on_shopping(card: Card) -> bool:
	var has_taken: bool = card.kind != Card.Kind.LEAVE
	if _is_at_shelf:
		if has_taken:
			_field.log_book.spend(card.item.price)
			_field.coins_changed.emit(coins())
			asking.is_sold = true
	else:
		asking.is_won = has_taken
		_is_at_shelf = true
		if not asking.is_sold and not _items_for_sale().is_empty():
			return ask()
		asking.is_sold = true
	if asking.is_won and asking.is_sold:
		_use(asking)
	asking = null
	return false


## Three other TMs for some coins.
func reroll() -> void:
	_field.log_book.spend(REROLL)
	_field.coins_changed.emit(coins())
	asking.rerolls += 1
	ask()


func eat(berry: Card.Berry) -> void:
	if berry == Card.Berry.HEAL:
		_field.player.heal(_field.player.max_hp)
		return
	_field.sheet.swiftness = Card.BOOST if berry == Card.Berry.SPEED else 1.0
	_field.sheet.fury = Card.BOOST if berry == Card.Berry.ATTACK else 1.0
	_set_boost(Card.BOOST_TIME)


## Guards or ghosts are here.
func is_busy() -> bool:
	return fighting != null or haunting > 0.0


## Nobody sees them while the leader is in another world. Back again they have to be put into the land once more.
func show_all(are_here: bool) -> void:
	for place: Place in places:
		if place.picture:
			place.picture.visible = are_here
	if are_here:
		_put_up()


func coins() -> int:
	return maxi(0, _field.setup.coins - _field.log_book.spent())


## Somebody with a trainer is beaten, or one of the guards.
func lose(enemy: Enemy) -> void:
	_guards.erase(enemy)


## For the map: what can still be used shines.
func colours() -> Dictionary[Vector2, Color]:
	var found: Dictionary[Vector2, Color] = {}
	for place: Place in places:
		found[place.foot()] = PlaceBook.COLOURS[place.kind].darkened(0.6) if place.is_used else PlaceBook.COLOURS[place.kind]
	return found


func to_table() -> Dictionary:
	return {
		"all": places.map(func(place: Place) -> Array: return [place.kind, place.piece.x, place.piece.y, int(place.is_used), int(place.is_won), place.rerolls, int(place.is_sold)]),
		"asking": places.find(asking),
		"shelf": _is_at_shelf,
		"haunted": places.find(_haunted),
		"haunting": haunting,
		"ghost": ghost,
		"mending": mending,
		"boost": _boost,
		"swift": _field.sheet.swiftness > 1.0,
		"known": is_all_known,
	}


## Before begin(), which puts them up.
func remember(data: Dictionary) -> void:
	_saved = [data]


# --- where -------------------------------------------------------------------------------------------------------

## Each in its own third of the land around, best beside a way.
func _plan(stage: int, around: Vector2) -> void:
	var maker: WorldGenerator = _field.world.generator
	var luck: RandomNumberGenerator = Luck.in_stage(_field.setup.world_seed, stage, "places")
	var first: float = luck.randf() * TAU
	var balls: Array[Vector2] = _field.balls()
	var kinds: Array[PlaceBook.Kind] = PlaceBook.choose(_field.world.arena.id, stage, luck)
	for i: int in kinds.size():
		for attempt: int in _TRIES:
			var way: Vector2 = Vector2.from_angle(first + (i + luck.randf_range(-_TURN, _TURN) * 0.5) * TAU / kinds.size())
			var piece: Vector2i = Vector2i(((around + way * luck.randf_range(_NEAR, _FAR)) / _PIECE).round())
			var at: Vector2 = Vector2(piece) * _PIECE
			if at.distance_to(around) < _NEAR or places.any(func(other: Place) -> bool: return other.foot().distance_to(at) < _APART) or balls.any(func(ball: Vector2) -> bool: return ball.distance_to(at) < _FROM_BALLS):
				continue
			if maker.suits_a_place(piece, attempt < _ON_A_WAY):
				var place: Place = Place.new()
				place.kind = kinds[i]
				place.piece = piece
				places.append(place)
				break


func _put_up() -> void:
	var blocks: Dictionary[Vector2i, Array] = {}
	for place: Place in places:
		blocks[place.piece] = PlaceBook.blocks(place.kind)
		if place.picture == null:
			var sprite: Sprite2D = Sprite2D.new()
			sprite.texture = PlaceBook.picture(place.kind)
			sprite.centered = false
			sprite.offset = Vector2(-floorf(sprite.texture.get_width() * 0.5), -sprite.texture.get_height())
			sprite.position = place.foot()
			_ground.add_child(sprite)
			place.picture = sprite
			_shade(place)
	_field.world.set_places(blocks)


func _shade(place: Place) -> void:
	if place.picture:
		place.picture.modulate = Color(0.62, 0.64, 0.7) if place.is_used else Color.WHITE


func _take_back() -> void:
	var data: Dictionary = _saved[0] if not _saved.is_empty() else {}
	_saved = []
	for one: Variant in SaveFile.take_list(data, "all"):
		var values: Array = one if one is Array else []
		if values.size() != 7 or not values.all(RoundMemory.is_number) or not int(values[0] as float) in PlaceBook.Kind.values():
			continue
		var place: Place = Place.new()
		place.kind = int(values[0] as float) as PlaceBook.Kind
		place.piece = Vector2i(int(values[1] as float), int(values[2] as float))
		place.is_used = int(values[3] as float) == 1
		place.is_won = int(values[4] as float) == 1
		place.is_seen = place.is_used
		place.rerolls = int(values[5] as float)
		place.is_sold = int(values[6] as float) == 1
		places.append(place)
	asking = _at(SaveFile.take_int(data, "asking", -1))
	_is_at_shelf = SaveFile.take_bool(data, "shelf", false)
	_haunted = _at(SaveFile.take_int(data, "haunted", -1))
	haunting = SaveFile.take_float(data, "haunting") if _haunted else 0.0
	ghost = SaveFile.take_int(data, "ghost")
	mending = SaveFile.take_float(data, "mending")
	is_all_known = SaveFile.take_bool(data, "known", false)
	var boost: float = SaveFile.take_float(data, "boost")
	if boost > 0.0:
		eat(Card.Berry.SPEED if SaveFile.take_bool(data, "swift", false) else Card.Berry.ATTACK)
		_boost = minf(boost, Card.BOOST_TIME)


func _at(index: int) -> Place:
	return places[index] if index >= 0 and index < places.size() else null


# --- what happens there ------------------------------------------------------------------------------------------

func _luck(place: Place) -> RandomNumberGenerator:
	return Luck.in_stage(_field.setup.world_seed, place.rerolls, "place %d %d" % [place.piece.x, place.piece.y])


func _use(place: Place) -> void:
	place.is_used = true
	_shade(place)
	_field.effects.sparkle(place.door() - Vector2(0, 8), 8, 18.0)


func _price() -> int:
	return ceili(_field.player.max_hp * _PRICE)


func _offer(place: Place) -> Array[Card]:
	var at: CardDeck.Situation = _field.hand.situation()
	var luck: RandomNumberGenerator = _luck(place)
	var hand: Array[Card] = []
	match place.kind:
		PlaceBook.Kind.MARKET:
			if _is_at_shelf:
				return _items_for_sale() if not place.is_sold else hand
			hand = _machines(at, luck)
			if hand.size() == 3 and coins() >= REROLL:
				hand.append(Card.for_reroll(REROLL, coins()))
		PlaceBook.Kind.LAB:
			var best: String = MachineBook.best(at.sheet, at.slots, luck)
			if best:
				hand.append(Card.for_machine(AttackBook.for_move(SpeciesBook.move(best))))
		PlaceBook.Kind.GRAVES:
			hand = CardDeck.cursed_items(at, luck, 3)
		PlaceBook.Kind.DOJO:
			hand = CardDeck.stronger_attacks(at)
		PlaceBook.Kind.NURSERY:
			hand = CardDeck.helpers(at)
		PlaceBook.Kind.BERRIES:
			for berry: int in Card.Berry.size():
				hand.append(Card.for_berry(berry as Card.Berry))
		PlaceBook.Kind.SHRINE:
			if _field.player.hp > _cost:
				hand = CardDeck.better_items(at, luck, 3)
				for card: Card in hand:
					card.note = Say.text("Kostet %d KP, zwei Stufen.") % _cost
	return hand


## The same ones however often the TMs are changed. In the round of the day nothing costs coins.
func _items_for_sale() -> Array[Card]:
	if _field.setup.is_even():
		return []
	var hand: Array[Card] = CardDeck.sold_items(_field.hand.situation(), Luck.in_stage(_field.setup.world_seed, 0, "shelf %d %d" % [asking.piece.x, asking.piece.y]), 3)
	for card: Card in hand:
		card.note = Say.text("Kostet %d von %d Münzen.") % [card.item.price, coins()]
	return hand


func _machines(at: CardDeck.Situation, luck: RandomNumberGenerator) -> Array[Card]:
	var hand: Array[Card] = []
	var taken: Array[String] = []
	for i: int in 3:
		var key: String = MachineBook.pick(at.sheet, at.slots, luck, taken)
		if key == "":
			break
		taken.append(key)
		hand.append(Card.for_machine(AttackBook.for_move(SpeciesBook.move(key))))
	return hand


func _call_guards(place: Place) -> void:
	fighting = place
	var is_lab: bool = place.kind == PlaceBook.Kind.LAB
	var luck: RandomNumberGenerator = _luck(place)
	var count: int = _GUARDS if is_lab else 1
	for i: int in count:
		var order: WaveDirector.Order = WaveDirector.Order.new()
		_field.measure_out(order)
		order.level = maxi(order.level, _field.progress.level)
		order.strength *= _GUARDS_HEALTH if is_lab else _MASTER_HEALTH
		var family: int = _WATCHMEN[i % 2] if is_lab else _MASTERS[luck.randi() % _MASTERS.size()]
		var kind: SpeciesData = SpeciesData.of(_field.swarm.wildlife.grown(family, order.level))
		var at: Vector2 = place.door() + Vector2.from_angle(PI * (0.15 + 0.7 * i / maxf(1.0, count - 1.0)) if is_lab else PI * 0.5) * 95.0
		_guards.append(_field.swarm.spawn_for_trainer(kind, order, at))
	_field.say(Say.text("Besiege die Wächter!") if is_lab else Say.text("%s fordert dich heraus!") % _guards[0].species.title)


## Guards that are left walk on like all others.
func _stop_visits() -> void:
	_guards = []
	asking = null
	fighting = null
	_haunted = null
	haunting = 0.0


func _set_boost(seconds: float) -> void:
	var was: bool = _boost > 0.0
	_boost = maxf(0.0, seconds)
	if _boost <= 0.0 and was:
		_field.sheet.swiftness = 1.0
		_field.sheet.fury = 1.0
	if was != (_boost > 0.0):
		_field.tell_build()
