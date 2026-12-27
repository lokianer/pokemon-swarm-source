class_name PastUpper
extends SectionUpper
## What the player and a species have been through together, or how often they have met.

var facts: Array[Fact] = []
var origin: Array[String] = []


func _init(profile: Profile, number: int, shiny: bool) -> void:
	super(profile, number, shiny, Say.text("BILANZ"))
	if known.state == DexEntry.State.OWNED:
		facts = [Fact.new(known.rounds, LocalText.noun(known.rounds, Say.text("Runde gespielt"), Say.text("Runden gespielt"))), Fact.new(known.best_level, Say.text("Bestes Level")),
			Fact.new(known.defeated_as_leader, Say.text("Gegner besiegt")), Fact.new(known.bosses, LocalText.noun(known.bosses, Say.text("Boss besiegt"), Say.text("Bosse besiegt")))]
		origin = [known.origin_text() + "."]
		if known.hearts() > 0:
			origin.append(Say.text("Freundschaft %d von 5.") % known.hearts())
		if known.day_text() != "":
			origin.append(Say.text("Erhalten am %s.") % known.day_text())
		return
	poster.kicker = Say.text("GESEHEN")
	facts = [Fact.new(known.defeated_alone, Say.text("Besiegt"))]
	if known.defeated != known.defeated_alone:
		facts.append(Fact.new(known.defeated, Say.text("Familie gesamt")))
	origin = [known.how]
	poster.share = SpeciesUpper.way(profile, number)


## For the entry on the lower screen.
static func short(entry: DexEntry) -> String:
	if entry.state == DexEntry.State.OWNED:
		return Say.text("%s, Level %d") % [LocalText.many(entry.rounds, Say.text("Runde"), Say.text("Runden")), entry.best_level] if entry.rounds > 0 else Say.text("Noch keine Runde")
	return Say.text("%s besiegt") % LocalText.count(entry.defeated_alone) if entry.defeated_alone > 0 else Say.text("Nie besiegt")


func draw_section(on: CanvasItem) -> void:
	var below: float = draw_sentences(on, draw_tiles(on, facts), origin)
	if poster.share >= 0.0:
		draw_bar(on, Vector2(_title_at().x, below - 5.0), 160.0, poster.share * arrival(0.1, 0.55))
