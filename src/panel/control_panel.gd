class_name ControlPanel
extends Control
## The lower screen in the round: the leader and what it has learned, the stick, the families on the ground, the boss, and
## the cards after a new level. It lies on the slanted plane of the menus, in the light of the leader's type. Knows nothing
## about the battlefield.

signal stick_moved(direction: Vector2)
signal card_marked
signal card_chosen(index: int)
signal card_locked(index: int)
signal redraw_wanted
signal back_wanted
signal pause_pressed

var plan: PanelPlan = PanelPlan.new(ScreenPlan.PANEL)
var ramp: PackedColorArray = Ramp.of(PokeType.Kind.NORMAL)

@onready var facts: RoundFacts = $Facts
@onready var _leader: LeaderRow = $Leader
@onready var _build: BuildRow = $Build
@onready var _table: MoveTable = $Table
@onready var _stick: TouchStick = $Stick
@onready var _pause: PauseButton = $Pause
@onready var _cards: CardRows = $Cards
@onready var _night: ColorRect = $Night


func _ready() -> void:
	_stick.moved.connect(stick_moved.emit)
	_stick.needed.connect(_arrange)
	_stick.moved.connect(func(_direction: Vector2) -> void:
		if not _stick.is_held():
			_arrange())
	_pause.pressed.connect(pause_pressed.emit)
	_cards.chosen.connect(card_chosen.emit)
	_cards.locked.connect(card_locked.emit)
	_cards.redraw_wanted.connect(redraw_wanted.emit)
	_cards.back_wanted.connect(back_wanted.emit)
	_cards.marked_another.connect(card_marked.emit)
	resized.connect(_lay_out)
	_lay_out()


func _lay_out() -> void:
	plan = PanelPlan.new(size)
	for layer: PanelLayer in [facts, _leader, _build, _cards, _table]:
		layer.lay_out(plan, ramp)
	_pause.lay_out(plan, ramp)
	_stick.lay_out(plan, ramp)
	_night.color = ramp[Ramp.INK]
	_arrange()


## Another language may have been chosen.
func renew() -> void:
	_lay_out()
	for layer: PanelLayer in [facts, _leader, _build, _cards, _table]:
		layer.queue_redraw()


## What the player calls the leader, "" for its usual name.
func call_leader(nickname: String) -> void:
	_leader.nickname = nickname


func show_species(species: SpeciesData) -> void:
	ramp = Ramp.of(species.types[0])
	_leader.show_species(species)
	_lay_out()


func show_health(hp: int, max_hp: int) -> void:
	_leader.show_health(hp, max_hp)


## Beside the health.
func show_coins(left: int) -> void:
	_leader.show_coins(left)


func show_experience(level: int, points: int, needed: int) -> void:
	_leader.show_experience(level, float(points) / needed)


func show_clock(seconds: int) -> void:
	facts.seconds = seconds
	facts.queue_redraw()


func show_score(defeated: int) -> void:
	facts.defeated = defeated


func show_build(slots: Array[AttackSlot], items: Dictionary[StatUpgrade, int], damage: PackedInt32Array = []) -> void:
	_build.show_build(slots, items, damage)
	_table.show_build(slots, damage)


## The part of all damage of the round that each attack has done.
func show_shares(shares: PackedFloat32Array) -> void:
	_table.show_shares(shares)


func show_helpers(helpers: Array[Helper]) -> void:
	_build.show_helpers(helpers)


## A new arena: who lives there and which boss waits at the end.
func show_stage(_number: int, stage: StageSetup) -> void:
	facts.show_stage(stage)


func show_wave(wave: int, waves: int) -> void:
	facts.wave = wave
	facts.waves = waves
	facts.queue_redraw()


## First stages of those who live under the feet of the leader.
func show_families(numbers: Array[int]) -> void:
	facts.families = numbers
	facts.queue_redraw()


func show_family(number: int, defeated: int, price: int) -> void:
	facts.show_family(number, defeated, price)


func show_boss_time(seconds: int) -> void:
	facts.boss_seconds = seconds
	facts.queue_redraw()


func show_boss(number: int, is_legend: bool) -> void:
	facts.boss = number
	facts.is_legend = is_legend
	facts.boss_share = 1.0
	facts.wave = 0
	facts.queue_redraw()


## The one before is gone and nobody has rested.
func show_next_boss(number: int) -> void:
	facts.boss = number
	facts.is_legend = false
	facts.is_boss_gone = false
	facts.boss_share = -1.0
	facts.queue_redraw()


func show_boss_health(share: float) -> void:
	facts.boss_share = share


func show_boss_gone() -> void:
	facts.boss_share = -1.0
	facts.is_boss_gone = true
	facts.queue_redraw()


func show_nest(levels: int, mark: int) -> void:
	facts.nest = levels
	facts.nest_mark = mark
	facts.queue_redraw()


## How often the cards can be drawn again and how many of them can be locked.
func show_choices(redraws: int, locks: int) -> void:
	_cards.redraws = redraws
	_cards.locks = locks


func show_cards(cards: Array[Card]) -> void:
	_stick.release()
	_cards.deal(cards)
	_set_choosing(true)


func show_state(state: Battlefield.State) -> void:
	_set_choosing(state == Battlefield.State.CHOOSING)
	facts.hint = _hint() if state == Battlefield.State.READY else ""
	facts.queue_redraw()
	_pause.visible = state == Battlefield.State.RUNNING or state == Battlefield.State.READY
	if state == Battlefield.State.CHOOSING:
		_stick.release()


## Moves the mark to another card.
func move_selection(step: int) -> void:
	if is_choosing() and not _cards.cards.is_empty():
		_cards.mark(posmod(_cards.marked + step, _cards.cards.size()))


## Takes the marked card.
func confirm() -> void:
	if is_choosing():
		_cards.choose(_cards.marked)


func redraw_cards() -> void:
	if is_choosing():
		_cards.redraw_all()


func switch_locking() -> void:
	if is_choosing():
		_cards.switch_locking()


func choose(index: int) -> void:
	if is_choosing():
		_cards.choose(index)


func is_choosing() -> bool:
	return _cards.visible


func set_stick_size(factor: float) -> void:
	_stick.large = factor


func _set_choosing(choosing: bool) -> void:
	_cards.visible = choosing
	for layer: Control in [_build, facts, _stick]:
		layer.visible = not choosing
	_pause.visible = not choosing
	_arrange()


## The attacks, and the stick only as long as a finger holds it. Without room for the attacks the stick stays.
func _arrange() -> void:
	_stick.is_away = not plan.table.is_empty() and not _stick.is_held()
	_table.visible = _stick.is_away and not _cards.visible
	facts.is_low = _stick.is_away
	facts.queue_redraw()


func _hint() -> String:
	return Say.text("Ziehen oder Stick benutzen") if OS.has_feature("mobile") else Say.text("Ziehen oder WASD")
