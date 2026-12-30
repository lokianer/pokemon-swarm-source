class_name SumsUpper
extends NumberUpper
## Everything together: the sums that only grow.

var facts: Array[Fact] = []


func _init(profile: Profile) -> void:
	var numbers: PlayerNumbers = profile.numbers
	super(profile, profile.partner(), Say.text("GEGNER BESIEGT"), LocalText.count(numbers.defeated))
	facts = [Fact.new(numbers.rounds, LocalText.noun(numbers.rounds, Say.text("Runde gespielt"), Say.text("Runden gespielt"))),
			Fact.new(numbers.seconds, Say.text("Spielzeit"), hours(numbers.seconds)),
		Fact.new(numbers.bosses, LocalText.noun(numbers.bosses, Say.text("Boss besiegt"), Say.text("Bosse besiegt"))), Fact.new(numbers.levels, Say.text("Level fürs Nest")),
		Fact.new(profile.purse.coins, Say.text("Münzen")),
		Fact.new(profile.trainer_id().to_int(), Say.text("Trainer-ID"), profile.trainer_id())]


## "6:06"
static func hours(seconds: int) -> String:
	return "%d:%02d" % [floori(seconds / 3600.0), floori(seconds / 60.0) % 60]


func draw_section(on: CanvasItem) -> void:
	draw_tiles(on, facts)
