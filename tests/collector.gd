class_name Collector
extends RefCounted
## Plays for the collection without a battlefield. What happens in a round is made up, everything else goes the way of the menus:
## mostly it presses the button next to the first goal, sometimes it takes another offer, pins something or stays for more stages.
## It takes the cards of the nest by chance.

## As in the rounds of the bots: enemies of the first, second and third stage, and the level at the end of each.
const _ENEMIES: Array[int] = [1130, 1850, 2400]
const _LEVELS: Array[int] = [46, 75, 88]
const _GROUPS: int = 30 # enemies fall in so many groups of the same kind per stage, that is faster

var profile: Profile
var rng: RandomNumberGenerator = RandomNumberGenerator.new()
var rounds: int = 0
## What must not happen, as text.
var complaints: Array[String] = []
## Rounds in which a mark had to wait, because everything was in the bag.
var waited: int = 0


func _init(played: Profile, luck: int) -> void:
	profile = played
	rng.seed = luck
	profile.clock = func() -> float: return 0.0
	profile.choose_first(profile.first_choices()[rng.randi_range(0, 2)])


func is_complete() -> bool:
	return profile.owned().size() == SpeciesBook.count()


func play_round() -> RoundReward:
	rounds += 1
	if rng.randf() < 0.05:
		profile.pinned = SpeciesBook.numbers_up_to(profile.open_generation())[rng.randi_range(0, SpeciesBook.numbers_up_to(profile.open_generation()).size() - 1)]
	var setup: RoundSetup = _choose()
	var stage: StageSetup = setup.stage
	var result: RoundResult = RoundResult.new()
	result.world_seed = setup.world_seed
	result.director = setup.director
	result.leader_stages = [setup.leader]
	var most: int = rng.randi_range(1, 3)
	for i: int in most:
		result.arenas.append(stage.arena)
		result.level = roundi(_LEVELS[i] * rng.randf_range(0.8, 1.2))
		result.seconds += rng.randi_range(270, 330)
		_defeat_many(stage, roundi(_ENEMIES[i] * rng.randf_range(0.7, 1.3)), result)
		while setup.next_stage(result.leader_stages[-1], result.level) > 0:
			result.leader_stages.append(setup.next_stage(result.leader_stages[-1], result.level))
		var has_fallen: bool = rng.randf() < 0.1 * (i + 1)
		_fight(stage, has_fallen, result)
		if has_fallen:
			break
		if i < most - 1:
			stage = profile.offers(result)[rng.randi_range(0, 2)].stage
	result.won = result.stages > 0
	var reward: RoundReward = profile.finish_round(result)
	_open_marks()
	if not profile.starters().is_empty():
		profile.choose_starter(profile.starters()[rng.randi_range(0, 2)])
	return reward


func _choose() -> RoundSetup:
	if rng.randf() < 0.7:
		var goal: Goal = profile.goals()[0]
		return profile.setup_for(goal.leader, goal.arena, goal.number)
	var offer: ArenaOffer = profile.offers()[rng.randi_range(0, 2)]
	return profile.setup_for(offer.leader, offer.arena)


func _defeat_many(stage: StageSetup, amount: int, result: RoundResult) -> void:
	var arena: ArenaTable.Arena = ArenaTable.find(stage.arena)
	var shares: PackedFloat32Array = []
	for type: PokeType.Kind in arena.types:
		shares.append(arena.shares[type])
	for i: int in _GROUPS:
		var family: PackedInt32Array = FamilyBook.of(profile.open_generation()).members(stage.family_on(arena.types[rng.rand_weighted(shares)], rng))
		var number: int = family[rng.randi_range(0, family.size() - 1)]
		result.defeated_by_species[number] = result.defeated_by_species.get(number, 0) + floori(float(amount) / _GROUPS)
		result.defeated += floori(float(amount) / _GROUPS)


func _fight(stage: StageSetup, has_fallen: bool, result: RoundResult) -> void:
	var damage: float = minf(stage.boss_health, (rng.randf() if has_fallen else 1.0) / stage.boss_fights)
	result.boss_damage[stage.boss] = result.boss_damage.get(stage.boss, 0.0) + damage
	if not has_fallen:
		result.stages += 1
		if stage.boss_health - damage < 0.001:
			result.bosses.append(stage.boss)


## Second eggs are left alone, somebody who is missing comes first. Every other card has to bring something new, and there has to be one as long as the nest can help at all.
func _open_marks() -> void:
	while profile.nest.open_marks > 0:
		for second: NestCard in profile.nest.choices().filter(func(one: NestCard) -> bool: return one.is_second):
			if profile.is_shiny(second.number) or not profile.is_owned(second.number):
				complaints.append("round %d: „%s“ is of no use" % [rounds, second.title()])
		var cards: Array[NestCard] = profile.nest.choices().filter(func(one: NestCard) -> bool: return not one.is_second)
		if cards.is_empty():
			waited += 1
			if profile.bag().is_empty() and profile.owned().size() < SpeciesBook.numbers_up_to(profile.open_generation()).size():
				complaints.append("round %d: a mark is of no use" % rounds)
			return
		for card: NestCard in cards:
			if profile.is_shiny(card.brings()) if card.is_shiny else profile.is_owned(card.brings()):
				complaints.append("round %d: „%s“ is of no use" % [rounds, card.title()])
		var card: NestCard = cards[rng.randi_range(0, cards.size() - 1)]
		var opened: NestResult = profile.nest.take(profile.nest.choices().find(card))
		if opened.number == 0 and opened.thing == null and opened.legend == null:
			complaints.append("round %d: nothing came out of „%s“" % [rounds, card.title()])
