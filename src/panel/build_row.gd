class_name BuildRow
extends PanelLayer
## What the leader has learned and carries: four places for attacks, two for helpers, five for items. Each one is lit in
## the colour of its type and has a bar that says how far it is trained. The number on an attack is its damage per second.

const _BAR: float = 3.0
const _GOLD: Color = Color("f2ce55")

var attack_places: int = 4
var helper_places: int = 2
var item_places: int = 5

var _item_places: int = 5
var _helper_places: int = 2
var _damage: PackedInt32Array = []
var _slots: Array[AttackSlot] = []
var _helpers: Array[AttackSlot] = []
var _items: Dictionary[StatUpgrade, int] = {}


func show_build(slots: Array[AttackSlot], items: Dictionary[StatUpgrade, int], damage: PackedInt32Array = []) -> void:
	_damage = damage
	_slots = slots
	_items = items
	_item_places = maxi(item_places, items.size()) # a mega stone comes on top
	queue_redraw()


func show_helpers(helpers: Array[Helper]) -> void:
	_helpers.assign(helpers.map(func(helper: Helper) -> AttackSlot: return helper.slot))
	_helper_places = maxi(helper_places, helpers.size()) # rounds that were saved before 1.1.3 can have three
	queue_redraw()


func _draw() -> void:
	Slant.fill(self, Rect2(plan.build.position - Vector2(0, PanelPlan.GAP), plan.build.size + Vector2(0, 2.0 * PanelPlan.GAP)), ramp[Ramp.DEEP])
	Slant.fill(self, plan.build, ramp[Ramp.INK])
	var places: Array[Rect2] = plan.places(attack_places, _helper_places, _item_places)
	for i: int in attack_places:
		if i < _slots.size():
			_draw_place(places[i], _slots[i].attack.icon, _slots[i].attack.type, _slots[i].level, _slots[i].attack.levels.size())
			if i < _damage.size():
				_draw_number(places[i], _damage[i])
		else:
			_draw_empty(places[i])
	for i: int in _helper_places:
		var at: Rect2 = places[attack_places + i]
		if i < _helpers.size():
			var slot: AttackSlot = _helpers[i]
			_draw_place(at, null, slot.attack.type, slot.level, slot.attack.levels.size())
			Herd.paint(self, slot.helper.number, 0, false, _middle(at) + Vector2(0, 13), Color(0, 0, 0, 0), slot.helper.shiny)
		else:
			_draw_empty(at)
	var held: Array[StatUpgrade] = _items.keys()
	for i: int in _item_places:
		var at: Rect2 = places[attack_places + _helper_places + i]
		if i < held.size():
			_draw_place(at, held[i].icon, -1, _items[held[i]], held[i].most_levels)
		else:
			_draw_empty(at)


func _draw_empty(at: Rect2) -> void:
	Slant.fill(self, at, ramp[Ramp.SHADE].lerp(ramp[Ramp.INK], 0.45))


func _draw_place(at: Rect2, icon: Texture2D, type: int, level: int, most: int) -> void:
	var is_full: bool = level >= most
	Slant.fill(self, at, Ramp.of(type as PokeType.Kind)[Ramp.DEEP] if type >= 0 else ramp[Ramp.SHADE])
	var bar: Rect2 = Rect2(at.position.x, at.end.y + 1.0, at.size.x, _BAR)
	Slant.fill(self, bar, ramp[Ramp.SHADE])
	Slant.fill(self, Rect2(bar.position, Vector2(roundf(bar.size.x * level / maxi(1, most)), _BAR)), _GOLD if is_full else ramp[Ramp.LIGHT])
	if icon:
		var sheet: AtlasTexture = icon as AtlasTexture
		var source: Rect2 = sheet.region if sheet else Rect2(Vector2.ZERO, icon.get_size())
		Slant.picture(self, sheet.atlas if sheet else icon, source, _middle(at) - source.size * 0.5, Slant.quad(at))


## On a dark strip along the lower edge, so that it can be read on every icon.
func _draw_number(at: Rect2, value: int) -> void:
	var text: String = str(value) if value < 1000 else "%dk" % roundi(value / 1000.0) if value < 1000000 else "%dM" % floori(value / 1000000.0)
	Slant.fill(self, Rect2(at.position.x, at.end.y - 9.0, at.size.x, 9.0), ramp[Ramp.INK])
	var u: float = at.get_center().x - Lettering.width(Lettering.FINE, text) * 0.5
	Lettering.write(self, Lettering.FINE, Slant.to_screen(u, at.end.y).floor(), text, ramp[Ramp.GLOW])


func _middle(at: Rect2) -> Vector2:
	return Slant.to_screen(at.get_center().x, at.get_center().y)
