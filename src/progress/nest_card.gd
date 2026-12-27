class_name NestCard
extends RefCounted
## One of the up to three choices at a mark of the nest. Always something that is still missing.

enum Kind {
	EGG, ## A species that is missing hatches at once.
	THING, ## The bag gets what a Pokémon needs to evolve.
	LEGEND, ## A legend loses the health of one fight. Only when no egg and no thing is left.
}

const _KINDS: Dictionary[Kind, String] = { Kind.EGG: "egg", Kind.THING: "thing", Kind.LEGEND: "legend" }

var kind: Kind = Kind.EGG
## For the picture: who hatches, who can evolve, or the legend.
var number: int = 0
## Into whom it can evolve, only for THING.
var into: int = 0
## The egg is not paid yet, the nest gives the rest. Only if no egg is ready.
var is_gift: bool = false
## Hatches shiny for sure. Only when all species are there.
var is_shiny: bool = false
## Another egg of somebody who is there already.
var is_second: bool = false
## That it hatches shiny, without what a golden mark adds. A first egg has one only after a shiny one of the family was beaten.
var chance: float = 0.0
## One fight is all this legend has left, so it joins.
var is_last_fight: bool = false


static func for_egg(species: int) -> NestCard:
	var card: NestCard = NestCard.new()
	card.number = species
	return card


static func for_second(species: int) -> NestCard:
	var card: NestCard = for_egg(species)
	card.is_second = true
	return card


static func for_thing(offered: EvolutionThing) -> NestCard:
	var card: NestCard = NestCard.new()
	card.kind = Kind.THING
	card.number = offered.from
	card.into = offered.into
	return card


static func for_legend(species: int) -> NestCard:
	var card: NestCard = NestCard.new()
	card.kind = Kind.LEGEND
	card.number = species
	return card


## Null if it does not make sense.
static func from_table(data: Dictionary) -> NestCard:
	var card: NestCard = NestCard.new()
	var found: Variant = _KINDS.find_key(SaveFile.take_text(data, "kind"))
	card.number = SaveFile.take_int(data, "number")
	card.into = SaveFile.take_int(data, "into")
	card.is_gift = SaveFile.take_bool(data, "gift")
	card.is_shiny = SaveFile.take_bool(data, "shiny")
	card.is_second = SaveFile.take_bool(data, "second")
	if found == null or not FamilyBook.exists(card.number):
		return null
	card.kind = found
	return card if card.kind != Kind.THING or FamilyBook.exists(card.into) and card.thing().evolution() != null else null


func to_table() -> Dictionary:
	return { "kind": _KINDS[kind], "number": number, "into": into, "gift": is_gift, "shiny": is_shiny, "second": is_second }


## The species that comes closer with this card.
func brings() -> int:
	return into if kind == Kind.THING else number


func thing() -> EvolutionThing:
	return EvolutionThing.new(number, into)


## "Ei von Dratini", "Donnerstein für Pikachu", "Spur von Arktos"
func title() -> String:
	match kind:
		Kind.THING:
			return thing().label()
		Kind.LEGEND:
			return Say.text("Spur von %s") % SpeciesBook.record(number).title
	if is_second:
		return Say.text("Zweites Ei von %s") % SpeciesBook.record(number).title
	return (Say.text("Schillerndes Ei von %s") if is_shiny else Say.text("Ei von %s")) % SpeciesBook.record(number).title


## One German sentence about what happens.
func text() -> String:
	var who: String = SpeciesBook.record(number).title
	match kind:
		Kind.THING:
			return Say.text("Spiele eine Runde mit %s, dann wird es zu %s.") % [who, SpeciesBook.record(into).title]
		Kind.LEGEND:
			return Say.text("Danach hast du %s.") % who if is_last_fight else Say.text("%s verliert so viele KP wie in einem Kampf.") % who
	if is_second:
		return Say.text("Shiny-Chance %s.") % LocalText.percent(chance)
	if is_shiny:
		return Say.text("%s wird schillernd.") % who
	return Say.text("%s schlüpft sofort.") % who if is_gift else Say.text("%s schlüpft sofort.") % who
