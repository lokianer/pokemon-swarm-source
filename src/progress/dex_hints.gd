class_name DexHints
extends RefCounted
## Says in words how somebody who is missing can be had.

var _collection: Collection
var _rules: GrowthRules


func _init(collection: Collection, rules: GrowthRules) -> void:
	_collection = collection
	_rules = rules


func how_to_get(found: DexEntry, way: FamilyBook.Way) -> String:
	var record: SpeciesRecord = found.record()
	var before: String = SpeciesBook.record(record.evolves_from).title if record.evolves_from > 0 else ""
	match way:
		FamilyBook.Way.EGG:
			if found.defeated >= found.price:
				return Say.text("Ei bereit. Es fehlt eine Marke im Nest.")
			return Say.text("Besiege noch %s Pokémon dieser Familie (Typ %s) für das Ei.") % [LocalText.count(found.price - found.defeated), LocalText.types(record.types, Say.text("und"))]
		FamilyBook.Way.LEVEL:
			return Say.text("Entwickelt sich aus %s ab Level %d.") % [before, EvolutionThing.new(record.evolves_from, record.number).evolution().level]
		FamilyBook.Way.FRIENDSHIP:
			return Say.text("Entwickelt sich aus %s durch Freundschaft, nach %d Runden als Anführer.") % [before, _rules.heart_rounds[_rules.hearts_to_evolve - 1]]
		FamilyBook.Way.THING:
			return Say.text("Entwickelt sich aus %s mit „%s“ aus dem Nest.") % [before, EvolutionThing.new(record.evolves_from, record.number).title()]
		FamilyBook.Way.LEGEND:
			if record.number == FamilyBook.of(_collection.generation).last_legend and not record.number in _collection.legends():
				return Say.text("Erscheint als Boss, wenn sonst alle aus Generation %d vorhanden sind.") % record.generation
			if not _collection.is_called(record.number):
				return call_text(record.number)
			return Say.text("Boss in Arenen vom Typ %s, noch %s.") % [LocalText.types(record.types), LocalText.many(_collection.fights_left(record.number), Say.text("Kampf"), Say.text("Kämpfe"))]
	return Say.text("Gehört zu Generation %d. Dafür brauchst du alle bis Nr. %d.") % [record.since, SpeciesBook.last_of(record.since - 1)]


## What has to be done so that a legend shows up.
func call_text(number: int) -> String:
	var who: String = SpeciesBook.record(number).title
	if LegendBook.needs(number).is_empty():
		return Say.text("%s erscheint nach %s weiteren Gegnern vom Typ %s.") % [who, LocalText.count(_collection.left_to_call(number)), PokeType.title(SpeciesBook.record(number).types[0])]
	var names: PackedStringArray = []
	for need: int in _collection.open_needs(number):
		names.append(SpeciesBook.record(need).title)
	var all: String = Say.text(" und ").join([", ".join(names.slice(0, -1)), names[-1]]) if names.size() > 1 else names[0]
	if _collection.owns(_collection.open_needs(number)[0]):
		return Say.text("%s erscheint nach je einer Runde mit %s.") % [who, all]
	return Say.text("%s erscheint, sobald du %s hast.") % [who, all]
