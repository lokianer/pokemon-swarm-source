class_name AttackBook
extends RefCounted
## Makes an attack out of every move of the games: AttackBook.for_move(SpeciesBook.move("ember")).
##
## The form follows from the values of the move, the first rule that fits counts (docs/design.md, section 4).

const _RULES: String = "res://data/attacks/rules.tres"
## By move: the numbers of all kinds that use it when they help. Chosen by hand.
const _HELPERS: String = "res://data/attacks/helpers.json"
## Moves that roll or spin although their target does not say so.
const _ROLLING: Array[String] = ["rollout", "rapid_spin", "gyro_ball", "ice_spinner", "steel_roller"]
## Moves that take a turn to charge or arrive later.
const _CHARGING: Array[String] = ["two_turns_attack", "solar_beam", "semi_invulnerable", "future_sight"]

## Ditto, Farbeagle and Karpador, who learn next to nothing by themselves: everything they are taught counts.
const _GIFTED: Array[int] = [132, 235, 129]
## With so many attacks nobody gets one that its kind cannot learn in the games.
const _ENOUGH: int = 2

static var _possible: Dictionary[int, Array] = {}
static var _loaded: AttackRules
static var _helping: Dictionary[int, String] = {}
static var _attacks: Dictionary[String, AttackData] = {}
static var _balances: Dictionary[int, float] = {}


static func rules() -> AttackRules:
	if _loaded == null:
		_loaded = load(_RULES)
	return _loaded


## Chosen by hand in tools/move_looks.py for nearly every move, the others follow the rules.
static func form_of(move: MoveRecord) -> AttackData.Form:
	var chosen: int = EffectBook.own_form(move.key)
	return chosen as AttackData.Form if chosen >= 0 else form_by_rules(move)


static func form_by_rules(move: MoveRecord) -> AttackData.Form:
	var limits: AttackRules = rules()
	if move.target == MoveRecord.Target.ALL or move.sound or move.explosion:
		return AttackData.Form.QUAKE
	if move.strikes > 1 or move.strikes_vary or (move.type == PokeType.Kind.ELECTRIC and not move.contact):
		return AttackData.Form.CHAIN
	if move.has_extra(MoveExtra.Kind.HOLD) or (move.type == PokeType.Kind.POISON and not move.contact):
		return AttackData.Form.POOL
	if move.effect in _ROLLING or move.target == MoveRecord.Target.RANDOM:
		return AttackData.Form.ORBIT
	if move.contact:
		var fast: bool = move.priority > 0 or move.recoil > 0.0 or move.power >= limits.rush_from
		return AttackData.Form.RUSH if fast else AttackData.Form.SLASH
	if move.target == MoveRecord.Target.FOES or move.wind:
		return AttackData.Form.FAN
	var special: bool = move.category == MoveRecord.Category.SPECIAL
	if move.effect in _CHARGING or move.power >= (limits.impact_from if special else limits.impact_from_physical):
		return AttackData.Form.IMPACT
	if move.pulse or (special and move.power >= limits.beam_from):
		return AttackData.Form.BEAM
	return AttackData.Form.SHOT


## The attack of a move, always the same object.
static func for_move(move: MoveRecord) -> AttackData:
	if not _attacks.has(move.key):
		_attacks[move.key] = _make(move)
	return _attacks[move.key]


## One attack out of two: it has the types and the effects of both and is stronger. It looks as complete as they were from the
## beginning, with each level it only does more damage. It moves like the first one, unless this
## pair of types has a show of its own.
static func fuse(first: AttackData, second: AttackData) -> AttackData:
	var both: String = "%s+%s" % [first.key, second.key]
	if not _attacks.has(both):
		var attack: AttackData = first.duplicate()
		attack.key = both
		attack.move = first.move
		attack.parts = [first, second]
		attack.steps = rules().fused
		attack.factor = attack.steps[attack.steps.size() - 1]
		attack.grow(first.levels[first.levels.size() - 1])
		var show: FusionShow = FusionShow.of(first.type, second.type)
		if show:
			show.shape(attack, strength_of(first.move))
		_attacks[both] = attack
	return _attacks[both]


## Also for "ember+spark". Null if there is no such move.
static func for_key(key: String) -> AttackData:
	var moves: PackedStringArray = key.split("+")
	for move: String in moves:
		if not SpeciesBook.has_move(move):
			return null
	var first: AttackData = for_move(SpeciesBook.move(moves[0]))
	return first if moves.size() == 1 else fuse(first, for_move(SpeciesBook.move(moves[1])))


## Everything this kind can use at this level. First what it has learned itself, the newest last. If that is too little, what it
## can be taught in the games, and what the stages before it know. Only for the few who have next to nothing even then, such as
## Cosmog: what the stages after it know, and then what is usual for its types.
static func learnable(record: SpeciesRecord, level: int) -> Array[AttackData]:
	var moves: Array[MoveRecord] = []
	for move: MoveRecord in record.attacks_at(level):
		if not move in moves:
			moves.append(move)
	var least: int = rules().least_attacks_at(level)
	for learned: LearnedMove in record.taught:
		if (moves.size() < least or record.number in _GIFTED) and learned.level <= level and not learned.move in moves:
			moves.append(learned.move)
	_inherit(moves, _stages_before(record), level, least)
	if moves.size() < _ENOUGH:
		_inherit(moves, _with_later_stages(record).slice(1), level, least)
		for type: PokeType.Kind in record.types:
			for learned: LearnedMove in SpeciesBook.usual_moves(type):
				if moves.size() < least and not learned.move in moves:
					moves.append(learned.move)
	var found: Array[AttackData] = []
	for move: MoveRecord in moves:
		found.append(for_move(move))
	return found


static func _inherit(moves: Array[MoveRecord], from: Array[SpeciesRecord], level: int, least: int) -> void:
	for relative: SpeciesRecord in from:
		for learned: LearnedMove in relative.moves:
			if moves.size() < least and learned.level <= level and not learned.move in moves:
				moves.append(learned.move)


## Everything this kind can ever be offered, each with the first level for that.
static func possible(record: SpeciesRecord) -> Array[LearnedMove]:
	if _possible.has(record.number):
		return _possible[record.number]
	var levels: Array[int] = [rules().start_level] # between these nothing changes
	for learned: LearnedMove in record.moves + record.taught:
		levels.append(learned.level)
	levels.append_array(rules().least_attacks_from)
	for relative: SpeciesRecord in _stages_before(record) + _with_later_stages(record).slice(1):
		for learned: LearnedMove in relative.moves:
			levels.append(learned.level)
	levels.sort()
	var seen: Dictionary[String, bool] = {}
	var found: Array[LearnedMove] = []
	var last: int = 0
	for level: int in levels:
		if level <= last or level < rules().start_level:
			continue
		last = level
		for attack: AttackData in learnable(record, level):
			if not seen.has(attack.key):
				seen[attack.key] = true
				found.append(LearnedMove.new(level, attack.move))
	_possible[record.number] = found
	return found


## What it begins a round with: something of its own type, if it knows that already.
static func first_for(record: SpeciesRecord) -> AttackData:
	var known: Array[AttackData] = learnable(record, rules().start_level)
	for attack: AttackData in known:
		if attack.type in record.types:
			return attack
	return known[0]


## The one attack it uses as a helper.
static func for_helper(record: SpeciesRecord) -> AttackData:
	if _helping.is_empty():
		var chosen: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_HELPERS))
		for key: String in chosen:
			for number: float in chosen[key]:
				_helping[int(number)] = key
	return for_key(_helping[record.number])


## How strong a move is compared to a usual one. The power of the games counts only in part, so that Raupy can play next to Mewtu.
static func strength_of(move: MoveRecord) -> float:
	var limits: AttackRules = rules()
	var power: float = move.power * (limits.usual_strikes if move.strikes_vary else float(move.strikes))
	if move.power == 0:
		power = limits.usual_power
	return pow(clampf(power, limits.least_power, limits.most_power) / limits.usual_power, limits.power_share)


## Factor for a move that depends on weight, in kilograms, by the steps of the games. 1 for all others, and if nobody knows the weight.
static func weight_factor(move: MoveRecord, user: float, target: float) -> float:
	if move.weighs == MoveRecord.Weighs.NOBODY or user <= 0.0 or target <= 0.0:
		return 1.0
	var steps: PackedFloat32Array = [0.0, 2.0, 3.0, 4.0, 5.0]
	if move.weighs == MoveRecord.Weighs.TARGET:
		steps = [10.0, 25.0, 50.0, 100.0, 200.0]
	var worth: float = target if move.weighs == MoveRecord.Weighs.TARGET else user / target
	var power: float = 20.0
	for step: float in steps:
		power += 20.0 if worth >= step else 0.0
	var limits: AttackRules = rules()
	return pow(clampf(power, limits.least_power, limits.most_power) / limits.usual_power, limits.power_share)


## What the four best attacks of a kind do together at this level compared to those of others. Without its balance.
static func might_at(record: SpeciesRecord, level: int) -> float:
	var formula: SpeciesRules = SpeciesRules.values()
	var found: PackedFloat32Array = []
	for attack: AttackData in learnable(record, level):
		var base: int = record.special_attack if attack.move.category == MoveRecord.Category.SPECIAL else record.attack
		found.append(strength_of(attack.move) * formula.value(base) * (rules().own_type if attack.type in record.types else 1.0))
	found.sort()
	var sum: float = 0.0
	for i: int in mini(rules().slots, found.size()):
		sum += found[found.size() - 1 - i]
	var missing: int = maxi(0, rules().slots - found.size()) # the few get all the cards, which makes up for half of that
	return sum * (1.0 + 0.5 * missing / found.size())


## Factor on the attack of a kind that brings all of them closer together. Most of it is one number for the whole family.
static func balance_of(record: SpeciesRecord) -> float:
	if record.is_form: # its higher values are worth something
		return balance_of(SpeciesBook.record(record.number))
	if not _balances.has(record.number):
		var values: LeaderRules = LeaderRules.values()
		var family: float = 0.0
		var relatives: Array[SpeciesRecord] = _with_later_stages(record.first_stage())
		for relative: SpeciesRecord in relatives:
			family += log(usual_might_of(relative)) / relatives.size()
		var own: float = usual_might_of(record)
		var evened: float = own * pow(values.usual_might / exp(family), values.evening)
		var balance: float = clampf(evened, values.usual_might / values.most_apart, values.usual_might * values.most_apart) / own
		if record.evolves_from > 0: # nobody gets weaker by evolving, not even Durengard with the shield before its body
			var before: SpeciesRecord = SpeciesBook.record(record.evolves_from)
			balance = maxf(balance, balance_of(before) * SpeciesRules.values().value(before.best_attack()) / SpeciesRules.values().value(record.best_attack()))
		_balances[record.number] = balance
	return _balances[record.number]


## Over all levels at which the kinds are compared.
static func usual_might_of(record: SpeciesRecord) -> float:
	var levels: PackedInt32Array = LeaderRules.values().compared_at
	var sum: float = 0.0
	for level: int in levels:
		sum += log(might_at(record, level))
	return exp(sum / levels.size())


## The closest first.
static func _stages_before(record: SpeciesRecord) -> Array[SpeciesRecord]:
	var line: Array[SpeciesRecord] = []
	var stage: SpeciesRecord = record
	while stage.evolves_from > 0:
		stage = SpeciesBook.record(stage.evolves_from)
		line.append(stage)
	return line


## Itself and everything it can evolve into, the closest first.
static func _with_later_stages(record: SpeciesRecord) -> Array[SpeciesRecord]:
	var found: Array[SpeciesRecord] = [record]
	var next: int = 0
	while next < found.size():
		for evolution: EvolutionRecord in found[next].evolutions:
			var into: SpeciesRecord = SpeciesBook.record(evolution.into)
			if not into in found:
				found.append(into)
		next += 1
	return found


static func _make(move: MoveRecord) -> AttackData:
	var attack: AttackData = AttackData.new()
	attack.move = move
	attack.key = move.key
	attack.type = move.type
	attack.form = form_of(move)
	var form: AttackForm = rules().forms[attack.form]
	attack.reach = form.reach
	attack.shot_speed = form.speed
	attack.text = form.text
	attack.icon = EffectBook.icon_of(move, attack.form)
	if move.drain > 0.0:
		attack.extra = "Heilt dich."
	elif not move.extras.is_empty():
		attack.extra = MoveExtra.TEXTS[move.extras[0].kind]
	elif move.weighs != MoveRecord.Weighs.NOBODY:
		attack.extra = "Stärker gegen schwere Gegner." if move.weighs == MoveRecord.Weighs.TARGET else "Stärker, je schwerer du bist."
	for shared: AttackLevel in form.levels:
		var level: AttackLevel = shared.duplicate()
		level.power *= rules().overall * form.factor * strength_of(move)
		attack.levels.append(level)
	return attack
