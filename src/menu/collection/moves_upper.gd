class_name MovesUpper
extends SectionUpper
## The attacks a species can have, in the order it learns them, some at a time. Behind them those it has learned from a TM. Those it has not used in a round yet are shadows.

const _WINDOW: Vector2 = Vector2(32, 26)
const _BY_MACHINE: int = -1 # in place of a level
const _MOST_DOTS: int = 6 # beyond that the part is written as a number

var moves: Array[LearnedMove] = []
var part: int = 0

var _ranks: Dictionary[String, MoveMastery.Rank] = {}


func _init(profile: Profile, number: int, shiny: bool, which_part: int = 0) -> void:
	super(profile, number, shiny, Say.text("ATTACKEN"))
	moves = list_of(known)
	part = which_part
	for learned: LearnedMove in moves:
		_ranks[learned.move.key] = profile.move_rank(learned.move.key)


static func list_of(entry: DexEntry) -> Array[LearnedMove]:
	var all: Array[LearnedMove] = AttackBook.possible(entry.record()).duplicate()
	for key: String in MachineBook.of(entry.record()):
		if key in entry.moves and not all.any(func(learned: LearnedMove) -> bool: return learned.move.key == key):
			all.append(LearnedMove.new(_BY_MACHINE, SpeciesBook.move(key)))
	return all


## "3 von 14"
static func count_of(entry: DexEntry) -> String:
	var all: Array[LearnedMove] = list_of(entry)
	return Say.text("%d von %d") % [all.filter(func(learned: LearnedMove) -> bool: return learned.move.key in entry.moves).size(), all.size()]


static func per_part(high: float) -> int:
	return 5 if high >= 260.0 else 4


static func parts(entry: DexEntry, high: float) -> int:
	return maxi(1, ceili(float(list_of(entry).size()) / per_part(high)))


func draw_section(on: CanvasItem) -> void:
	var count: int = per_part(size.y)
	var pitch: float = minf(36.0, floorf((size.y - 14.0 - top()) / (count - 0.65)))
	for i: int in mini(count, moves.size() - part * count):
		_draw_move(on, moves[part * count + i], Vector2(_title_at().x, top() + 4.0 + i * pitch), arrival(0.03 + PACE * i, 0.25))
	var all: int = parts(known, size.y)
	if all > 1: # which part this is
		var from: Vector2 = Slant.to_plane(_title_at() + Vector2(Lettering.width(Lettering.MEDIUM if is_wide() else Lettering.SMALL, poster.kicker) + 12.0, -14.0 if is_wide() else -10.0))
		if all > _MOST_DOTS:
			Lettering.write(on, Lettering.SMALL, Slant.to_screen(from.x, from.y + 9.0).floor(), "%d/%d" % [part + 1, all], ramp[Ramp.LIGHT])
			return
		for i: int in all:
			Slant.fill(on, Rect2(from + Vector2(i * 13.0, 0), Vector2(9, 7)), ramp[Ramp.LIGHT] if i == part else ramp[Ramp.DEEP])


func _draw_move(on: CanvasItem, learned: LearnedMove, at: Vector2, shown: float) -> void:
	var attack: AttackData = AttackBook.for_move(learned.move)
	var is_open: bool = learned.move.key in known.moves
	var light: PackedColorArray = Ramp.of(attack.type)
	at.x -= roundf(14.0 * (1.0 - shown))
	var level: String = Say.text("TM") if learned.level == _BY_MACHINE else Say.text("LV. %d") % maxi(1, learned.level)
	if is_wide():
		Lettering.write(on, Lettering.SMALL, at + Vector2(0, 1), level, ramp[Ramp.LIGHT])
		at += Vector2(50.0, -4.0)
	else:
		Lettering.write_right(on, Lettering.SMALL, Vector2(size.x - 10.0, at.y + 1.0 - floorf((size.x - 10.0) * Slant.RISE)), level, ramp[Ramp.LIGHT])
	var window: Rect2 = Rect2(Slant.to_plane(at + Vector2(0, -13)), _WINDOW)
	Slant.fill(on, window, light[Ramp.DEEP])
	if attack.icon:
		var middle: Vector2 = Slant.to_screen(window.get_center().x, window.get_center().y)
		Slant.picture(on, attack.icon, Rect2(Vector2.ZERO, attack.icon.get_size()), (middle - Sheet.body(attack.icon).get_center()).round(),
				Slant.quad(window), Color(0, 0, 0, 0) if is_open else Color(light[Ramp.INK], 1.0))
	Slant.fill(on, Rect2(window.position.x, window.end.y, window.size.x, 2.0), light[Ramp.LIGHT if is_open else Ramp.MID])
	if is_open:
		RankMark.paint(on, window, _ranks[learned.move.key])
	at += Vector2(40.0, -3.0)
	if not is_open:
		Lettering.write(on, Lettering.SMALL, at, "???", ramp[Ramp.LIGHT].lerp(ramp[Ramp.INK], 0.3), Color(0, 0, 0, 0), 1, shown)
		Lettering.write(on, Lettering.TEXT, at + Vector2(1, 13), PokeType.title(attack.type), light[Ramp.MID].lerp(light[Ramp.LIGHT], 0.4))
		MoveTag.paint_behind(on, at + Vector2(1, 13), Lettering.width(Lettering.TEXT, PokeType.title(attack.type)) + 8.0, attack.category())
		return
	Lettering.write(on, Lettering.SMALL, at, attack.title.to_upper(), ramp[Ramp.GLOW], Color(0, 0, 0, 0), 1, shown)
	var behind: float = Lettering.width(Lettering.SMALL, attack.title.to_upper()) + 8.0
	var room: float = (edge(at.y) if is_wide() else size.x - 10.0 - Lettering.width(Lettering.SMALL, level) - 8.0) - at.x - behind
	MoveTag.paint_behind(on, at + Vector2(0, -1), behind, attack.category(), MoveTag.width(attack.category()) > room)
	var about: String = attack.text
	if Lettering.width(Lettering.TEXT, about) > edge(at.y + 13.0) - at.x:
		about = about.get_slice(". ", 0).trim_suffix(".") + "."
	Lettering.write(on, Lettering.TEXT, at + Vector2(1, 13), about, light[Ramp.LIGHT])
