class_name RoundLog
extends RefCounted
## Writes down what happens in a round. The Profile learns it through a RoundResult.

var _notes: RoundResult = RoundResult.new()
var _since_entry: int = 0 # damage since the last entry of the history


func _init(setup: RoundSetup) -> void:
	_notes.world_seed = setup.world_seed
	_notes.leader_stages = [setup.leader]
	_notes.mode = setup.mode
	_notes.day = setup.day
	_notes.league = setup.league
	_notes.challenge = setup.challenge.code() if setup.challenge else ""
	_notes.gift = setup.gift
	_notes.grade = setup.grade


## Goes on writing where another one has stopped.
func take_over(notes: RoundResult) -> void:
	notes.world_seed = _notes.world_seed
	notes.mode = _notes.mode
	notes.day = _notes.day
	notes.league = _notes.league
	notes.challenge = _notes.challenge
	notes.gift = _notes.gift
	notes.grade = _notes.grade
	_notes = notes


func arrived_in(arena: StringName) -> void:
	_notes.arenas.append(arena)


func evolved_into(number: int) -> void:
	var before: PackedStringArray = _notes.learned.get(_notes.leader_stages[-1], PackedStringArray())
	_notes.leader_stages.append(number)
	for key: String in before: # it takes along what it knows
		learned(key)


## An attack that the leader has now, in its present stage.
func learned(key: String) -> void:
	var number: int = _notes.leader_stages[-1]
	var known: PackedStringArray = _notes.learned.get(number, PackedStringArray())
	if not key in known:
		known.append(key)
		_notes.learned[number] = known


## What the leader has done as what it is now.
func _deeds() -> Deeds:
	return _notes.deeds.get_or_add(_notes.leader_stages[-1], Deeds.new())


func defeated(number: int) -> void:
	_deeds().defeated += 1
	_notes.defeated += 1
	_notes.defeated_by_species[number] = _notes.defeated_by_species.get(number, 0) + 1


## Defeated enemies.
func count() -> int:
	return _notes.defeated


## A fused attack counts half for each of its moves.
func damaged(attack: AttackData, amount: int) -> void:
	_since_entry += amount
	var keys: PackedStringArray = attack.keys()
	for move: String in keys:
		_notes.damage_by_move[move] = _notes.damage_by_move.get(move, 0.0) + float(amount) / keys.size()


## Call it once in every second of the round.
func pass_second(second: int) -> void:
	if second > 0 and second % RoundResult.STEP == 0:
		_notes.history.append(_since_entry)
		_since_entry = 0


func took_card(attack: AttackData) -> void:
	_notes.cards.append([_notes.history.size(), attack.keys()[0]])


func spend(coins: int) -> void:
	_notes.spent += coins


func spent() -> int:
	return _notes.spent


func found_fossil(number: int) -> void:
	_notes.fossils.append(number)


func beat_shiny(number: int) -> void:
	_notes.shinies.append(number)


func beat_rival(partner: int) -> void:
	_notes.rivals.append(partner)


func rivals_beaten() -> int:
	return _notes.rivals.size()


## What each kind has lost in this round.
func defeated_kinds() -> Dictionary[int, int]:
	return _notes.defeated_by_species


## The part of all damage that each of these attacks has done.
func shares_of(slots: Array[AttackSlot]) -> PackedFloat32Array:
	var sum: float = 0.0
	for amount: float in _notes.damage_by_move.values():
		sum += amount
	var shares: PackedFloat32Array = []
	for slot: AttackSlot in slots:
		shares.append(_notes.damage_of(slot.attack) / maxf(1.0, sum))
	return shares


## `was_hurt`: something has hit the leader in it.
## The fight at the end of a stage is over. `lost` is the share of its full health that it took.
func fought_boss(number: int, lost: float, seconds: float, was_beaten: bool, was_hurt: bool = true) -> void:
	_notes.stages += 1
	wounded(_notes, number, lost)
	if was_beaten:
		_notes.bosses.append(number)
		_deeds().beat_boss(seconds, was_hurt, _notes.grade > 0)
		var whole: int = maxi(1, roundi(seconds))
		_notes.fastest_boss = whole if _notes.fastest_boss == 0 else mini(_notes.fastest_boss, whole)


## The last fight of the round is won. It catches nobody, and a legend loses none of its health for other rounds.
func won_finale(number: int, seconds: float, was_hurt: bool) -> void:
	_notes.stages += 1
	_notes.finale_boss = number
	_notes.finale_seconds = maxi(1, roundi(seconds))
	_deeds().beat_boss(seconds, was_hurt, _notes.grade > 0)


func beat_gang() -> void:
	_notes.gangs += 1


func beat_alpha() -> void:
	_notes.alphas += 1


func won_badge(id: int) -> void:
	if not id in _notes.badges:
		_notes.badges.append(id)


static func wounded(result: RoundResult, number: int, lost: float) -> void:
	result.boss_damage[number] = minf(1.0, result.boss_damage.get(number, 0.0) + lost)


## Everything so far. Nothing that happens later changes it.
func copy() -> RoundResult:
	var result: RoundResult = RoundResult.new()
	result.world_seed = _notes.world_seed
	result.won = _notes.stages > 0 and not RoundMode.is_rush(_notes.mode) and _notes.challenge == "" # there the goal has to be reached
	result.mode = _notes.mode
	result.day = _notes.day
	result.league = _notes.league
	result.challenge = _notes.challenge
	result.gift = _notes.gift
	result.gangs = _notes.gangs
	result.alphas = _notes.alphas
	result.spent = _notes.spent
	for number: int in _notes.deeds:
		result.deeds[number] = _notes.deeds[number].copy()
	result.rivals = _notes.rivals.duplicate()
	result.grade = _notes.grade
	result.badges = _notes.badges.duplicate()
	result.fossils = _notes.fossils.duplicate()
	result.shinies = _notes.shinies.duplicate()
	result.history = _notes.history.duplicate()
	result.cards = _notes.cards.duplicate()
	result.defeated = _notes.defeated
	result.defeated_by_species = _notes.defeated_by_species.duplicate()
	result.leader_stages = _notes.leader_stages.duplicate()
	result.stages = _notes.stages
	result.bosses = _notes.bosses.duplicate()
	result.fastest_boss = _notes.fastest_boss
	result.finale_boss = _notes.finale_boss
	result.finale_seconds = _notes.finale_seconds
	result.boss_damage = _notes.boss_damage.duplicate()
	result.arenas = _notes.arenas.duplicate()
	result.damage_by_move = _notes.damage_by_move.duplicate()
	for number: int in _notes.learned:
		result.learned[number] = _notes.learned[number].duplicate()
	return result
