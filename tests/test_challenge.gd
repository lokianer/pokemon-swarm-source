extends TestCase
## Own challenges: the code, what the rules do, and what a try brings.

const _TICK: float = 1.0 / 60.0

var _screen: SubViewport
var _field: Battlefield


func test_every_arena_has_a_place() -> void:
	for arena: ArenaData in ArenaBook.all():
		check(arena.id in Challenge.ARENAS, "%s can stand in a code. New ones belong to the end of the list." % arena.id)
	equal(Challenge.ARENAS.size(), ArenaBook.all().size(), "and nobody else")
	equal(Challenge.ARENAS[0], &"alley", "the order never changes")


func test_a_code_keeps_everything() -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 5
	var codes: Dictionary[String, bool] = {}
	for i: int in 400:
		var made: Challenge = _any(rng)
		var code: String = made.code()
		equal(code.length(), 14, "twelve signs and two lines")
		var read: Challenge = Challenge.read(" %s " % code.to_lower())
		check(read != null, "%s can be read" % code)
		if read:
			equal([read.arena, read.boss, read.aim, read.grade, read.rules, read.type, read.generation, read.world], [made.arena, made.boss, made.aim, made.grade, made.rules, made.type, made.generation, made.world], code)
		codes[code] = true
	check(codes.size() > 395, "hardly two are the same")


func test_a_wrong_code_is_found_out() -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 6
	var slipped: int = 0
	for i: int in 2000:
		var code: String = Challenge.clean(_any(rng).code())
		var at: int = rng.randi() % code.length()
		code[at] = Challenge.SIGNS[(Challenge.SIGNS.find(code[at]) + rng.randi_range(1, 31)) % 32]
		slipped += 1 if Challenge.read(code) else 0
	check(slipped < 30, "%d of 2000 with one wrong sign" % slipped)
	for text: String in ["", "ABC", "0000-0000-0000", "ABCD-EFGH-JKLM-NPQR"]:
		check(Challenge.read(text) == null, "nobody means %s" % text)


## The same world and enemies for a newcomer and for somebody who has everything.
func test_it_is_the_same_for_everybody() -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	for i: int in 12:
		var made: Challenge = _any(rng)
		made.type = -1
		var one: RoundSetup = Profiles.newcomer().challenge_setup(made)
		var other: RoundSetup = Profiles.everything().challenge_setup(made)
		equal([one.world_seed, one.stage.arena, one.stage.families, one.stage.boss, one.generation, one.director, one.grade], [other.world_seed, other.stage.arena, other.stage.families, other.stage.boss, other.generation, other.director, other.grade], made.code())
		equal([other.badges, other.hearts, other.stars, other.coins, other.gift, other.nature, other.perks.size()], [0, 0, 0, 0, "", "", 0], "without advantages")
		equal(one.stage.boss if made.boss > 0 else 0, made.boss, "the boss that was asked for")


func test_only_a_type_can_lead() -> void:
	var profile: Profile = Profiles.newcomer() # it has only the family of Glumanda
	var made: Challenge = profile.new_challenge(profile.arenas()[0])
	made.type = PokeType.Kind.FIRE
	check(made.allows(profile.best_for(made)) and profile.is_owned(profile.best_for(made)), "of this type")
	equal(profile.challenge_setup(made, 1).leader, profile.best_for(made), "in place of somebody else")
	made.type = PokeType.Kind.ICE
	equal(profile.best_for(made), 0, "nobody")


func test_a_stage_ends_with_its_boss() -> void:
	_begin([], Challenge.Aim.STAGE)
	_field.waves.time = 239.95
	_steps(0.3)
	check(_field.swarm.boss != null and _field.swarm.boss.species.number == 143, "the chosen boss")
	var again: Battlefield = _make()
	check(again.resume(JSON.parse_string(JSON.stringify(_field.remember())) as Dictionary), "it can be saved")
	equal(again.setup.challenge.code(), _field.setup.challenge.code(), "with its rules")
	_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
	_steps(20.0)
	equal([_field.state, _field.so_far().won, _field.so_far().stages], [Battlefield.State.ENDED, true, 1], "won, without a rest")
	_end()


func test_only_the_boss() -> void:
	_begin([], Challenge.Aim.BOSS)
	_steps(12.0)
	equal(_field.progress.level, 30, "it begins with levels")
	check(_field.swarm.boss != null, "the boss is there")
	_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
	_steps(20.0)
	equal([_field.state, _field.so_far().won, _field.so_far().stages], [Battlefield.State.ENDED, true, 1], "one is enough")
	_end()


func test_endless_with_the_same_boss() -> void:
	_begin([], Challenge.Aim.ENDLESS)
	for i: int in 2:
		_field.waves.time = 239.95
		_steps(0.3)
		equal(_field.swarm.boss.species.number if _field.swarm.boss else 0, 143, "again")
		_field.swarm.hurt(_field.swarm.boss, 9999999, Vector2.ZERO)
		_steps(0.5)
	equal([_field.state, _field.waves.stage, _field.so_far().won], [Battlefield.State.RUNNING, 2, false], "it goes on")
	_end()


func test_what_the_rules_do() -> void:
	_begin([], Challenge.Aim.STAGE)
	var usual: int = _field.player.max_hp
	_end()
	var all: Array[Challenge.Rule] = []
	all.assign(Challenge.Rule.values())
	_begin(all, Challenge.Aim.BOSS)
	check(absi(_field.player.max_hp * 2 - usual) <= 2, "half the health")
	check(_field.swarm.haste > 1.0, "fast enemies")
	_steps(12.0)
	equal([_field.attacks.slots.size(), _field.sheet.items.size(), _field.helpers.present.size()], [1, 0, 0], "one attack and nothing else")
	equal(_field.setup.next_stage(_field.sheet.species.number, 99), 0, "it stays as it is")
	_field.player.hp = 5
	_field.player.heal(50)
	_field.player.mend(50.0)
	equal(_field.player.hp, 5, "nothing heals")
	_field.second_winds = 1
	_field._catch_breath()
	check(_field.player.hp > 5, "but it gets up again")
	_field.finds.balls = 1
	var level: int = _field.progress.level
	check(not _field.finds.open_ball() and _field.progress.can_rise() or _field.progress.level > level, "a ball gives experience")
	_end()


func test_tries_are_kept() -> void:
	var profile: Profile = Profiles.evenings()
	var made: Challenge = profile.new_challenge(profile.arenas()[0])
	made.boss = 150
	made.rules = [Challenge.Rule.NO_ITEMS]
	var result: RoundResult = RoundResult.new()
	result.mode = RoundMode.Kind.CHALLENGE
	result.challenge = made.code()
	result.defeated = 10
	result.level = 50
	result.seconds = 200
	result.leader_stages = [4]
	check(not profile.finish_round(result).is_best_try, "a lost one has no time")
	result.won = true
	result.stages = 1
	result.bosses = [150]
	var had: bool = profile.is_owned(150)
	check(profile.finish_round(result).is_best_try, "the first win")
	equal(profile.is_owned(150), had, "nobody catches a legend here")
	result.seconds = 240
	check(not profile.finish_round(result).is_best_try, "slower")
	var entry: ChallengeBook.Entry = Profile.new(profile.to_table()).challenges.find(made.code())
	equal([entry.tries, entry.seconds, entry.leader], [3, 200, 4], "it is saved")
	equal(GrowthRules.values().levels_of(result), Vector2i(66, 11), "ten percent more for a rule")
	made.aim = Challenge.Aim.BOSS
	result.challenge = made.code()
	equal(GrowthRules.values().levels_of(result), Vector2i(14, 0), "a quarter for the boss alone")


func test_play_it_again() -> void:
	var profile: Profile = Profiles.evenings()
	var made: Challenge = profile.new_challenge(profile.arenas()[0])
	var result: RoundResult = RoundResult.new()
	result.mode = RoundMode.Kind.CHALLENGE
	result.challenge = made.code()
	result.level = 12
	result.seconds = 90
	result.leader_stages = [4]
	var page: ResultPage = ResultPage.new(profile.finish_round(result), result)
	var flow: MenuFlow = MenuFlow.new(profile)
	flow.open_main(page)
	page._age = 9999.0
	page.choose(&"go")
	var next: ChallengeStartPage = flow.page() as ChallengeStartPage
	check(next != null and next.challenge.code() == made.code() and next.leader == 4, "the same one")


func _any(rng: RandomNumberGenerator) -> Challenge:
	var made: Challenge = Challenge.new()
	made.generation = rng.randi_range(1, 9)
	var open: Array[ArenaTable.Arena] = ArenaTable.open_in(made.generation)
	made.arena = open[rng.randi() % open.size()].id
	var strong: PackedInt32Array = FamilyBook.of(made.generation).strongest_of(rng.randi_range(0, 17) as PokeType.Kind)
	made.boss = strong[rng.randi() % strong.size()] if rng.randf() < 0.7 else 0
	made.aim = rng.randi_range(0, 2) as Challenge.Aim
	made.grade = rng.randi_range(0, 3)
	made.type = rng.randi_range(-1, 17)
	made.world = rng.randi_range(0, Challenge.WORLDS - 1)
	for rule: Challenge.Rule in Challenge.Rule.values() as Array[Challenge.Rule]:
		if rng.randf() < 0.4:
			made.turn(rule)
	return made


func _begin(rules: Array[Challenge.Rule], aim: Challenge.Aim) -> void:
	var profile: Profile = Profiles.evenings()
	var made: Challenge = profile.new_challenge(profile.arenas()[0])
	made.boss = 143
	made.aim = aim
	made.rules = rules
	made.world = 3
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = _make()
	_field.begin(profile.challenge_setup(made, 4))
	_field.swarm.most = 0
	_field.swarm.most_on_top = 0
	_field.set_move(Vector2.RIGHT)
	_field.set_move(Vector2.ZERO)


func _make() -> Battlefield:
	var field: Battlefield = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(field)
	field.set_physics_process(false)
	return field


func _steps(seconds: float) -> void:
	for i: int in maxi(1, roundi(seconds / _TICK)):
		if _field.state == Battlefield.State.CHOOSING:
			_field.hand.choose(0)
		_field.player.revive(9999)
		_field._physics_process(_TICK)


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
