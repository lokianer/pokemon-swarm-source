extends TestCase
## The lower screen in the round: everything fits on every device, a finger does what it should and nothing else.

const _SIZES: Array[Vector2i] = [ScreenPlan.PANEL, Vector2i(270, 276), Vector2i(270, 230), Vector2i(248, 270), Vector2i(230, 270)]

var _screen: SubViewport
var _panel: ControlPanel


## Whatever is on a card can be read completely: every attack at every level, helpers and items.
func test_every_card_fits() -> void:
	var longest: AttackSlot = AttackSlot.new(AttackBook.for_move(SpeciesBook.move("ember")))
	var cards: Array[Card] = []
	for key: String in SpeciesBook.move_keys():
		var attack: AttackData = AttackBook.for_move(SpeciesBook.move(key))
		if attack.title.length() > longest.attack.title.length():
			longest = AttackSlot.new(attack)
	for key: String in SpeciesBook.move_keys():
		var attack: AttackData = AttackBook.for_move(SpeciesBook.move(key))
		cards.append(Card.for_attack(attack, 1))
		var slot: AttackSlot = AttackSlot.new(attack)
		for level: int in range(2, attack.levels.size() + 1):
			cards.append(Card.for_attack(attack, level, slot))
	for number: int in range(1, SpeciesBook.count() + 1):
		cards.append(Card.for_helper(number))
		cards.append(Card.for_evolution(SpeciesData.leader(number)))
		cards.append(Card.for_staying(SpeciesData.leader(number), 100))
	for form: SpeciesForm in SpeciesForm.all():
		cards.append(Card.for_form(form))
	for item: StatUpgrade in (load("res://data/round.tres") as RoundData).upgrades:
		cards.append(Card.for_item(item, 1))
	var strong: StatSheet = StatSheet.new(SpeciesData.leader(150), 100)
	for card: Card in cards:
		card.sheet = strong
		card.slots = [longest, longest, longest, longest] # so a new one needs a place
	for size: Vector2i in _SIZES:
		var plan: PanelPlan = PanelPlan.new(size)
		var bad: Array[String] = []
		for card: Card in cards:
			var words: CardWords = CardWords.new(card, plan)
			if not words.fits() or words.has_gaps():
				bad.append("%s: %s" % [card.title(), card.text()])
		check(bad.is_empty(), "%d of %d do not fit on %s, for example %s" % [bad.size(), cards.size(), size, bad.slice(0, 3)])


## Whoever fuses two attacks reads whose pattern stays, even with the longest names.
func test_a_fusion_says_which_pattern_stays() -> void:
	var longest: Dictionary[AttackData.Form, AttackSlot] = {}
	for key: String in SpeciesBook.move_keys():
		var attack: AttackData = AttackBook.for_move(SpeciesBook.move(key))
		if not longest.has(attack.form) or attack.title.length() > longest[attack.form].attack.title.length():
			longest[attack.form] = AttackSlot.new(attack)
	var strong: StatSheet = StatSheet.new(SpeciesData.leader(150), 100)
	for size: Vector2i in _SIZES:
		var plan: PanelPlan = PanelPlan.new(size)
		for first: AttackSlot in longest.values():
			for second: AttackSlot in longest.values():
				var card: Card = Card.for_fusion(first, second)
				card.sheet = strong
				equal(card.attack.form, card.attack.show.form if card.attack.show else first.attack.form, "the first one decides, or the show of this pair")
				var words: CardWords = CardWords.new(card, plan)
				var all: String = " ".join(words.lines)
				check(words.fits() and not words.has_gaps() and card.text().split(". ")[1] in all, "%s: %s of %s" % [size, all, card.text()])


func test_every_name_fits() -> void:
	for size: Vector2i in _SIZES:
		var plan: PanelPlan = PanelPlan.new(size)
		var bad: Array[String] = []
		for number: int in range(1, SpeciesBook.count() + 1):
			if not LeaderRow.fits(SpeciesBook.record(number).title, LeaderRow.short_for(number), 100, 1234, 1234, plan):
				bad.append(SpeciesBook.record(number).title)
		for form: SpeciesForm in SpeciesForm.all():
			if not LeaderRow.fits(form.title, LeaderRow.short_for(form.number), 100, 1234, 1234, plan):
				bad.append(form.title)
		check(bad.is_empty(), "%d names do not fit on %s: %s" % [bad.size(), size, bad.slice(0, 5)])


## The attacks are there, and the stick only as long as a finger holds it.
func test_the_attacks_take_the_place_of_the_stick() -> void:
	_begin(ScreenPlan.PANEL)
	_panel.show_state(Battlefield.State.RUNNING)
	check(_panel._table.visible and _panel._stick.is_away, "from the beginning")
	_panel.show_cards(_hand())
	check(not _panel._table.visible, "not over the cards")
	_panel.show_state(Battlefield.State.RUNNING)
	check(_panel._table.visible, "and back again")
	var ways: Array[Vector2] = []
	_panel.stick_moved.connect(ways.append)
	var from: Vector2 = Vector2(150, 170)
	_touch(from, true)
	_drag(from, from + Vector2(30, 0))
	check(not _panel._table.visible and not ways.is_empty() and ways[-1].x > 0.9, "the finger steers at once")
	_touch(from + Vector2(30, 0), false)
	check(_panel._table.visible and ways[-1] == Vector2.ZERO, "and is gone when it lets go")
	_end()
	for size: Vector2i in _SIZES:
		var plan: PanelPlan = PanelPlan.new(size)
		if plan.table.is_empty():
			continue
		var bad: Array[String] = []
		for key: String in SpeciesBook.move_keys():
			var title: String = SpeciesBook.move(key).title
			if Lettering.width(MoveTable.title_font(title, plan), title.to_upper()) > MoveTable.room(plan) + 10.0:
				bad.append(title)
		check(bad.is_empty(), "%d names are too long on %s: %s" % [bad.size(), size, bad.slice(0, 4)])


## Four attacks, two helpers and five items stand side by side. A mega stone comes on top and makes them a little narrower.
func test_a_full_build_fits() -> void:
	for size: Vector2i in _SIZES:
		var plan: PanelPlan = PanelPlan.new(size)
		for items: int in [5, 6]:
			var places: Array[Rect2] = plan.places(4, 2, items)
			equal(places.size(), 6 + items, "places")
			for i: int in places.size():
				for corner: Vector2 in Slant.quad(places[i]):
					check(Rect2(Vector2.ZERO, size).grow(-2.0).has_point(corner), "place %d on %s: %s" % [i, size, corner])
				check(places[i].size.x >= (15.0 if items == 5 else 13.0), "a finger wide enough to see it: %.0f" % places[i].size.x)
				check(i == 0 or places[i].position.x > places[i - 1].end.x, "side by side")


func test_a_finger_chooses_a_card() -> void:
	for size: Vector2i in _SIZES:
		_begin(size)
		var chosen: Array[int] = []
		_panel.card_chosen.connect(chosen.append)
		_panel.show_cards(_hand())
		_panel.show_state(Battlefield.State.CHOOSING)
		_tap(_middle_of(1))
		equal(chosen, [] as Array[int], "not in the first moment: the finger was still on the stick")
		await _wait(0.4)
		_tap(_middle_of(1))
		equal(chosen, [1] as Array[int], "the second one")
		_touch(_middle_of(0), true)
		_touch(_middle_of(2), false)
		equal(chosen.size(), 1, "pulled away: that was no choice")
		_tap(_middle_of(2))
		equal(chosen, [1, 2] as Array[int], "the third one")
		_end()


func test_drawing_again_and_locking() -> void:
	for size: Vector2i in _SIZES:
		_begin(size)
		var wanted: Array[String] = []
		_panel.card_chosen.connect(func(index: int) -> void: wanted.append("choose %d" % index))
		_panel.card_locked.connect(func(index: int) -> void: wanted.append("lock %d" % index))
		_panel.redraw_wanted.connect(func() -> void: wanted.append("redraw"))
		_panel.back_wanted.connect(func() -> void: wanted.append("back"))
		_panel.show_choices(1, 1)
		_panel.show_cards(_hand())
		_panel.show_state(Battlefield.State.CHOOSING)
		await _wait(0.4)
		_tap(Vector2(15, 9))
		_tap(Vector2(15, 32))
		_tap(_middle_of(1))
		_tap(Vector2(15, 32))
		_tap(_middle_of(1))
		_tap(Vector2(15, 54))
		equal(wanted, ["redraw", "lock 1", "choose 1", "back"] as Array[String], "on %s" % size)
		_panel.show_choices(0, 0)
		_panel.show_cards(_hand())
		await _wait(0.4)
		_tap(Vector2(15, 9))
		_tap(Vector2(15, 32))
		equal(wanted.size(), 4, "nothing is left")
		var ember: AttackSlot = AttackSlot.new(AttackBook.for_key("ember"))
		_panel.show_cards([Card.for_forgetting(ember, ember.attack)] as Array[Card])
		await _wait(0.4)
		_tap(Vector2(15, 30))
		equal(wanted.slice(4), ["back"], "from the question which attack goes only back")
		_panel.show_cards([Card.for_going_back(), Card.for_skipping()] as Array[Card])
		await _wait(0.4)
		_tap(Vector2(15, 54))
		equal(wanted.size(), 5, "the question whether to take none has its own answers")
		_end()


func test_buttons_choose_a_card() -> void:
	_begin(ScreenPlan.PANEL)
	var chosen: Array[int] = []
	_panel.card_chosen.connect(chosen.append)
	_panel.show_cards(_hand())
	_panel.show_state(Battlefield.State.CHOOSING)
	await _wait(0.4)
	_panel.move_selection(-1)
	_panel.confirm()
	_panel.move_selection(1)
	_panel.confirm()
	_panel.choose(1)
	_panel.choose(5)
	equal(chosen, [2, 0, 1] as Array[int], "around the end, back again, and by its number")
	_panel.show_cards(_hand().slice(0, 2))
	await _wait(0.4)
	_panel.choose(2)
	_panel.move_selection(-1)
	_panel.confirm()
	equal(chosen.slice(3), [1], "only two cards")
	_end()


## Everything below the attacks is for the thumb, except for the pause button.
func test_the_thumb_steers_almost_everywhere() -> void:
	for size: Vector2i in _SIZES:
		_begin(size)
		_panel.show_state(Battlefield.State.RUNNING)
		var ways: Array[Vector2] = []
		var pauses: Array[bool] = []
		_panel.stick_moved.connect(ways.append)
		_panel.pause_pressed.connect(func() -> void: pauses.append(true))
		for from: Vector2 in [Vector2(size) * Vector2(0.5, 0.66), Vector2(30, size.y - 14), Vector2(size.x * 0.5, size.y - 12.0)]:
			ways.clear()
			_touch(from, true)
			_drag(from, from + Vector2(-20, -30))
			check(not ways.is_empty() and ways[-1].dot(Vector2(-20, -30).normalized()) > 0.9, "from %s on %s" % [from, size])
			_touch(from + Vector2(-20, -30), false)
			equal(ways[-1], Vector2.ZERO, "let go")
		ways.clear()
		_tap(_panel.plan.middle_of(_panel.plan.pause))
		equal([pauses.size(), ways.size()], [1, 0], "the button on %s" % size)
		_end()


func test_what_is_said_about_a_family() -> void:
	equal(RoundFacts.family_text(80, 796), "noch 716", "some are missing")
	equal(RoundFacts.family_text(796, 796), "Ei bereit", "the egg is paid")
	equal(RoundFacts.family_text(3, 0), "gefangen", "there is nothing left to win")


## Nothing of the previous round is left when a new one begins.
func test_a_new_stage_starts_clean() -> void:
	_begin(ScreenPlan.PANEL)
	var stage: StageSetup = Setups.round_of(101).stage
	_panel.show_stage(1, stage)
	_panel.show_boss(143, true)
	_panel.show_boss_health(0.4)
	_panel.show_boss_gone()
	_panel.show_stage(2, stage)
	_panel.show_families([1, 4])
	_panel.show_family(1, 20, 60)
	_panel.show_boss_time(90)
	equal(_panel.facts.boss_share, -1.0, "nobody is there yet")
	equal(_panel.facts.boss_seconds, 90, "until the boss")
	equal(_panel.facts.families, [1, 4] as Array[int], "on this ground")
	_end()


func _hand() -> Array[Card]:
	var data: RoundData = load("res://data/round.tres")
	return [Card.for_attack(AttackBook.for_move(SpeciesBook.move("ember")), 1), Card.for_helper(25), Card.for_item(data.upgrades[0], 2)]


func _begin(size: Vector2i) -> void:
	_screen = SubViewport.new()
	_screen.size = size
	tree.root.add_child(_screen)
	_panel = (load("res://src/panel/control_panel.tscn") as PackedScene).instantiate()
	_screen.add_child(_panel)
	_panel.show_species(SpeciesData.leader(5))


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()


func _middle_of(card: int) -> Vector2:
	return _panel.plan.middle_of(_panel.plan.rows[card])


func _tap(at: Vector2) -> void:
	_touch(at, true)
	_touch(at, false)


func _touch(at: Vector2, down: bool) -> void:
	var event: InputEventScreenTouch = InputEventScreenTouch.new()
	event.index = 0
	event.position = at
	event.pressed = down
	_screen.push_input(event)


func _drag(from: Vector2, to: Vector2) -> void:
	var event: InputEventScreenDrag = InputEventScreenDrag.new()
	event.index = 0
	event.position = to
	event.relative = to - from
	_screen.push_input(event)


func _wait(seconds: float) -> void:
	await frames(ceili(seconds * 60.0))
