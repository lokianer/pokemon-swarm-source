class_name FindsUpper
extends NumberUpper
## What came along on the way. Beside it stands the newest shiny one, or simply the newest.

var facts: Array[Fact] = []


func _init(profile: Profile) -> void:
	var numbers: PlayerNumbers = profile.numbers
	super(profile, treasure(profile), Say.text("GEFANGEN"), Say.text("%d VON %d") % [profile.owned().size(), SpeciesBook.numbers_up_to(profile.open_generation()).size()])
	facts = [Fact.new(numbers.eggs, LocalText.noun(numbers.eggs, Say.text("Ei ausgebrütet"), Say.text("Eier ausgebrütet"))),
			Fact.new(numbers.evolutions, LocalText.noun(numbers.evolutions, Say.text("Entwicklung"), Say.text("Entwicklungen"))),
		Fact.new(numbers.legends, LocalText.noun(numbers.legends, Say.text("Legende"), Say.text("Legenden"))), Fact.new(numbers.shinies,
				LocalText.noun(numbers.shinies, Say.text("Schillerndes"), Say.text("Schillernde")))]


## Whom the player likes to show, 0 if there is nobody.
static func treasure(profile: Profile) -> int:
	var owned: Array[int] = profile.owned()
	for i: int in range(owned.size() - 1, -1, -1):
		if profile.is_shiny(owned[i]):
			return owned[i]
	return owned[-1] if not owned.is_empty() else 0


func draw_section(on: CanvasItem) -> void:
	draw_tiles(on, facts)
