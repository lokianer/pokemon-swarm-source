class_name Finds
extends RefCounted
## What beaten enemies leave behind besides experience, and what everything that lies around does for whoever takes it.

const HEALED: Color = Color("70e090")

## Points from items, less than a whole one.
var learned: float = 0.0
## Beats everybody at the end of this moment.
var has_blast: bool = false
## Key of the attack of a TM that was just picked up, for the end of this moment.
var machine: String = ""
## Balls that were just picked up and have to be opened.
var balls: int = 0

var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field


func leave(at: Vector2) -> void:
	var luck: float = _field.dice.randf()
	for kind: Pickups.Kind in [Pickups.Kind.CHARM, Pickups.Kind.CLOCK, Pickups.Kind.BLAST]:
		var chance: float = _field.round_data.charm_chance if kind == Pickups.Kind.CHARM else _field.round_data.clock_chance if kind == Pickups.Kind.CLOCK else _field.round_data.blast_chance
		if luck >= 0.0 and luck < chance and not _field.pickups.has(kind):
			_field.pickups.leave(at - Vector2(8, -4), kind, 0)
		luck -= chance
	if luck >= 0.0 and luck < _field.round_data.machine_chance and not _field.pickups.has(Pickups.Kind.MACHINE):
		leave_machine(at)
	if not _field.setup.fossils.is_empty() and not _field.pickups.has(Pickups.Kind.FOSSIL) and PokeType.Kind.ROCK in ArenaTable.find(_field.stage.arena).types.slice(0, 2) and _field.dice.randf() < _field.round_data.fossil_chance:
		_field.pickups.leave(at + Vector2(-8, 10), Pickups.Kind.FOSSIL, _field.setup.fossils[_field.dice.randi() % _field.setup.fossils.size()])
		_field.say(Say.text("Fund: Fossil"))
	if _field.shape.can_find_stone() and _field.dice.randf() < _field.round_data.stone_chance:
		_field.shape.leave_stone(at)


## A TM for this leader. A better attack comes more often.
func leave_machine(at: Vector2) -> void:
	var key: String = MachineBook.pick(_field.sheet, _field.attacks.slots, _field.dice)
	if key:
		_field.pickups.leave(at + Vector2(8, 10), Pickups.Kind.MACHINE, MachineBook.moves().find(key))
		_field.say(Say.text("Fund: TM %s") % SpeciesBook.move(key).title)


func collect(kind: Pickups.Kind, value: int) -> void:
	if kind == Pickups.Kind.BERRY:
		var before: int = _field.player.hp
		_field.player.heal(ceili(_field.player.max_hp * _field.round_data.berry_heal * _field.sheet.berries()))
		if _field.player.hp > before:
			_field.numbers.show_text(_field.player.middle() - Vector2(0, 10), "+%d" % (_field.player.hp - before), HEALED, true)
	elif kind == Pickups.Kind.STONE:
		if SpeciesForm.all()[value].number == _field.sheet.species.number and _field.shape.form == null:
			_field.shape.form = SpeciesForm.all()[value]
			_field.shape.change(true)
			_field.tell_build()
	elif kind == Pickups.Kind.CHARM:
		_field.pickups.pull_experience()
		_field.marks.spread(_field.player.position, 90.0, Color("6fb8ff"), 0.5, 7.0)
		_field.say(Say.text("Alle EP eingesammelt!"))
	elif kind == Pickups.Kind.CLOCK:
		_field.swarm.still = _field.round_data.clock_time
		_field.marks.spread(_field.player.position, 220.0, Color("9ff0d0"), 0.7, 7.0)
		_field.say(Say.text("Gegner gestoppt!"))
	elif kind == Pickups.Kind.FOSSIL:
		_field.setup.fossils.erase(value)
		_field.log_book.found_fossil(value)
		_field.say(Say.text("Fossil von %s gefunden!") % SpeciesBook.record(value).title)
	elif kind == Pickups.Kind.BALL:
		_field.marks.spread(_field.player.position, 40.0, Palette.GOLD, 0.5, 5.0)
		balls += 1
	elif kind == Pickups.Kind.MACHINE:
		machine = MachineBook.moves()[value]
		var is_known: bool = _field.attacks.slots.any(func(slot: AttackSlot) -> bool: return machine in slot.attack.keys())
		if is_known or not machine in MachineBook.of(_field.sheet.record): # it has learned or evolved since then
			machine = MachineBook.pick(_field.sheet, _field.attacks.slots, _field.dice)
	elif kind == Pickups.Kind.BLAST:
		has_blast = true
	else:
		learned += value * _field.sheet.bonus(StatUpgrade.Stat.EXPERIENCE)
		_field.progress.add(value + floori(learned))
		learned = fmod(learned, 1.0)
		_field.tell_experience()


## Asks which of the items in a ball to take. Who has everything gets a level. Says whether there is a question.
func open_ball() -> bool:
	if balls <= 0:
		return false
	balls -= 1
	var found: Array[Card] = CardDeck.found_items(_field.hand.situation(), _field.dice, _field.round_data.ball_items)
	if found.is_empty():
		_field.gift_levels(1)
		_field.tell_experience()
		_field.say(Say.text("Gefunden: EP für ein Level"))
		return false
	_field.hand.offer_find(found)
	return true


## Asks about a TM that was picked up. Says whether there was one.
func ask_about_machine() -> bool:
	if machine == "":
		return false
	_field.hand.offer_machine(AttackBook.for_move(SpeciesBook.move(machine)))
	machine = ""
	return true


## Everybody in sight is beaten, only a boss stands it.
func blast(seen: Rect2) -> void:
	has_blast = false
	_field.hud.flash()
	_field.player.shake(6.0)
	_field.marks.spread(_field.player.position, 260.0, Color("ff8a5c"), 0.5, 10.0)
	_field.say(Say.text("Feld geräumt!"))
	for enemy: Enemy in _field.swarm.enemies.duplicate():
		if not enemy is Boss and seen.has_point(enemy.position):
			_field.swarm.hurt(enemy, enemy.hp, Vector2.ZERO)
