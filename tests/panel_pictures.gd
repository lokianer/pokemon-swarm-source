extends SceneTree
## The lower screen of the round alone, in every state and on every size, side by side in one picture:
##   godot --path . --script res://tests/panel_pictures.gd -- --to=FILE.png [--leader=25] [--scale=2] [--only=cards,boss] [--language=en]
## Needs real rendering, so not with --headless.

const _SIZES: Array[Vector2i] = [Vector2i(310, 270), Vector2i(270, 276), Vector2i(230, 270)]
const _STATES: Array[String] = ["ready", "early", "late", "boss", "table", "cards", "helpers", "swap", "forms", "evolution", "ways", "fusion", "machine", "forget", "none", "items"]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	Say.is_english = _option("--language", "") == "en"
	var only: PackedStringArray = _option("--only", "").split(",", false)
	var states: Array[String] = []
	for state: String in _STATES:
		if only.is_empty() or state in only:
			states.append(state)
	var leader: int = int(_option("--leader", "25"))
	var screens: Array[SubViewport] = []
	for size: Vector2i in _SIZES:
		for state: String in states:
			var screen: SubViewport = SubViewport.new()
			screen.size = size
			screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
			screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			root.add_child(screen)
			var panel: ControlPanel = (load("res://src/panel/control_panel.tscn") as PackedScene).instantiate()
			screen.add_child(panel)
			_fill(panel, state, leader)
			screens.append(screen)
	for i: int in 34:
		await process_frame
	var wide: int = 0
	for size: Vector2i in _SIZES:
		wide = maxi(wide, size.x)
	var all: Image = Image.create((wide + 6) * states.size(), 6 * _SIZES.size() + 276 * _SIZES.size(), false, Image.FORMAT_RGBA8)
	all.fill(Color(0.5, 0.5, 0.5))
	for i: int in screens.size():
		var image: Image = screens[i].get_texture().get_image()
		image.convert(Image.FORMAT_RGBA8)
		@warning_ignore("integer_division")
		all.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), Vector2i((i % states.size()) * (wide + 6), (i / states.size()) * 282))
	var scale: int = int(_option("--scale", "1"))
	all.resize(all.get_width() * scale, all.get_height() * scale, Image.INTERPOLATE_NEAREST)
	all.save_png(_option("--to", "user://panel.png"))
	quit()


func _fill(panel: ControlPanel, state: String, leader: int) -> void:
	var stage: StageSetup = Setups.round_of(101, leader).stage
	var data: RoundData = load("res://data/round.tres")
	var is_late: bool = state in ["late", "boss", "table", "helpers", "swap", "machine", "forget"]
	panel.show_species(SpeciesData.leader(leader))
	panel.show_experience(73 if is_late else 12, 60, 100)
	panel.show_coins(1240 if is_late else 85)
	panel.show_health(311 if is_late else 41, 420 if is_late else 53)
	panel.show_stage(1, stage)
	panel.show_family(1, 12, 796)
	panel.show_family(19, 60, 60)
	var firsts: Array[int] = [1, 19, 63]
	panel.show_families(firsts)
	panel.show_wave(5 if is_late else 1, 6)
	panel.show_clock(845 if is_late else 34)
	panel.show_score(12345 if is_late else 87)
	panel.show_nest(72, 100)
	panel.show_boss_time(16 if is_late else 200)
	var slots: Array[AttackSlot] = []
	var moves: Array[String] = ["thunder_shock", "quick_attack", "ember", "vine_whip"]
	for key: String in moves.slice(0, 4 if is_late else 2):
		slots.append(AttackSlot.new(AttackBook.for_move(SpeciesBook.move(key))))
		slots[-1].level = 5 if is_late and slots.size() == 1 else slots.size()
	var items: Dictionary[StatUpgrade, int] = {}
	for i: int in 5 if is_late else 1:
		items[data.upgrades[i]] = i + 1
	var sheet: StatSheet = StatSheet.new(SpeciesData.leader(leader), 60 if is_late else 12)
	var damage: PackedInt32Array = []
	for slot: AttackSlot in slots:
		damage.append(roundi(sheet.force_of(slot.attack, slot.level)))
	panel.show_build(slots, items, damage)
	if is_late:
		for number: int in [133, 1]:
			var slot: AttackSlot = AttackSlot.new(slots[1].attack)
			slot.helper = SpeciesData.leader(number)
			panel._build._helpers.append(slot)
	if state == "boss":
		panel.show_boss(stage.boss, false)
		panel.show_boss_health(0.6)
	if state == "table":
		panel.show_shares([0.46, 0.08, 0.31, 0.15])
	if state == "ready":
		panel.show_state(Battlefield.State.READY)
	elif state in ["cards", "helpers", "swap", "forms", "evolution", "ways", "fusion", "machine", "forget", "none", "items"]:
		var hand: Array[Card] = [Card.for_attack(AttackBook.for_move(SpeciesBook.move("flamethrower")), 1), Card.for_attack(slots[0].attack, 3, slots[0]), Card.for_item(data.upgrades[2], 2)]
		if state == "swap":
			hand[2] = Card.for_attack(AttackBook.for_move(SpeciesBook.move("surf")), 1)
		if state == "helpers":
			hand = [Card.for_item(data.upgrades[1], 1), Card.for_helper(133), Card.for_helper(4)]
		if state == "forms":
			hand = [Card.for_form(SpeciesForm.find("charizard_mega_x")), Card.for_form(SpeciesForm.find("giratina_origin")), Card.for_form(SpeciesForm.find("groudon_primal"))]
			panel.show_species(SpeciesData.leader_as(SpeciesForm.find("charizard_mega_x")))
		if state == "ways":
			hand = [Card.for_evolution(SpeciesData.leader(134)), Card.for_evolution(SpeciesData.leader(135)), Card.for_evolution(SpeciesData.leader(136)), Card.for_more(SpeciesData.leader(133), 1, 3), Card.for_staying(SpeciesData.leader(133), 21)]
		if state == "evolution":
			hand = [Card.for_evolution(SpeciesData.leader(6)), Card.for_staying(SpeciesData.leader(5), 41)]
			panel.show_species(SpeciesData.leader(5))
		if state == "fusion":
			slots.clear()
			for key: String in ["thunderbolt", "flamethrower", "dark_pulse"]:
				slots.append(AttackSlot.new(AttackBook.for_move(SpeciesBook.move(key))))
				slots[-1].level = 5
			hand = [Card.for_fusion(slots[0], slots[1]), Card.for_fusion(slots[2], slots[0]), Card.for_item(data.upgrades[2], 2)]
			panel.show_build([AttackSlot.new(hand[0].attack), slots[2]] as Array[AttackSlot], items, [320, 90] as PackedInt32Array)
		if state == "items":
			var bell: StatUpgrade = load("res://data/items/fused/soothe_bell.tres") as StatUpgrade
			hand = [Card.for_item_fusion(bell), Card.for_item(data.upgrades[1], 3), Card.for_item(load("res://data/items/scope_lens.tres") as StatUpgrade, 1)]
			sheet.items[load("res://data/items/kings_rock.tres") as StatUpgrade] = 3
		if state in ["machine", "forget"]:
			var offered: AttackData = AttackBook.for_move(SpeciesBook.move("draco_meteor"))
			hand = [Card.for_machine(offered), Card.for_declining(offered)]
			if state == "forget":
				slots[2] = AttackSlot.new(AttackBook.for_key("ember+water_gun"))
				hand.assign(slots.map(func(slot: AttackSlot) -> Card: return Card.for_forgetting(slot, offered)))
		if state == "none":
			hand = [Card.for_going_back(), Card.for_skipping()]
		for card: Card in hand:
			card.sheet = sheet
			card.slots = slots
		var is_question: bool = state in ["evolution", "ways", "machine", "forget", "none"]
		panel.show_choices(0 if is_question else 2, 0 if is_question else 1)
		if state == "helpers":
			hand[0] = Card.for_item(load("res://data/items/toxic_orb.tres") as StatUpgrade, 1)
			hand[0].sheet = sheet
			hand[0].slots = slots
		panel.show_cards(hand)
		panel._cards.is_locking = state == "swap"
		panel.show_state(Battlefield.State.CHOOSING)
		panel.move_selection(1 if state == "helpers" else 0)
	else:
		panel.show_state(Battlefield.State.RUNNING)


func _option(key: String, usual: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(key + "="):
			return argument.trim_prefix(key + "=")
	return usual
