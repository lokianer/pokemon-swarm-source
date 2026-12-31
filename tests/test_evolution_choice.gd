extends TestCase
## Before the leader evolves the player is asked, and can say no.

var _screen: SubViewport


func test_yes() -> void:
	var field: Battlefield = _asked()
	equal(field.hand.cards.map(func(card: Card) -> Card.Kind: return card.kind), [Card.Kind.EVOLVE, Card.Kind.STAY], "the question")
	equal([field.hand.cards[0].title(), field.hand.cards[1].title()], ["Glutexo", "Glumanda"], "who it is about")
	equal(field.sheet.species.number, 4, "nothing has happened yet")
	field.hand.choose(0)
	equal(field.state, Battlefield.State.EVOLVING, "there it goes")
	for i: int in 600:
		if field.state == Battlefield.State.EVOLVING:
			field.player.step_evolution(1.0 / 60.0)
	equal(field.sheet.species.number, 5, "Glutexo")
	equal(field.so_far().leader_stages, [4, 5] as Array[int], "it joins the collection")
	_screen.free()


func test_no() -> void:
	var field: Battlefield = _asked()
	field.hand.choose(1)
	check(field.state != Battlefield.State.EVOLVING, "it stays")
	equal([field.sheet.species.number, field.sheet.is_young, field.so_far().leader_stages], [4, true, [4] as Array[int]], "still Glumanda, that can evolve later")
	var asked: Array[int] = []
	for i: int in field.round_data.ask_again:
		if field.state == Battlefield.State.CHOOSING:
			field.hand.choose(0)
		_rise(field)
		if field.state == Battlefield.State.CHOOSING and field.hand.cards[0].kind == Card.Kind.EVOLVE:
			asked.append(field.progress.level)
	equal(asked, [21] as Array[int], "the next question comes five levels later")
	_screen.free()


func test_a_saved_round_keeps_the_answer() -> void:
	var field: Battlefield = _asked()
	var waiting: Dictionary = JSON.parse_string(JSON.stringify(field.remember()))
	field.hand.choose(1)
	var answered: Dictionary = JSON.parse_string(JSON.stringify(field.remember()))
	_screen.free()
	field = _new_field()
	check(field.resume(waiting), "it goes on")
	equal(field.hand.cards[0].kind, Card.Kind.EVOLVE, "with the same question")
	_screen.free()
	field = _new_field()
	check(field.resume(answered), "it goes on")
	field.hand.offer_evolution()
	check(field.hand.cards.is_empty() or field.hand.cards[0].kind != Card.Kind.EVOLVE, "no is still no")
	_screen.free()


## Evoli with all of them: three on a page.
func test_several_ways() -> void:
	var field: Battlefield = _new_field()
	var setup: RoundSetup = Setups.round_of(101)
	setup.leader = 133
	setup.branches = {134: 16, 135: 16, 136: 16, 196: 16, 197: 20}
	field.begin(setup)
	field.set_move(Vector2.RIGHT)
	field.progress.level = 15
	_rise(field)
	var names: Callable = func() -> Array: return field.hand.cards.map(func(card: Card) -> String: return card.title())
	equal(names.call(), ["Blitza", "Aquana", "Flamara", "Weitere", "Evoli"], "the first page, Nachtara needs a higher level")
	field.hand.choose(3)
	equal(names.call(), ["Psiana", "Weitere", "Evoli"], "the second")
	field.hand.choose(1)
	equal(names.call(), ["Blitza", "Aquana", "Flamara", "Weitere", "Evoli"], "and round again")
	var again: RoundSetup = RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(setup))) as Dictionary, setup.stage)
	equal(again.branches, setup.branches, "a saved round knows them")
	field.hand.choose(1)
	for i: int in 600:
		if field.state == Battlefield.State.EVOLVING:
			field.player.step_evolution(1.0 / 60.0)
	equal(field.sheet.species.number, 134, "Aquana")
	_screen.free()


## Glumanda has just reached level 16.
func _asked() -> Battlefield:
	var field: Battlefield = _new_field()
	var setup: RoundSetup = Setups.round_of(101)
	setup.leader = 4
	setup.evolves_into = {4: 5}
	setup.evolves_at = {4: 16}
	field.begin(setup)
	field.set_move(Vector2.RIGHT)
	field.progress.level = 15
	_rise(field)
	equal(field.state, Battlefield.State.CHOOSING, "the round waits")
	return field


func _rise(field: Battlefield) -> void:
	field.progress.points = field.progress.needed()
	field._level_up()


func _new_field() -> Battlefield:
	_screen = SubViewport.new()
	_screen.size = Vector2i(480, 270)
	tree.root.add_child(_screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	field.set_physics_process(false)
	_screen.add_child(field)
	return field
