class_name Goal
extends RefCounted
## Something the player can reach soon, with everything the button "Los" needs. Ask Profile.goals() for them.

enum Kind {
	CARD, ## A mark of the nest is waiting to be opened. Leads to the nest, not into a round.
	NEST, ## The next mark.
	EVOLVE, ## An owned Pokémon can become a missing one in a round.
	EGG, ## Enemies until an egg is ready.
	LEGEND, ## Fights until a legend joins.
}

var kind: Kind = Kind.EGG
## One German sentence: "Noch 1.324 Gegner bis zum Ei von Dratini."
var sentence: String = ""
## National number for the picture. 0 for the nest.
var number: int = 0
## How much is done, 0 to 1.
var share: float = 0.0
## About how many rounds it takes, for the order.
var rounds: float = 1.0
## The player pinned this species, or it is on the way to it.
var is_pinned: bool = false
## Where to play and who leads: Profile.setup_for(goal.leader, goal.arena, goal.number).
var arena: StringName = &""
var leader: int = 0


## What has to happen next so that this species joins. For a species whose turn it is: see Collection.next_step_to().
static func sentence_for(collection: Collection, species: int) -> String:
	var who: String = SpeciesBook.record(species).title
	var before: int = SpeciesBook.record(species).evolves_from
	match collection.way_to(species):
		FamilyBook.Way.EGG:
			if collection.is_ready(species):
				return Say.text("Ei von %s bereit. Es fehlt eine Marke im Nest.") % who
			var left: int = collection.price(species) - collection.defeated_of_family(species)
			return Say.text("Noch %s Gegner bis zum Ei von %s.") % [LocalText.count(left), who]
		FamilyBook.Way.LEGEND:
			if not collection.is_called(species):
				return collection.hints().call_text(species)
			return Say.text("Noch %s gegen %s.") % [LocalText.many(collection.fights_left(species), Say.text("Kampf"), Say.text("Kämpfe")), who]
		FamilyBook.Way.LEVEL:
			return Say.text("%s entwickelt sich ab Level %d zu %s.") % [SpeciesBook.record(before).title, EvolutionThing.new(before, species).evolution().level, who]
		FamilyBook.Way.FRIENDSHIP:
			var left: int = GrowthRules.values().rounds_to_evolve(collection.rounds_led(before))
			if left == 0 or collection.is_in_bag(species):
				return Say.text("%s entwickelt sich in der nächsten Runde zu %s.") % [SpeciesBook.record(before).title, who]
			return Say.text("Noch %s mit %s bis zu %s.") % [LocalText.many(left, Say.text("Runde"), Say.text("Runden")), SpeciesBook.record(before).title, who]
		FamilyBook.Way.THING:
			var thing: String = EvolutionThing.new(before, species).title()
			if collection.is_in_bag(species):
				return Say.text("Spiele mit %s. Durch „%s“ wird es zu %s.") % [SpeciesBook.record(before).title, thing, who]
			return Say.text("%s braucht „%s“ aus dem Nest für %s.") % [SpeciesBook.record(before).title, thing, who]
	return ""
