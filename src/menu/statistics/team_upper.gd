class_name TeamUpper
extends FamilyUpper
## The three of the own ones that did the most as leaders, side by side in the light of their types.


func _init(profile: Profile) -> void:
	var best: Array[int] = strongest(profile)
	super(profile, best[0] if not best.is_empty() else 1, not best.is_empty() and profile.is_shiny(best[0]))
	members.clear()
	for number: int in best:
		var entry: DexEntry = profile.entry(number)
		var one: Member = Member.new()
		one.number = number
		one.is_owned = true
		one.is_met = true
		one.is_shiny = entry.shiny
		one.word = Say.text("%s besiegt") % LocalText.count(entry.defeated_as_leader)
		members.append(one)
	poster.kicker = Say.text("MEISTE SIEGE")
	poster.is_secret = best.is_empty()
	if best.is_empty():
		poster.headline = Say.text("NOCH NIEMAND")


## By what was defeated while they led, only those who did lead.
static func strongest(profile: Profile, most: int = 3) -> Array[int]:
	var worth: Dictionary[int, Vector2i] = {}
	for number: int in profile.owned():
		var entry: DexEntry = profile.entry(number)
		if entry.rounds > 0:
			worth[number] = Vector2i(entry.defeated_as_leader, entry.best_level)
	var all: Array[int] = worth.keys()
	all.sort_custom(func(a: int, b: int) -> bool: return worth[a] > worth[b] if worth[a] != worth[b] else a < b)
	return all.slice(0, most)


func draw_section(on: CanvasItem) -> void:
	if members.is_empty():
		draw_sentences(on, top(), [Say.text("Noch keine Runde gespielt.")])
	else:
		super(on)
