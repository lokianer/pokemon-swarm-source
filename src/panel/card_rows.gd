class_name CardRows
extends PanelLayer
## The cards after a new level, one below the other over the whole width. The whole row can be tapped; with the stick one of
## them is marked. What sort of card it is shows at a glance: the tag above the name says whether something is new, gets
## better, or takes the place of something else, whose name stands there and whose picture is crossed out. The ticks below a picture say how
## far it is trained.

signal chosen(index: int)
signal marked_another
signal redraw_wanted
signal back_wanted
signal locked(index: int)

const _LOCK: float = 0.3 # seconds in which a new hand cannot be chosen by accident
const _ARRIVAL: float = 0.22
const _AFTER: float = 0.045 # each row comes a little later
const _FROM: float = 60.0 # pixels
const _LIGHT: float = 80.0 # length of the light that runs along the marked row
const _SPEED: float = 150.0
const _LARGE: int = 32 # icons up to this size are shown twice as large
const _FRAME: float = 64.0
const _BUTTONS: int = 3
const _GOLD: Color = Color("f2ce55")
const _RED: Color = Color("ff5c5c")
const _TAGS: Dictionary[Card.Change, Color] = {
	Card.Change.NEW: _GOLD, Card.Change.BETTER: Color("6fdc7c"), Card.Change.AT_ONCE: Color("7cc7ff"),
	Card.Change.AS_IT_IS: Color("c9b8a8"), Card.Change.FUSED: Color("d79bff"), Card.Change.CURSED: Color("ff5c8a"),
	Card.Change.FORGOTTEN: Color("ff7a5c"),
}

var cards: Array[Card] = []
## How often two of the buttons over the picture of the leader still work. The third one goes a step back. With a question
## that has no such step the leader can be seen.
var redraws: int = 0
var locks: int = 0
## The next card that is chosen gets locked instead.
var is_locking: bool = false
var marked: int = 0

var _words: Array[CardWords] = []
var _age: float = 0.0
var _finger: int = -1
var _held: int = -1
var _held_button: int = -1


func deal(hand: Array[Card]) -> void:
	cards = hand
	plan.divide(cards.size())
	marked = 0
	is_locking = false
	_age = 0.0
	_let_go()
	_write()


func lay_out(new_plan: PanelPlan, new_ramp: PackedColorArray) -> void:
	super(new_plan, new_ramp)
	plan.divide(cards.size())
	_write()


func mark(index: int) -> void:
	if index != marked:
		marked = clampi(index, 0, maxi(0, cards.size() - 1))
		marked_another.emit()
		queue_redraw()


func choose(index: int) -> void:
	if index < 0 or index >= cards.size() or _age < _LOCK:
		return
	if is_locking:
		locked.emit(index)
	else:
		chosen.emit(index)


func redraw_all() -> void:
	if redraws > 0 and _age >= _LOCK:
		redraw_wanted.emit()


## The next choice locks a card. Once more takes that back.
func switch_locking() -> void:
	if locks > 0 and _age >= _LOCK:
		is_locking = not is_locking
		marked_another.emit()
		queue_redraw()


func go_back() -> void:
	if _way_back() and _age >= _LOCK:
		back_wanted.emit()


## 0 for drawing again, 1 for locking, 2 for the step back, -1 for none of the buttons.
func button_at(at: Vector2) -> int:
	var spot: Vector2 = Slant.to_plane(at)
	if _way_back() == "" or spot.x > LeaderRow.edge_of(plan) or spot.y > plan.leader.end.y:
		return -1
	return clampi(floori(spot.y / plan.leader.end.y * _BUTTONS), 0, _BUTTONS - 1) if _can_change() else 2


## Whether these are the cards of a level and not a question.
func _can_change() -> bool:
	return not cards.is_empty() and cards[0].subject() != ""


## What the third button says, empty if there is none.
func _way_back() -> String:
	if _can_change():
		return Say.text("KEINE KARTE")
	return Say.text("ZURÜCK") if not cards.is_empty() and cards[0].kind == Card.Kind.FORGET else ""


## Card at this place of the screen, -1 for none.
func card_at(at: Vector2) -> int:
	var v: float = Slant.to_plane(at).y
	for i: int in cards.size():
		if v >= plan.rows[i].position.y - PanelPlan.GAP and v < plan.rows[i].end.y or i == cards.size() - 1 and v >= plan.rows[i].end.y:
			return i
	return -1


func _process(delta: float) -> void:
	if is_visible_in_tree():
		_age += delta
		queue_redraw()


func _gui_input(event: InputEvent) -> void:
	var touch: InputEventScreenTouch = event as InputEventScreenTouch
	var drag: InputEventScreenDrag = event as InputEventScreenDrag
	if touch and touch.pressed and _finger < 0:
		_finger = touch.index
		_held = card_at(touch.position)
		_held_button = button_at(touch.position)
		if _held >= 0:
			mark(_held)
	elif touch and not touch.pressed and touch.index == _finger:
		var here: int = card_at(touch.position)
		var held: int = _held
		var button: int = _held_button if button_at(touch.position) == _held_button and not touch.canceled else -1
		_let_go()
		if held >= 0 and here == held and not touch.canceled:
			choose(held)
		elif button == 0:
			redraw_all()
		elif button == 1:
			switch_locking()
		elif button == 2:
			go_back()
	elif drag and drag.index == _finger and card_at(drag.position) != _held:
		_held = -1 # pulled away: that was not meant


func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree():
		_let_go()


func _let_go() -> void:
	_finger = -1
	_held = -1
	_held_button = -1


func _write() -> void:
	_words.assign(cards.map(func(card: Card) -> CardWords: return CardWords.new(card, plan)))


func _draw() -> void:
	var top: float = plan.rows[0].position.y - PanelPlan.GAP
	Slant.fill(self, Rect2(plan.rows[0].position.x, top, plan.rows[0].size.x, plan.size.y * 2.0), ramp[Ramp.DEEP])
	for i: int in plan.rows.size():
		var row: Rect2 = plan.rows[i]
		if i == plan.rows.size() - 1:
			row.size.y += plan.size.x * Slant.RISE # down to the edge of the screen
		if i >= cards.size():
			Slant.fill(self, row, ramp[Ramp.INK])
			continue
		_draw_card(i, row)
	if _can_change():
		_draw_button(0, "%s %d" % [Say.text("NEU ZIEHEN"), redraws], redraws > 0)
		_draw_button(1, "%s %d" % [Say.text("SPERREN"), locks], locks > 0)
		_draw_button(2, _way_back(), true)
	elif _way_back(): # alone it has the whole surface
		_draw_button(0, _way_back(), true, 1)


func _draw_button(place: int, word: String, works: bool, buttons: int = _BUTTONS) -> void:
	var high: float = plan.leader.end.y / buttons
	var from: float = plan.leader.position.x
	var area: Rect2 = Rect2(from, high * place + 2.0 if place else plan.leader.position.y, LeaderRow.edge_of(plan) - from, 0.0)
	area.size.y = high * (place + 1) - area.position.y
	var is_on: bool = place == 1 and is_locking
	Slant.fill(self, Rect2(from, area.position.y - 2.0, area.size.x, area.size.y + 2.0), ramp[Ramp.INK])
	Slant.fill(self, area, _RED if is_on else ramp[Ramp.DEEP] if works else ramp[Ramp.SHADE])
	var color: Color = ramp[Ramp.INK] if is_on else ramp[Ramp.GLOW] if works else ramp[Ramp.DEEP]
	Lettering.write(self, Lettering.FINE, Vector2(4.0, high * (place + 0.5) + 4.0).floor(), word, color)


func _draw_card(i: int, row: Rect2) -> void:
	var card: Card = cards[i]
	var light: PackedColorArray = Ramp.of(card.type() as PokeType.Kind) if card.type() >= 0 else ramp
	var here: bool = i == marked
	var share: float = clampf((_age - i * _AFTER) / _ARRIVAL, 0.0, 1.0)
	var late: float = _FROM * pow(1.0 - share, 3.0)
	Slant.fill(self, row, light[Ramp.INK].lerp(light[Ramp.SHADE], 1.0 if here else 0.0))
	var tile: Rect2 = plan.tile(i)
	tile.size.y = row.size.y
	var is_plain: bool = card.item != null and card.type() < 0
	var surface: Color = light[Ramp.SHADE if is_plain else Ramp.DEEP]
	if here:
		surface = light[Ramp.DEEP if is_plain else Ramp.MID]
	Slant.fill(self, tile, surface)
	Slant.fill(self, Rect2(tile.end.x + 3.0, tile.position.y, 2.0, tile.size.y), surface)
	if here:
		_draw_light(row, light)
	_draw_picture(card, plan.rows[i], tile, here, late)
	_draw_words(card, _words[i], i, light, here, late)


## A light runs along both edges of the marked row.
func _draw_light(row: Rect2, light: PackedColorArray) -> void:
	var long: float = plan.size.x + plan.size.y * Slant.LEAN + _LIGHT
	for edge: float in [row.position.y - PanelPlan.GAP, row.end.y]:
		Slant.fill(self, Rect2(row.position.x, edge, row.size.x, PanelPlan.GAP), light[Ramp.MID])
		var at: float = fposmod(_age * _SPEED + edge * 3.0, long) - _LIGHT
		Slant.fill(self, Rect2(at, edge, _LIGHT, PanelPlan.GAP), light[Ramp.LIGHT])
		Slant.fill(self, Rect2(at + _LIGHT * 0.55, edge + 1.0, _LIGHT * 0.4, PanelPlan.GAP - 2.0), light[Ramp.GLOW])


func _draw_picture(card: Card, row: Rect2, tile: Rect2, here: bool, late: float) -> void:
	var middle: Vector2 = plan.middle_of(Rect2(tile.position, Vector2(tile.size.x, row.size.y))) + Vector2(-2.0 - late, -2.0)
	if card.is_about_none():
		_draw_hand(middle, card.kind == Card.Kind.SKIP)
	elif card.helper or card.form:
		var big: HeroPicture = HeroBook.picture(card.form.hero) if card.form else HeroBook.picture(card.helper.number, card.helper.shiny)
		var frame: float = _FRAME if here and fmod(_age, 1.6) < 0.5 and _age > _ARRIVAL else 0.0
		var body: Rect2 = big.body
		var at: Vector2 = Vector2(middle.x - body.get_center().x, row.end.y - middle.x * Slant.RISE - body.end.y + 3.0)
		Slant.picture(self, big, Rect2(frame, 0.0, _FRAME, _FRAME), at, Slant.quad(tile))
	else:
		var icon: Texture2D = card.icon()
		var times: float = 2.0 if icon.get_width() <= _LARGE and icon.get_height() <= _LARGE and row.size.y >= 48.0 else 1.0
		var side: Vector2 = icon.get_size() * times
		draw_texture_rect(icon, Rect2((middle - side * 0.5).floor(), side), false, Color(0, 0, 0, 0))
	if is_locking:
		_cross_out(middle)
	var most: int = card.attack.levels.size() if card.attack else card.slot.attack.levels.size() if card.slot else card.item.most_levels if card.item else 0
	_draw_ticks(card.level if card.helper == null and card.form == null or card.slot else 0, most, row, tile)


func _cross_out(middle: Vector2) -> void:
	var corner: Vector2 = Vector2.ONE * 12.0
	draw_line(middle - corner, middle + corner, _RED, 3.0)
	draw_line(middle + corner * Vector2(-1, 1), middle + corner * Vector2(1, -1), _RED, 3.0)


## Three cards as they lie on this screen, one below the other.
func _draw_hand(middle: Vector2, is_crossed_out: bool) -> void:
	var plane: Vector2 = Slant.to_plane(middle)
	for i: int in 3:
		Slant.fill(self, Rect2(plane + Vector2(-18.0, -14.0 + i * 10.0), Vector2(36.0, 8.0)), ramp[Ramp.LIGHT])
	if is_crossed_out:
		_cross_out(middle)


## One tick for each level, the new one shines.
func _draw_ticks(level: int, most: int, row: Rect2, tile: Rect2) -> void:
	if level < 1 or most < 1:
		return
	var v: float = row.end.y - 7.0
	var first: float = plan.left(v) + 5.0
	var step: float = minf(9.0, floorf((tile.end.x - 4.0 - first) / most))
	Slant.fill(self, Rect2(first - 2.0, v - 1.0, step * most + 3.0, 6.0), ramp[Ramp.INK])
	for i: int in most:
		var color: Color = ramp[Ramp.SHADE]
		if i + 1 < level:
			color = ramp[Ramp.LIGHT]
		elif i + 1 == level:
			color = _GOLD if fmod(_age, 0.8) < 0.5 else Color.WHITE
		Slant.fill(self, Rect2(first + i * step, v, step - 1.0, 4.0), color)


func _draw_words(card: Card, words: CardWords, i: int, light: PackedColorArray, here: bool, late: float) -> void:
	var u: float = plan.words(i) + late
	var top: float = plan.rows[i].position.y
	var pale: Color = Ramp.pale(ramp)
	var title_at: Vector2 = Slant.to_screen(u, top + words.title_down).floor()
	var end: float = plan.right(top + words.label_down) - 8.0
	if words.category >= 0:
		var beside: float = words.tag_width() + CardWords.GAP if words.is_low else 0.0
		var down: float = top + words.category_down
		MoveTag.paint(self, plan.right(down) - 8.0 - beside - words.category_width() + CardWords.GAP + late, down, words.category as MoveRecord.Category, words.is_category_short)
	if words.is_low:
		_draw_tag(card, words, end - words.tag_width(), top + words.label_down)
	else:
		_draw_change(card, words, u, top + words.label_down, light[Ramp.GLOW] if here else pale)
	Lettering.write(self, words.title_font, title_at, words.title, light[Ramp.GLOW] if here else pale, light[Ramp.MID] if here else Color(0, 0, 0, 0))
	for n: int in words.lines.size():
		Lettering.write(self, words.text_font, Slant.to_screen(u, top + words.text_down + n * words.line).floor(), words.lines[n],
				light[Ramp.LIGHT].lerp(light[Ramp.GLOW], 0.5) if here else pale.lerp(ramp[Ramp.INK], 0.18))


## The line above the name: the tag, and beside it the old level and the new one.
func _draw_change(card: Card, words: CardWords, u: float, v: float, color: Color) -> void:
	_draw_tag(card, words, u, v)
	var from: float = u + words.tag_width() + CardWords.GAP
	var at: Vector2 = Slant.to_screen(from, v).floor()
	var wide: float = Lettering.width(Lettering.FINE, words.detail)
	Lettering.write(self, Lettering.FINE, at, words.detail, color)
	if words.after:
		var arrow: Vector2 = Slant.to_screen(from + wide + 3.0, v - 4.0).floor()
		var green: Color = _TAGS[Card.Change.BETTER]
		draw_rect(Rect2(arrow + Vector2(0, -1), Vector2(6, 2)), green)
		draw_colored_polygon([arrow + Vector2(6, -4), arrow + Vector2(11, 0), arrow + Vector2(6, 4)], green)
		Lettering.write(self, Lettering.FINE, Slant.to_screen(from + wide + CardWords.ARROW, v).floor(), words.after, green)


func _draw_tag(card: Card, words: CardWords, u: float, v: float) -> void:
	Slant.fill(self, Rect2(u, v - 9.0, words.tag_width(), 11.0), _TAGS[card.change()])
	Lettering.write(self, Lettering.FINE, Slant.to_screen(u + CardWords.TAG_EDGE, v).floor(), words.tag, ramp[Ramp.INK])
