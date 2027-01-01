class_name RoundBooking
extends RefCounted
## Enters a round into the Collection: defeated enemies, evolutions, shiny ones, bosses, badges and what the leader did.

var _collection: Collection


func _init(collection: Collection) -> void:
	_collection = collection


## Everything a round has changed: defeated enemies, evolutions, legends, and what the leader did.
func book(result: RoundResult) -> RoundReward:
	var reward: RoundReward = RoundReward.new()
	var before: int = _collection.generation
	_collection.round_arena = result.arenas[-1] if not result.arenas.is_empty() else &""
	_book_defeated(result, _count_rivals(result), reward)
	_book_evolutions(result, reward)
	_book_shinies(result, reward)
	_book_bosses(result, reward)
	_book_leader(result, reward)
	for id: int in result.badges:
		if GymBook.find(id) and not id in _collection.badges:
			_collection.badges.append(id)
			reward.badges.append(id)
	reward.opened_generation = _collection.generation if _collection.generation > before else 0
	return reward


func _book_defeated(result: RoundResult, partners: Array[int], reward: RoundReward) -> void:
	var before: Dictionary[int, int] = {}
	var seconds: Dictionary[int, int] = {}
	for number: int in result.defeated_by_species:
		if result.defeated_by_species[number] <= 0 or not FamilyBook.exists(number) or _collection.way_to(number) == FamilyBook.Way.LATER:
			continue
		var first: int = _collection.first_stage(number)
		if not before.has(first):
			before[first] = _collection.paid_of_family(first)
			if _collection.wants_second(first):
				seconds[first] = _collection.paid_for_second(first)
		_collection.count(number, result.defeated_by_species[number])
	for first: int in result.fossils:
		_pay(first, before)
	for partner: int in partners:
		_pay(_present(partner, reward), before)
	for first: int in before:
		if _collection.way_to(first) == FamilyBook.Way.EGG and not _collection.owns(first):
			var step: FamilyStep = FamilyStep.new()
			step.number = first
			step.before = before[first]
			step.after = _collection.paid_of_family(first)
			step.price = _collection.price(first)
			reward.families.append(step)
	for first: int in seconds: # only those that are ready now, there are too many others
		var step: FamilyStep = FamilyStep.new()
		step.number = first
		step.before = seconds[first]
		step.after = _collection.paid_for_second(first)
		step.price = _collection.price(first)
		step.is_second = true
		if step.is_new_egg():
			reward.families.append(step)
	reward.families.sort_custom(FamilyStep.is_first)


## Counts the wins over the rival. Gives back the partners that some of them bring.
func _count_rivals(result: RoundResult) -> Array[int]:
	var partners: Array[int] = []
	for partner: int in result.rivals:
		_collection.rival_wins += 1
		if RivalBook.brings_egg(_collection.rival_wins):
			partners.append(partner)
	return partners


## The egg of the partner, or of another one if this one is there already. If nobody of them is missing, the next
## egg of one of them has a better chance to be shiny. Gives back whose egg it is, 0 for none.
func _present(partner: int, reward: RoundReward) -> int:
	var others: Array[int] = [partner]
	others.append_array(RivalBook.partners(_collection.generation))
	for number: int in others:
		if number in _collection.missing() and _collection.way_to(number) == FamilyBook.Way.EGG and not _collection.is_ready(number):
			return number
	for number: int in others:
		if _collection.brighten_egg(number):
			reward.bright_eggs.append(number)
			break
	return 0


## All of an egg at once.
func _pay(first: int, before: Dictionary[int, int]) -> void:
	if first in _collection.missing() and _collection.way_to(first) == FamilyBook.Way.EGG:
		if not before.has(first):
			before[first] = _collection.paid_of_family(first)
		_collection.pay_egg(first)


## A beaten shiny one gives the next egg of its family a better chance.
func _book_shinies(result: RoundResult, reward: RoundReward) -> void:
	for number: int in result.shinies:
		if _collection.way_to(number) == FamilyBook.Way.LATER:
			continue
		var first: int = _collection.first_stage(number)
		if _collection.brighten_egg(first):
			reward.bright_eggs.append(first)


func _book_evolutions(result: RoundResult, reward: RoundReward) -> void:
	var stages: Array[int] = result.leader_stages
	for i: int in range(1, stages.size()):
		var is_real: bool = _collection.owns(stages[i - 1]) and EvolutionThing.new(stages[i - 1], stages[i]).evolution() != null
		var shiny: bool = _collection.is_shiny(stages[i - 1])
		if is_real and _collection.add(stages[i], shiny, DexEntry.Origin.EVOLUTION):
			_collection.rename(stages[i], _collection.nickname(stages[i - 1]))
			reward.new_species.append(stages[i])
		elif is_real and shiny and _collection.make_shiny(stages[i]):
			reward.new_shinies.append(stages[i])


func _book_bosses(result: RoundResult, reward: RoundReward) -> void:
	var fought: Dictionary[int, float] = {}
	for number: int in result.bosses:
		fought[number] = 0.0
	fought.merge(result.boss_damage, true)
	for number: int in fought:
		if not FamilyBook.exists(number):
			continue
		_collection.meet(number)
		if result.challenge or _collection.way_to(number) != FamilyBook.Way.LEGEND or _collection.owns(number):
			continue
		var step: LegendStep = LegendStep.new()
		step.number = number
		step.before = _collection.health(number)
		_collection.hurt(number, maxf(0.0, fought[number]) if is_finite(fought[number]) else 0.0)
		step.after = _collection.health(number)
		if number in result.bosses or _collection.fights_left(number) == 0:
			step.after = 0.0
			for id: StringName in result.arenas: # caught in the last one that suits it
				if ArenaTable.find(id) in ArenaTable.homes_of(number, _collection.generation):
					_collection.round_arena = id
			if _collection.add(number, false, DexEntry.Origin.BOSS):
				reward.new_species.append(number)
		reward.legends.append(step)


func _book_leader(result: RoundResult, reward: RoundReward) -> void:
	for number: int in result.leader_stages:
		if not _collection.owns(number):
			continue
		var before: Array[Mastery.Task] = Mastery.finished(_collection.entry(number))
		_collection.note_lead(number, result)
		var after: Array[Mastery.Task] = Mastery.finished(_collection.entry(number))
		if after.size() > before.size():
			reward.mastery[number] = after.filter(func(task: Mastery.Task) -> bool: return not task in before)
	if result.finale_boss > 0: # for what it was in that fight
		var last: int = result.leader_stages[-1] if not result.leader_stages.is_empty() else 0
		if _collection.owns(last) and _collection.crown(last):
			reward.crowned = last
