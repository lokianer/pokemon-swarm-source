class_name NaturesUpper
extends SectionUpper
## One nature of a Pokémon: what it does, and whether it can be chosen.

var _nature: NatureBook.Nature
var _title: String
var _sentences: Array[String] = []


## `hearts`: so many of friendship this nature takes.
func _init(profile: Profile, number: int, shiny: bool, key: String, hearts: int = 0) -> void:
	super(profile, number, shiny, Say.text("WESEN"))
	_nature = NatureBook.find(key)
	_title = NatureBook.title_of(key)
	_sentences.append(_nature.text() + "." if _nature else Say.text("Keine Änderung") + ".")
	if key == known.nature:
		_sentences.append(Say.text("Ausgewählt") + ".")
	elif hearts > known.hearts():
		_sentences.append(Say.text("Ab Freundschaft %d, nach %s als Anführer.") % [hearts,
				LocalText.many(GrowthRules.values().heart_rounds[hearts - 1], Say.text("Runde"), Say.text("Runden"))])
	_sentences.append(Say.text("%d von %d Wesen frei.") % [profile.natures(number).size(), profile.all_natures(number).size()])


func is_wide() -> bool:
	return size.x >= 340.0


func draw_section(on: CanvasItem) -> void:
	Lettering.write(on, Lettering.MEDIUM, Vector2(_title_at().x, top() + 8.0), _title.to_upper(), ramp[Ramp.LIGHT], Color(0, 0, 0, 0), 1, arrival(0.05, 0.25))
	draw_sentences(on, top() + 28.0, _sentences)
