class_name RecordsUpper
extends NumberUpper
## The five best marks, with whoever led and the day they fell.

var records: Array[PlayerRecord] = []


func _init(profile: Profile) -> void:
	records = profile.numbers.records()
	super(profile, holder(profile), Say.text("REKORDE"), Say.text("%d VON %d") % [records.filter(is_there).size(), records.size()])


## Who holds the newest one.
static func holder(profile: Profile) -> int:
	var newest: PlayerRecord = profile.numbers.highest_level
	for record: PlayerRecord in profile.numbers.records():
		if record.at > newest.at:
			newest = record
	return newest.leader if FamilyBook.exists(newest.leader) else profile.partner()


static func is_there(record: PlayerRecord) -> bool:
	return record.value > 0


func draw_section(on: CanvasItem) -> void:
	var above: float = top() - 12.0
	var pitch: float = floorf(minf(38.0, (size.y - 4.0 - above) / records.size()))
	for i: int in records.size():
		_draw_record(on, records[i], above + i * pitch, pitch - 3.0, i)


## A band across the surface. `y` is its upper edge on the plane.
func _draw_record(on: CanvasItem, record: PlayerRecord, y: float, high: float, place: int) -> void:
	var is_here: bool = is_there(record)
	var end: float = edge(y + high) + (y + high) * Slant.LEAN + 4.0 - roundf(60.0 * (1.0 - arrival(0.03 + PACE * place, 0.32)))
	Slant.fill(on, Rect2(-200, y, end + 200.0, high), ramp[Ramp.SHADE] if is_here else ramp[Ramp.SHADE].lerp(ramp[Ramp.INK], 0.6))
	var left: float = _title_at().x
	var middle: float = y + high * 0.5 - left * Slant.RISE
	var word: Color = Ramp.pale(ramp) if is_here else ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.4)
	if is_here and FamilyBook.exists(record.leader) and WalkingSheets.has(SpeciesBook.generation_of(record.leader)):
		Herd.paint(on, record.leader, 0, false, Vector2(left + 12.0, y + high - 2.0 - left * Slant.RISE).round())
	var value: String = record.value_text().to_upper() if is_here else ""
	var value_at: float = edge(y + high) - 10.0
	var room: float = value_at - Lettering.width(Lettering.MEDIUM, value) - left - 42.0
	var font: FontFile = Lettering.TEXT if Lettering.width(Lettering.TEXT, record.title()) < room else Lettering.FINE
	Lettering.write(on, font, Vector2(left + 32.0, middle - 1.0 - 32.0 * Slant.RISE).round(), record.title(), word)
	Lettering.write(on, Lettering.FINE, Vector2(left + 32.0, middle + 10.0 - 32.0 * Slant.RISE).round(),
			Say.text("%s, Runde %d") % [record.day_text(), record.round_number] if is_here else Say.text("Noch offen"), ramp[Ramp.LIGHT] if is_here else word)
	Lettering.write_right(on, Lettering.MEDIUM, Vector2(value_at, y + high * 0.5 + 7.0 - value_at * Slant.RISE), value, ramp[Ramp.GLOW])
