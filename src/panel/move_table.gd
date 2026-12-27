class_name MoveTable
extends PanelLayer
## Takes the place of the stick for those who play with a real one: every attack in a row of its own, with its level, whether it is
## physical or special, its damage per second, and its share of all damage of this round.

const _TICK: float = 8.0 # pixels from one tick of the level to the next
const _PER_SECOND: String = "/s"
const _GOLD: Color = Color("f2ce55")

var _slots: Array[AttackSlot] = []
var _damage: PackedInt32Array = []
var _shares: PackedFloat32Array = []


func show_build(slots: Array[AttackSlot], damage: PackedInt32Array) -> void:
	_slots = slots
	_damage = damage
	queue_redraw()


## In the order of the attacks.
func show_shares(shares: PackedFloat32Array) -> void:
	_shares = shares
	queue_redraw()


func _draw() -> void:
	for i: int in plan.table.size():
		if i < _slots.size():
			_draw_move(i, _slots[i])
		else:
			Slant.fill(self, plan.table[i], ramp[Ramp.SHADE].lerp(ramp[Ramp.INK], 0.7))


func _draw_move(i: int, slot: AttackSlot) -> void:
	var row: Rect2 = plan.table[i]
	var light: PackedColorArray = Ramp.of(slot.attack.type)
	Slant.fill(self, row, light[Ramp.SHADE].lerp(light[Ramp.INK], 0.5))
	var window: Rect2 = Rect2(row.position, Vector2(row.size.y, row.size.y))
	Slant.fill(self, window, light[Ramp.DEEP])
	var used: Rect2 = Sheet.body(slot.attack.icon)
	Slant.picture(self, slot.attack.icon, Rect2(Vector2.ZERO, slot.attack.icon.get_size()),
			(Slant.to_screen(window.get_center().x, window.get_center().y) - used.get_center()).round(), Slant.quad(window))
	var from: float = window.end.x + 7.0
	var to: float = row.end.x - 6.0
	var line: float = row.position.y + 12.0
	Lettering.write(self, title_font(slot.attack.title, plan), Slant.to_screen(from, line).floor(), slot.attack.title.to_upper(), light[Ramp.GLOW])
	if i < _damage.size():
		var end: Vector2 = Slant.to_screen(to, line).floor()
		Lettering.write_right(self, Lettering.FINE, end, _PER_SECOND, light[Ramp.LIGHT])
		var wide: float = Lettering.width(Lettering.FINE, _PER_SECOND)
		Lettering.write_right(self, Lettering.SMALL, end + Vector2(-wide, wide * Slant.RISE), LocalText.count(_damage[i]), light[Ramp.LIGHT])
	var low: float = row.end.y - 7.0
	var most: int = slot.attack.levels.size()
	for tick: int in most:
		Slant.fill(self, Rect2(from + tick * _TICK, low, _TICK - 2.0, 4.0), (_GOLD if slot.level >= most else light[Ramp.LIGHT]) if tick < slot.level else light[Ramp.DEEP])
	var share: float = _shares[i] if i < _shares.size() else 0.0
	var category: MoveRecord.Category = slot.attack.category()
	MoveTag.paint(self, from + most * _TICK + 4.0, row.end.y - 2.0, category, true)
	var bar: Rect2 = Rect2(from + most * _TICK + 10.0 + MoveTag.width(category, true), low, 0.0, 4.0)
	bar.size.x = maxf(0.0, to - 30.0 - bar.position.x)
	Slant.fill(self, bar, light[Ramp.INK])
	Slant.fill(self, Rect2(bar.position, Vector2(roundf(bar.size.x * clampf(share, 0.0, 1.0)), bar.size.y)), light[Ramp.LIGHT])
	Lettering.write_right(self, Lettering.FINE, Slant.to_screen(to, row.end.y - 2.0).floor(), LocalText.percent(share), Ramp.pale(ramp))


## Pixels between the picture and the damage.
static func room(on: PanelPlan) -> float:
	var row: Rect2 = on.table[0]
	return (row.size.x - row.size.y - 13.0) / (1.0 - Slant.LEAN * Slant.RISE) - Lettering.width(Lettering.SMALL, "999") - Lettering.width(Lettering.FINE, _PER_SECOND) - 20.0


static func title_font(title: String, on: PanelPlan) -> FontFile:
	return Lettering.SMALL if Lettering.width(Lettering.SMALL, title.to_upper()) <= room(on) else Lettering.FINE
