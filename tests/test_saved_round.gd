extends TestCase
## A round is put aside and goes on later: nothing is lost and nothing is won by it.

const _TICK: float = 1.0 / 60.0
var _folder: String = "user://test/round%d/" % OS.get_process_id()

var _screens: Array[SubViewport] = []


func test_it_goes_on_exactly_as_it_was() -> void:
	var field: Battlefield = _field(Setups.round_of(101))
	field.helpers.add(25, field.player, 5, 2)
	for i: int in 3:
		field.sheet.add(field.round_data.upgrades[i])
	_play(field, 75.0)
	field.player.hurt_to(roundi(field.player.max_hp * 0.6))
	field.second_winds = 0
	field.toggle_pause()
	var saved: Dictionary = _through_a_file(field.remember())
	var again: Battlefield = _resumed(saved)
	equal(again.state, Battlefield.State.READY, "it waits for the first step")
	equal(_facts(again), _facts(field), "everything is as it was")
	equal(JSON.stringify(_through_a_file(again.remember()), "", true), JSON.stringify(saved, "", true), "and so it could be put aside again")
	check(field.swarm.enemies.size() > 5 and field.attacks.slots.size() > 1, "there was something to keep")
	again.set_move(Vector2.RIGHT)
	equal(again.state, Battlefield.State.RUNNING, "one step")
	var clock: float = again.clock
	_play(again, 5.0)
	near(again.clock, clock + 5.0, "it runs", 0.1)
	_end()


## Nobody gets other cards by putting the round aside.
func test_the_same_cards_are_offered() -> void:
	var field: Battlefield = _field(Setups.round_of(7))
	_play(field, 5.0)
	_rise(field)
	equal(field.state, Battlefield.State.CHOOSING, "cards")
	var again: Battlefield = _resumed(_through_a_file(field.remember()))
	equal(again.state, Battlefield.State.CHOOSING, "they lie there again")
	equal(again.hand.cards.map(_name), field.hand.cards.map(_name), "the same ones")
	again.hand.choose(0)
	equal(again.state, Battlefield.State.RUNNING, "and it goes on")
	_end()


func test_the_boss_is_as_hurt_as_before() -> void:
	var field: Battlefield = _field(Setups.round_of(7))
	field.waves.time = 239.95
	_play(field, 1.0)
	var boss: Boss = field.swarm.boss
	field.swarm.hurt(boss, roundi(boss.hp * 0.4), Vector2.ZERO)
	var again: Battlefield = _resumed(_through_a_file(field.remember()))
	equal([again.swarm.boss.species.number, again.swarm.boss.hp, again.swarm.boss.max_hp, again.swarm.boss.position], [boss.species.number, boss.hp, boss.max_hp, boss.position], "boss")
	again.set_move(Vector2.RIGHT)
	_play(again, 0.5)
	equal(again.swarm.enemies.filter(func(enemy: Enemy) -> bool: return enemy is Boss).size(), 1, "no second one comes")
	again.swarm.hurt(again.swarm.boss, 99999, Vector2.ZERO)
	equal(again.state, Battlefield.State.ENDING, "beaten")
	var later: Battlefield = _resumed(_through_a_file(again.remember()))
	_play(later, 4.0)
	equal([later.state, later.so_far().stages], [Battlefield.State.RESTING, 1], "the rest comes, even if it is put aside right after the last blow")
	var rest: Battlefield = _resumed(_through_a_file(later.remember()))
	equal([rest.state, rest.player.hp], [Battlefield.State.RESTING, later.player.hp], "at the rest it goes on there")
	rest.go_on(Setups.stage_of(3, &"volcano"))
	var on_the_way: Dictionary = _through_a_file(rest.remember())
	check(on_the_way["is_resting"] as bool, "on the way it is still the rest")
	_play(rest, 2.0)
	equal([rest.state, rest.waves.stage, rest.stage.arena], [Battlefield.State.READY, 1, &"volcano"], "and on to the next arena")
	var second: Battlefield = _resumed(_through_a_file(rest.remember()))
	equal([second.waves.stage, second.stage.arena, second.so_far().arenas], [1, &"volcano", rest.so_far().arenas], "there as well")
	_end()


func test_a_lost_round_cannot_go_on() -> void:
	var field: Battlefield = _field(Setups.round_of(7))
	field.second_winds = 0
	field.player.hurt(99999)
	_play(field, 0.1)
	equal(field.remember(), {}, "over")
	_end()


func test_rubbish_is_no_round() -> void:
	var field: Battlefield = _field(Setups.round_of(7))
	var good: Dictionary = _through_a_file(field.remember())
	check(RoundMemory.is_usable(good), "a good one")
	for broken: Array in [["version", 99.0], ["species", 0.0], ["species", 99999.0], ["hp", "a"], ["hp", 0.0], ["setup", null], ["stage", []], ["stage", { "arena": "nowhere" }]]:
		var bad: Dictionary = good.duplicate(true)
		bad[broken[0]] = broken[1]
		check(not RoundMemory.is_usable(bad), "%s is %s" % broken)
	for key: String in good: # what is only half there does not stop the game
		if key in ["version", "species", "hp", "setup", "stage"]:
			continue
		for value: Variant in [null, "x", [null, ["a"], [1.0]], { "a": "b" }]:
			var odd: Dictionary = good.duplicate(true)
			odd[key] = value
			var again: Battlefield = _resumed(odd)
			check(again.state != Battlefield.State.ENDED, "%s as %s" % [key, value])
			_end_last()
	_end()


## The way of the player: start menu, main menu, go on.
func test_through_the_menus() -> void:
	_clean()
	var path: String = _folder + "profile.json"
	var profile: Profile = Profile.load_or_new(path)
	profile.choose_first(4)
	var main: Main = await _started(profile)
	var flow: MenuFlow = main.menus.flow
	main.new_round(profile.setup_for(4, &"village_green"))
	main.steering = Vector2.RIGHT
	await frames(10)
	main.steering = Vector2.ZERO
	main.field.log_book.defeated(16)
	main.field.toggle_pause()
	flow.choose_entry(&"put_aside")
	check(flow.page() is MainPage, "the main menu")
	equal(flow.page().look(&"go").title, "FORTSETZEN", "it waits there")
	equal([profile.numbers.rounds, profile.nest.levels], [0, 0], "nothing is booked")
	var clock: float = main.field.clock
	main.free()
	profile = null

	profile = Profile.load_or_new(path) # another day
	check(profile.has_run(), "it is still there")
	main = await _started(profile)
	flow = main.menus.flow
	flow.choose()
	flow.choose_entry(&"go")
	check(flow.page() is RoundPage, "straight into the round")
	near(main.field.clock, clock, "at the same second")
	equal(main.field.so_far().defeated, 1, "with everybody who was beaten")
	main.field.set_move(Vector2.RIGHT)
	main.field.set_move(Vector2.ZERO)
	main.field.toggle_pause()
	main.field.go_home()
	equal([profile.numbers.rounds, profile.has_run()], [1, false], "it is booked once and waits no more")
	main.free()
	_clean()


## Without closing the game in between: nothing has gone through a file then.
func test_it_goes_on_in_the_same_evening() -> void:
	for moment: Battlefield.State in [Battlefield.State.PAUSED, Battlefield.State.CHOOSING, Battlefield.State.RESTING]:
		var what: String = Battlefield.State.keys()[moment]
		_clean()
		var profile: Profile = Profile.load_or_new(_folder + "profile.json")
		profile.choose_first(4)
		var main: Main = await _started(profile)
		var flow: MenuFlow = main.menus.flow
		main.new_round(profile.setup_for(4, &"village_green"))
		main.field.set_physics_process(false)
		main.field.set_move(Vector2.RIGHT)
		main.field.set_move(Vector2.ZERO)
		main.field.log_book.defeated(16)
		_play(main.field, 3.0)
		match moment:
			Battlefield.State.PAUSED: main.field.toggle_pause()
			Battlefield.State.CHOOSING: _rise(main.field)
			Battlefield.State.RESTING:
				main.field.enter(Battlefield.State.RESTING)
				main.field.rest_started.emit(main.field.so_far())
		equal(main.field.state, moment, what)
		var facts: Array = _facts(main.field)
		for i: int in 2: # and once more
			flow.put_aside()
			check(flow.page() is MainPage and profile.has_run(), "%s: it waits in the main menu" % what)
			flow.choose_entry(&"go")
			check(flow.is_in_round() and profile.has_run(), "%s: it goes on" % what)
			equal(_facts(main.field), facts, "%s: everything is as it was" % what)
		main.free()
		_clean()


## If it cannot go on for whatever reason it must not be lost for that.
func test_a_round_that_cannot_go_on_is_kept() -> void:
	_clean()
	var profile: Profile = Profile.load_or_new(_folder + "profile.json")
	profile.choose_first(4)
	var main: Main = await _started(profile)
	main.new_round(profile.setup_for(4, &"village_green"))
	main.field.log_book.defeated(16)
	main.menus.flow.put_aside()
	profile.run["version"] = 99
	main.menus.flow.choose_entry(&"go")
	check(main.menus.flow.page() is MainPage, "back in the main menu")
	check(profile.has_run(), "it still waits")
	main.free()
	profile = null
	check(Profile.load_or_new(_folder + "profile.json").has_run(), "in the file as well")
	_clean()


func test_a_new_round_costs_the_old_one() -> void:
	_clean()
	var path: String = _folder + "profile.json"
	var profile: Profile = Profile.load_or_new(path)
	profile.choose_first(4)
	var field: Battlefield = _field(profile.setup_for(4, &"village_green"))
	profile.checkpoint(field.so_far(), field.remember())
	_end()
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main()
	flow.open(DeparturePage.new(&"village_green", 4))
	flow.choose_entry(&"go")
	check(flow.page() is NewRoundPage, "it asks first")
	equal(flow.marked(), &"continue", "going on is marked")
	flow.back()
	check(profile.has_run(), "going back changes nothing")
	flow.choose_entry(&"go")
	flow.choose_entry(&"new")
	check(flow.page() is RoundPage, "then the new one begins")
	flow.close_all()
	profile = null
	profile = Profile.load_or_new(path)
	equal([profile.has_run(), profile.recovered, profile.numbers.rounds], [false, null, 0], "and the old one is gone, without having counted")
	_clean()


func test_give_up_works_before_the_first_step() -> void:
	var field: Battlefield = _field(Setups.round_of(7), false)
	field.go_home()
	equal(field.state, Battlefield.State.ENDED, "over")
	_end()


#region Help
## Up to the next choice of cards.
func _rise(field: Battlefield) -> void:
	while not field.round_data.gives_card(field.progress.level + 1):
		field.progress.level += 1
	field.progress.add(field.progress.needed() - field.progress.points)
	field._physics_process(_TICK)


func _name(card: Card) -> String:
	return "%s %s %d" % [card.kind, card.title(), card.level]


func _facts(field: Battlefield) -> Array:
	return [
		field.sheet.species.number, field.progress.level, field.progress.points, field.player.hp, field.player.max_hp, field.player.position,
		field.attacks.slots.map(func(slot: AttackSlot) -> Array: return [slot.attack.key, slot.level]),
		field.sheet.items, field.helpers.present.map(func(helper: Helper) -> Array: return [helper.species.number, helper.slot.level]),
		field.waves.stage, field.waves.time, field.clock, field.second_winds, field.pickups.drops.size(), field.director.factor,
		field.swarm.enemies.map(func(enemy: Enemy) -> Array: return [enemy.species.number, enemy.hp, enemy.max_hp, enemy.level, enemy.position]),
		field.so_far().defeated_by_species, field.so_far().arenas, field.so_far().damage_by_move.size(),
	]


## As if it had been written and read.
func _through_a_file(data: Dictionary) -> Dictionary:
	return JSON.parse_string(JSON.stringify(data, "", false, true))


func _empty() -> Battlefield:
	var screen: SubViewport = SubViewport.new()
	screen.size = ScreenPlan.FIELD
	tree.root.add_child(screen)
	_screens.append(screen)
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	screen.add_child(field)
	field.set_physics_process(false)
	return field


func _field(setup: RoundSetup, walks: bool = true) -> Battlefield:
	var field: Battlefield = _empty()
	field.begin(setup)
	if walks:
		field.set_move(Vector2.RIGHT)
		field.set_move(Vector2.ZERO)
	return field


func _resumed(data: Dictionary) -> Battlefield:
	var field: Battlefield = _empty()
	check(field.resume(data), "it can go on")
	return field


## Takes the first card and never dies.
func _play(field: Battlefield, seconds: float) -> void:
	for i: int in roundi(seconds / _TICK):
		if field.state == Battlefield.State.CHOOSING:
			field.hand.choose(0)
		if field.player.hp > 0:
			field.player.hp = field.player.max_hp
		field._physics_process(_TICK)


func _end_last() -> void:
	(_screens.pop_back() as SubViewport).free()


func _end() -> void:
	while not _screens.is_empty():
		_end_last()


func _started(profile: Profile) -> Main:
	var main: Main = (load("res://src/main/main.tscn") as PackedScene).instantiate()
	main.profile = profile
	tree.root.add_child(main)
	await frames(4)
	return main


func _clean() -> void:
	DirAccess.make_dir_recursive_absolute(_folder)
	for file: String in DirAccess.get_files_at(_folder):
		DirAccess.remove_absolute(_folder + file)
#endregion
