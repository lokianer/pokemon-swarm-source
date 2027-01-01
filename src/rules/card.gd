class_name Card
extends RefCounted
## One of the choices after a level-up.

enum Kind { NEW_ATTACK, STRONGER_ATTACK, ITEM, NEW_HELPER, STRONGER_HELPER, FORM, EVOLVE, STAY, FUSION, MACHINE, DECLINE, FORGET, BACK, SKIP, LEAVE, MORE, BERRY, REROLL, ITEM_FUSION }
## What grows at the berry trees.
enum Berry { HEAL, SPEED, ATTACK }
## What taking it means for what is there already.
enum Change { NEW, BETTER, AT_ONCE, AS_IT_IS, FUSED, CURSED, FORGOTTEN }

const BOOST: float = 1.4 ## Factor of a berry that makes faster or stronger.
const BOOST_TIME: float = 20.0 ## Seconds.

const _BALL: Texture2D = preload("res://assets/items/poke_ball.png")
const _COIN: Texture2D = preload("res://assets/items/amulet_coin.png")
const _BERRIES: Array[Texture2D] = [preload("res://assets/items/sitrus_berry.png"), preload("res://assets/items/salac_berry.png"), preload("res://assets/items/liechi_berry.png")]

var kind: Kind = Kind.ITEM
var attack: AttackData
var item: StatUpgrade
## So many attacks the leader can know in this round.
var most_attacks: int = AttackBook.rules().slots
## Also who the leader becomes, or stays.
var helper: SpeciesData
var form: SpeciesForm
## The known attack or the attack of the helper that gets stronger.
var slot: AttackSlot
## The other one of two that are fused.
var other: AttackSlot
## The attack of a TM or a new one, on the cards that say no to it or give up another one for it.
var machine: AttackData
## Level the attack, item or helper has after taking the card.
var level: int = 1
## The values of the leader, for the numbers in the text. Without it there are none.
var sheet: StatSheet
## All attacks of the leader, for what an item does to them together.
var slots: Array[AttackSlot] = []
## Pages of a question with many answers.
var most: int = 0
## It lay in a ball: it can neither be drawn again nor locked.
var is_found: bool = false
var berry: Berry = Berry.HEAL
## So many levels of an item at once.
var times: int = 1
## What it costs, or what leaving means here.
var note: String = ""
## One of many: only the most important part of the text has room.
var is_brief: bool = false
## How often it comes among the cards of its sort.
var weight: float = 1.0


static func for_attack(offered: AttackData, next_level: int, known: AttackSlot = null) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.NEW_ATTACK if known == null else Kind.STRONGER_ATTACK
	card.attack = offered
	card.slot = known
	card.level = next_level
	return card


## The stronger one comes first.
static func for_fusion(first: AttackSlot, second: AttackSlot) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.FUSION
	card.attack = AttackBook.fuse(first.attack, second.attack)
	card.slot = first
	card.other = second
	card.level = 1
	return card


static func for_item(offered: StatUpgrade, next_level: int) -> Card:
	var card: Card = Card.new()
	card.item = offered
	card.level = next_level
	return card


static func for_item_fusion(offered: StatUpgrade) -> Card:
	var card: Card = for_item(offered, 1)
	card.kind = Kind.ITEM_FUSION
	return card


static func for_form(offered: SpeciesForm) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.FORM
	card.form = offered
	return card


static func for_evolution(into: SpeciesData) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.EVOLVE
	card.helper = into
	return card


## The next ones that the leader could turn into. `page` is the one that is seen now, from 1 on.
static func for_more(leader: SpeciesData, page: int, pages: int) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.MORE
	card.helper = leader
	card.level = page
	card.most = pages
	return card


## The question comes again at `next_level`.
static func for_staying(leader: SpeciesData, next_level: int) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.STAY
	card.helper = leader
	card.level = next_level
	return card


static func for_machine(offered: AttackData) -> Card:
	var card: Card = for_attack(offered, 1)
	card.kind = Kind.MACHINE
	return card


static func for_declining(offered: AttackData) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.DECLINE
	card.machine = offered
	return card


## Shows the attack that goes.
static func for_forgetting(known: AttackSlot, offered: AttackData) -> Card:
	var card: Card = for_attack(known.attack, known.level, known)
	card.kind = Kind.FORGET
	card.machine = offered
	return card


## The question whether to go without a card: back to them, or really none.
static func for_going_back() -> Card:
	var card: Card = Card.new()
	card.kind = Kind.BACK
	return card


static func for_skipping() -> Card:
	var card: Card = Card.new()
	card.kind = Kind.SKIP
	return card


## Takes nothing out of a ball.
static func for_leaving() -> Card:
	var card: Card = Card.new()
	card.kind = Kind.LEAVE
	card.is_found = true
	return card


static func for_berry(which: Berry) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.BERRY
	card.berry = which
	return card


## Other TMs for so many coins. `most` is what the player has.
static func for_reroll(price: int, coins: int) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.REROLL
	card.level = price
	card.most = coins
	return card


static func for_helper(number: int, is_shiny: bool = false) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.NEW_HELPER
	card.helper = SpeciesData.of(number, is_shiny)
	return card


static func for_stronger_helper(present: AttackSlot) -> Card:
	var card: Card = Card.new()
	card.kind = Kind.STRONGER_HELPER
	card.helper = present.helper
	card.slot = present
	card.level = present.level + 1
	return card


## Whether it is one of the two answers to the question whether to go without a card.
func is_about_none() -> bool:
	return kind == Kind.BACK or kind == Kind.SKIP


## Whether it came with a level and is no question: then there can be another one in its place.
func can_change() -> bool:
	return not is_found and subject() != ""


## What it is about, whatever level it brings. The same for everything that can be locked with it. Empty if it cannot be locked.
func subject() -> String:
	if kind in [Kind.MACHINE, Kind.DECLINE, Kind.FORGET, Kind.BACK, Kind.SKIP, Kind.LEAVE, Kind.BERRY, Kind.REROLL]:
		return ""
	if attack:
		return attack.key
	if kind in [Kind.EVOLVE, Kind.STAY, Kind.MORE]:
		return ""
	if helper:
		return "helper:%d" % helper.number
	return "form:%s" % form.key if form else "item:%s" % item.resource_path.get_file().get_basename()


func title() -> String:
	if kind == Kind.DECLINE:
		return Say.text("Nicht lernen")
	if kind == Kind.LEAVE:
		return Say.text("Nichts nehmen")
	if kind == Kind.MORE:
		return Say.text("Weitere")
	if kind == Kind.REROLL:
		return Say.text("Andere TMs")
	if kind == Kind.BERRY:
		return [Say.text("Tsitrubeere"), Say.text("Salkabeere"), Say.text("Lydzibeere")][berry]
	if is_about_none():
		return Say.text("Karte wählen") if kind == Kind.BACK else Say.text("Keine Karte")
	return form.title if form else attack.title if attack else helper.title if helper else item.title


func text() -> String:
	match kind:
		Kind.NEW_ATTACK, Kind.MACHINE:
			return _with(Figures.force(sheet.force_of(attack, level)) + "." if sheet else "", attack.text.get_slice(". ", 0).trim_suffix(".") + "." if is_brief else attack.text)
		Kind.STRONGER_ATTACK:
			return _stronger(sheet, attack, 1.0) if sheet and is_brief else _with(_stronger(sheet, attack, 1.0) if sheet else "", attack.levels[level - 1].text)
		Kind.FUSION:
			return _with(Say.text("Aus %s und %s.") % [slot.attack.title, other.attack.title], _with(Figures.force(sheet.force_of(attack, level)) + "." if sheet else "", attack.text))
		Kind.ITEM_FUSION:
			return item.text + " " + FusedItems.origin(item) # the last sentence goes first if there is no room
		Kind.NEW_HELPER:
			return Say.text("Kämpft mit: %s.") % AttackBook.for_helper(helper.record()).title
		Kind.STRONGER_HELPER:
			return Say.text("%s: %s") % [slot.attack.title, _with(_stronger(slot.sheet, slot.attack, slot.share) if slot.sheet else "", slot.attack.levels[level - 1].text)]
		Kind.FORM:
			return form.text()
		Kind.EVOLVE:
			return Say.text("Typ %s. Volle KP.") % LocalText.types(helper.types, Say.text("und"))
		Kind.STAY:
			return Say.text("Nächste Frage ab Level %d.") % level
		Kind.MORE:
			return Say.text("Seite %d von %d.") % [level, most]
		Kind.DECLINE:
			return Say.text("Alle Attacken bleiben.")
		Kind.BACK:
			return Say.text("Zurück zu den Karten.")
		Kind.SKIP:
			return Say.text("Kein Bonus für dieses Level.")
		Kind.LEAVE:
			return note if note else Say.text("Weiter ohne Item.")
		Kind.BERRY:
			return [Say.text("Volle KP."), Say.text("%d Sekunden schneller."), Say.text("%d Sekunden stärker.")][berry] % ([] if berry == Berry.HEAL else [int(BOOST_TIME)])
		Kind.REROLL:
			return Say.text("Kostet %d von %d Münzen.") % [level, most]
		Kind.FORGET:
			return Say.text("Stufe %d. Mit %s: %s") % [level, machine.title, Figures.stronger(sheet.force_of(machine, 1), sheet.force_of(attack, level)) if sheet else ""]
	var figures: String = Figures.item(sheet, slots, item, times) if sheet else ""
	if note: # there is less room, and the text of an item is about a single level
		return _with(note, figures if figures and times > 1 else item.text)
	return figures if figures and item.stat in [StatUpgrade.Stat.HEAL, StatUpgrade.Stat.REGENERATION] else _with(figures, item.text)


func _stronger(who: StatSheet, what: AttackData, share: float) -> String:
	return Figures.stronger(who.force_of(what, level) * share, who.force_of(what, level - 1) * share)


## The numbers come first.
func _with(figures: String, words: String) -> String:
	return figures + " " + words if figures else words


func icon() -> Texture2D:
	if kind == Kind.DECLINE:
		return MachineBook.picture(machine.type)
	if kind == Kind.LEAVE:
		return _BALL
	if kind == Kind.BERRY:
		return _BERRIES[berry]
	if kind == Kind.REROLL:
		return _COIN
	if is_about_none(): # CardRows draws it
		return null
	return HeroBook.picture(form.hero) if form else attack.icon if attack else helper.portrait() if helper else item.icon


## What happens if it is taken, in one word.
func tag() -> String:
	if kind == Kind.MACHINE:
		return Say.text("TM")
	if kind == Kind.LEAVE:
		return Say.text("ABLEHNEN")
	if kind == Kind.MORE:
		return Say.text("MEHR")
	if kind == Kind.REROLL:
		return Say.text("MÜNZEN")
	if is_about_none():
		return Say.text("ZURÜCK") if kind == Kind.BACK else Say.text("SICHER?")
	match change():
		Change.BETTER: return Say.text("VERBESSERT")
		Change.AT_ONCE: return Say.text("SOFORT")
		Change.AS_IT_IS: return Say.text("BLEIBT")
		Change.FUSED: return Say.text("VERSCHMELZEN")
		Change.CURSED: return Say.text("VERFLUCHT")
		Change.FORGOTTEN: return Say.text("VERGESSEN")
	return Say.text("NEU")


func change() -> Change:
	if kind in [Kind.FUSION, Kind.ITEM_FUSION]:
		return Change.FUSED
	if item and item.is_cursed:
		return Change.CURSED
	if kind == Kind.STAY or kind == Kind.MORE or kind == Kind.DECLINE or kind == Kind.LEAVE or kind == Kind.REROLL or is_about_none():
		return Change.AS_IT_IS
	if kind == Kind.FORGET:
		return Change.FORGOTTEN
	if kind == Kind.BERRY or item and item.most_levels == 0:
		return Change.AT_ONCE
	return Change.BETTER if level > times and kind != Kind.NEW_HELPER else Change.NEW


## Whether one of the attacks has to go for it.
func needs_a_place() -> bool:
	return kind in [Kind.NEW_ATTACK, Kind.MACHINE] and slots.size() >= most_attacks


## Beside the tag: what it is, which level it had, or that something has to go.
func detail() -> String:
	match change():
		Change.BETTER: return Say.text("Stufe %d") % (level - times)
		Change.AT_ONCE, Change.AS_IT_IS, Change.FORGOTTEN: return ""
		Change.FUSED: return Say.text("1 Platz frei")
	if form:
		return Say.text("Formwechsel")
	if kind == Kind.EVOLVE:
		return Say.text("Entwicklung")
	if needs_a_place():
		return Say.text("Ersetzt eine Attacke")
	if sheet and kind == Kind.ITEM and FusedItems.partners(item).any(func(one: StatUpgrade) -> bool: return sheet.items.has(one)):
		return Say.text("Fusion möglich")
	return Say.text("Attacke") if attack else Say.text("Helfer") if helper else Say.text("Item")


## What sort of thing it is, for the line below the title.
func sort() -> String:
	if kind == Kind.DECLINE:
		return Say.text("Attacke")
	if kind in [Kind.EVOLVE, Kind.STAY, Kind.MORE]:
		return Say.text("Entwicklung")
	if kind == Kind.BERRY:
		return Say.text("Beere")
	if kind == Kind.REROLL:
		return Say.text("Pokémarkt")
	return Say.text("Formwechsel") if form else PokeType.title(attack.type) if attack else Say.text("Helfer") if helper else Say.text("Item")


## MoveRecord.Category of the attack that it brings or trains, -1 if it is about none.
func category() -> int:
	match kind:
		Kind.NEW_HELPER: return AttackBook.for_helper(helper.record()).category()
		Kind.STRONGER_HELPER: return slot.attack.category()
	return attack.category() if attack and kind != Kind.FORGET else -1


## Its colour if it has a type.
func type() -> int:
	if kind == Kind.DECLINE:
		return machine.type
	if is_about_none() or kind in [Kind.LEAVE, Kind.BERRY, Kind.REROLL]:
		return -1
	return form.record.types[0] if form else attack.type if attack else helper.types[0] if helper else item.type if item.stat == StatUpgrade.Stat.TYPE else -1
