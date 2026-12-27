class_name NaturesUpper
extends SectionUpper
## The natures that a Pokémon can choose from, and the ability of its family.

var keys: PackedStringArray = [""]


func _init(profile: Profile, number: int, shiny: bool) -> void:
	super(profile, number, shiny, Say.text("WESEN"))
	keys.append_array(profile.natures(number))


func draw_section(on: CanvasItem) -> void:
	var pitch: float = floorf(minf(27.0, (size.y - 34.0 - top()) / keys.size()))
	var left: float = _title_at().x
	for i: int in keys.size():
		var y: float = top() - 12.0 + i * pitch
		var is_chosen: bool = keys[i] == known.nature
		var nature: NatureBook.Nature = NatureBook.find(keys[i])
		var shown: float = arrival(0.03 + PACE * i, 0.3)
		if is_chosen:
			Slant.fill(on, Rect2(-200.0, y, 200.0 + edge(y + pitch) + (y + pitch) * Slant.LEAN + 4.0 - roundf(40.0 * (1.0 - shown)), pitch - 2.0), ramp[Ramp.SHADE])
		var at: Vector2 = Vector2(left, y + pitch * 0.5 + 4.0 - left * Slant.RISE)
		Lettering.write(on, Lettering.TEXT, at.round(), NatureBook.title_of(keys[i]), ramp[Ramp.GLOW] if is_chosen else Ramp.pale(ramp), Color(0, 0, 0, 0), 1, shown)
		Lettering.write(on, Lettering.FINE, Vector2(left + 58.0, at.y - 58.0 * Slant.RISE).round(), nature.text() if nature else Say.text("Keine Änderung"),
				ramp[Ramp.GLOW] if is_chosen else ramp[Ramp.LIGHT], Color(0, 0, 0, 0), 1, shown)
	if keys.size() <= GrowthRules.values().heart_rounds.size():
		Lettering.write(on, Lettering.FINE, Vector2(left, top() + 2.0 + keys.size() * pitch).round(), Say.text("Ein weiteres Wesen je Freundschaftsherz."), ramp[Ramp.LIGHT])
