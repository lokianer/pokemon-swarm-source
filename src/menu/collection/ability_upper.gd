class_name AbilityUpper
extends SectionUpper
## The ability of a family and what it does.


func _init(profile: Profile, number: int, shiny: bool) -> void:
	super(profile, number, shiny, Say.text("FÄHIGKEIT"))


func draw_section(on: CanvasItem) -> void:
	var ability: AbilityBook.Ability = AbilityBook.of(known.number)
	var left: float = _title_at().x
	Lettering.write(on, Lettering.MEDIUM, Vector2(left, top() + 8.0), ability.title.to_upper(), ramp[Ramp.LIGHT], Color(0, 0, 0, 0), 1, arrival(0.05, 0.25))
	draw_sentences(on, top() + 28.0, [ability.text(), Say.text("Wirkt, wenn dieses Pokémon anführt.")])
