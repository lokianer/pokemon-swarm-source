class_name DamageUpper
extends NumberUpper
## The attacks that did the most damage in all rounds together, as bars in the light of their types.

const _MOST: int = 6
const _WINDOW: Vector2 = Vector2(30, 24)

var moves: Array[MoveRecord] = []
var damage: Dictionary[String, float] = {}


func _init(profile: Profile) -> void:
	moves = profile.numbers.strongest_moves(_MOST)
	damage = profile.numbers.damage_by_move
	super(profile, performer(profile), Say.text("STÄRKSTE ATTACKE"), moves[0].title.to_upper() if not moves.is_empty() else Say.text("NOCH KEINE"))


## The newest of the own ones that knows the strongest attack, else whoever led last.
static func performer(profile: Profile) -> int:
	var owned: Array[int] = profile.owned()
	for strongest: MoveRecord in profile.numbers.strongest_moves(1):
		for i: int in range(owned.size() - 1, -1, -1):
			if SpeciesBook.record(owned[i]).moves.any(func(learned: LearnedMove) -> bool: return learned.move == strongest):
				return owned[i]
	return profile.partner()


func draw_section(on: CanvasItem) -> void:
	if moves.is_empty():
		draw_nothing(on, Say.text("Noch kein Schaden."))
		return
	var pitch: float = floorf(minf(32.0, (size.y - 10.0 - top()) / (_MOST - 0.4)))
	var room: float = edge(top() + _MOST * pitch) - _title_at().x - 40.0
	for i: int in moves.size():
		_draw_attack(on, moves[i], Vector2(_title_at().x, top() + 4.0 + i * pitch), room, i)


func _draw_attack(on: CanvasItem, move: MoveRecord, at: Vector2, room: float, place: int) -> void:
	var attack: AttackData = AttackBook.for_move(move)
	var light: PackedColorArray = Ramp.of(move.type)
	var window: Rect2 = Rect2(Slant.to_plane(at + Vector2(0, -13)), _WINDOW)
	Slant.fill(on, window, light[Ramp.DEEP])
	if attack.icon:
		var middle: Vector2 = Slant.to_screen(window.get_center().x, window.get_center().y)
		Slant.picture(on, attack.icon, Rect2(Vector2.ZERO, attack.icon.get_size()), (middle - Sheet.body(attack.icon).get_center()).round(), Slant.quad(window))
	RankMark.paint(on, window, MoveMastery.rank_of(damage[move.key]))
	var share: float = arrival(0.05 + PACE * place, 0.6)
	var beside: Vector2 = at + Vector2(36, -3)
	Lettering.write(on, Lettering.TEXT, beside, move.title, Ramp.pale(ramp))
	var corner: Vector2 = Slant.to_plane(beside + Vector2(0, 4))
	Slant.fill(on, Rect2(corner, Vector2(room, 7)), ramp[Ramp.SHADE])
	Slant.fill(on, Rect2(corner, Vector2(maxf(2.0, roundf(room * damage[move.key] / damage[moves[0].key] * share)), 7)), light[Ramp.MID])
	Slant.fill(on, Rect2(corner, Vector2(maxf(2.0, roundf(room * damage[move.key] / damage[moves[0].key] * share)), 2)), light[Ramp.LIGHT])
	Lettering.write_right(on, Lettering.TEXT, beside + Vector2(room, -room * Slant.RISE), LocalText.count(roundi(damage[move.key] * share)), ramp[Ramp.GLOW])
