class_name GoalFinder
extends RefCounted
## Finds everything that can be reached soon and puts it in order. Only for Profile.goals().

var _collection: Collection
var _nest: Nest
var _numbers: PlayerNumbers
var _planner: RoundPlanner
var _next: int # step on the way to the pinned species, 0 for none
var _rules: GrowthRules


func _init(collection: Collection, nest: Nest, numbers: PlayerNumbers, planner: RoundPlanner, pinned: int, rules: GrowthRules = GrowthRules.values()) -> void:
	_collection = collection
	_nest = nest
	_numbers = numbers
	_planner = planner
	_next = collection.next_step_to(pinned) if pinned > 0 else 0
	_rules = rules


## Open marks, then the pinned species if it is near, then by whole rounds. If two take equally many, the kind decides.
func find() -> Array[Goal]:
	var all: Array[Goal] = _nearest(_evolutions()) + _nearest(_eggs()) + _nearest(_legends())
	all.append(_nest_goal(all))
	if _nest.open_marks > 0 and not _nest.choices().is_empty():
		all.append(_card_goal(all))
	var order: Dictionary[Goal, Vector4] = {}
	for goal: Goal in all:
		var place: float = ceilf(goal.rounds)
		if goal.is_pinned and goal.rounds <= _rules.pinned_first_within:
			place = -1.0
		if goal.kind == Goal.Kind.CARD:
			place = -2.0
		order[goal] = Vector4(place, goal.kind, goal.rounds, goal.number)
	all.sort_custom(func(a: Goal, b: Goal) -> bool: return order[a] < order[b])
	return all


func _evolutions() -> Array[Goal]:
	var found: Array[Goal] = []
	var steps: Array[EvolutionThing] = _collection.steps(FamilyBook.Way.LEVEL).filter(func(step: EvolutionThing) -> bool: return not _collection.is_in_bag(step.into))
	for step: EvolutionThing in _collection.steps(FamilyBook.Way.FRIENDSHIP):
		if not _collection.is_in_bag(step.into):
			var left: int = _rules.rounds_to_evolve(_collection.rounds_led(step.from))
			var friend: Goal = _make(Goal.Kind.EVOLVE, step.into, left + 1)
			friend.share = 1.0 - float(left) / _rules.rounds_to_evolve(0)
			found.append(friend)
	for step: EvolutionThing in steps + _collection.bag():
		var is_ready: bool = _collection.is_in_bag(step.into)
		var level: int = _rules.thing_level if is_ready else step.evolution().level
		var goal: Goal = _make(Goal.Kind.EVOLVE, step.into, level / _numbers.usual_levels())
		goal.share = 1.0 if is_ready else minf(1.0, float(_collection.entry(step.from).best_level) / level)
		found.append(goal)
	return found


func _eggs() -> Array[Goal]:
	var found: Array[Goal] = []
	for number: int in _collection.unpaid_eggs():
		var paid: int = _collection.defeated_of_family(number)
		var goal: Goal = _make(Goal.Kind.EGG, number, (_collection.price(number) - paid) / (_numbers.usual_defeated() * _rules.target_share))
		goal.share = float(paid) / _collection.price(number)
		found.append(goal)
	return found


## Only those that wait for sure.
func _legends() -> Array[Goal]:
	var found: Array[Goal] = []
	for number: int in _planner.certain_legends():
		var goal: Goal = _make(Goal.Kind.LEGEND, number, _collection.fights_left(number))
		goal.share = 1.0 - _collection.health(number)
		found.append(goal)
	for number: int in _planner.quiet_legends():
		var rounds: float = _collection.open_needs(number).size()
		if LegendBook.needs(number).is_empty():
			rounds = _collection.left_to_call(number) / (_numbers.usual_defeated() * _rules.target_share)
		found.append(_make(Goal.Kind.LEGEND, number, rounds + _collection.fights_left(number)))
	return found


func _make(kind: Goal.Kind, number: int, rounds: float) -> Goal:
	var goal: Goal = Goal.new()
	goal.kind = kind
	goal.number = number
	goal.rounds = rounds
	goal.is_pinned = number > 0 and number == _next
	goal.sentence = Goal.sentence_for(_collection, number) if number > 0 else ""
	return goal


## The pinned one and the nearest others that can really be played for.
func _nearest(goals: Array[Goal]) -> Array[Goal]:
	goals.sort_custom(func(a: Goal, b: Goal) -> bool:
		if a.is_pinned != b.is_pinned:
			return a.is_pinned
		return a.rounds < b.rounds if a.rounds != b.rounds else a.number < b.number)
	var found: Array[Goal] = []
	for goal: Goal in goals:
		if found.size() == _rules.goals_per_kind:
			break
		var arenas: Array[ArenaTable.Arena] = _planner.arenas_for(goal.number)
		if not arenas.is_empty():
			goal.arena = arenas[0].id
			goal.leader = _planner.leader_for(goal.number, goal.arena)
			found.append(goal)
	return found


## Levels are to be had everywhere, so it goes where the nearest of the other goals is.
func _nest_goal(others: Array[Goal]) -> Goal:
	var left: int = _rules.mark_levels - _nest.levels
	var goal: Goal = _make(Goal.Kind.NEST, 0, left / _numbers.usual_levels())
	goal.share = float(_nest.levels) / _rules.mark_levels
	goal.sentence = Say.text("Noch %s Level bis zur nächsten Marke.") % LocalText.count(left)
	if _nest.is_golden(_nest.open_marks):
		goal.sentence = Say.text("Noch %s Level bis zur goldenen Marke (Shiny-Chance %s).") % [LocalText.count(left), LocalText.percent(_nest.shiny_chance)]
	if _next > 0 and _collection.is_ready(_next):
		goal.sentence = Say.text("Noch %s Level bis zum Ei von %s.") % [LocalText.count(left), SpeciesBook.record(_next).title]
		goal.number = _next
		goal.is_pinned = true
	elif _next > 0 and _collection.way_to(_next) == FamilyBook.Way.THING and not _collection.is_in_bag(_next):
		var thing: EvolutionThing = EvolutionThing.new(SpeciesBook.record(_next).evolves_from, _next)
		goal.sentence = Say.text("Noch %s Level bis „%s“ für %s.") % [LocalText.count(left), thing.title(), SpeciesBook.record(thing.from).title]
		goal.number = _next
		goal.is_pinned = true
	_go_along(goal, others)
	return goal


func _card_goal(others: Array[Goal]) -> Goal:
	var goal: Goal = _make(Goal.Kind.CARD, 0, 0.0)
	goal.share = 1.0
	goal.sentence = Say.text("Im Nest ist 1 Marke bereit.") if _nest.open_marks == 1 else Say.text("Im Nest sind %s Marken bereit.") % LocalText.count(_nest.open_marks)
	_go_along(goal, others)
	return goal


func _go_along(goal: Goal, others: Array[Goal]) -> void:
	var nearest: Goal = null
	for other: Goal in others:
		if nearest == null or other.rounds < nearest.rounds:
			nearest = other
	if nearest != null:
		goal.arena = nearest.arena
		goal.leader = nearest.leader
	else:
		goal.arena = _planner.stage_for(&"").arena
		goal.leader = _planner.best_leader(goal.arena)
