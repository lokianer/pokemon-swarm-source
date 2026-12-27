class_name RaceUpper
extends NumberUpper
## The five species that were defeated most, as a race. The longer the trail behind a runner, the more of them.

const _RUN: float = 0.9 # seconds until the last one has arrived

var most: Array[DexEntry] = []


func _init(profile: Profile) -> void:
	most = profile.most_defeated(5)
	super(profile, most[0].number if not most.is_empty() else 0, Say.text("AM HÄUFIGSTEN BESIEGT"),
			SpeciesUpper.capitals(most[0].record().title) if not most.is_empty() else Say.text("NOCH NIEMAND"))
	are_words_moving = not most.is_empty()


func draw_section(on: CanvasItem) -> void:
	if most.is_empty():
		draw_nothing(on, Say.text("Noch kein Pokémon besiegt."))
		return
	var pitch: float = floorf((size.y - 8.0 - top()) / (most.size() - 0.3))
	for i: int in most.size():
		_draw_lane(on, most[i], i, Vector2(_title_at().x, top() + 2.0 + i * pitch))


func _draw_lane(on: CanvasItem, foe: DexEntry, place: int, at: Vector2) -> void:
	var light: PackedColorArray = Ramp.of(foe.record().types[0])
	var room: float = edge(size.y) - at.x - 72.0
	var share: float = arrival(0.05 + place * 0.06, _RUN)
	var long: float = roundf(room * float(foe.defeated_alone) / most[0].defeated_alone * share)
	var corner: Vector2 = Slant.to_plane(at)
	Slant.fill(on, Rect2(corner, Vector2(long, 9)), light[Ramp.DEEP])
	Slant.fill(on, Rect2(corner, Vector2(long, 3)), light[Ramp.MID])
	for k: int in 6: # dashes that fly past: it still runs
		var along: float = long - fposmod(age * 90.0 + k * 53.0, maxf(long, 1.0))
		Slant.fill(on, Rect2(corner + Vector2(along, 4.0 + (k % 2) * 2.0), Vector2(minf(14.0, long - along), 1.0)), light[Ramp.LIGHT])
	Lettering.write(on, Lettering.TEXT, at + Vector2(2, -3), foe.record().title, light[Ramp.LIGHT])
	var its_name: float = Lettering.width(Lettering.TEXT, foe.record().title)
	var head: Vector2 = Slant.to_screen(corner.x + maxf(long + 9.0, its_name + 16.0), corner.y + 9.0) # never in front of the name
	if WalkingSheets.has(foe.record().generation):
		Herd.paint(on, foe.number, 3, fmod(age * 7.0 + place, 2.0) >= 1.0, head)
	Lettering.write(on, Lettering.MEDIUM, (head + Vector2(16, -1)).round(), LocalText.count(roundi(foe.defeated_alone * share)), ramp[Ramp.GLOW])
