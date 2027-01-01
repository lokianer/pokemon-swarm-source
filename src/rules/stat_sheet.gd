class_name StatSheet
extends RefCounted
## Works out the values of the leader or of a helper from its kind, its level and the collected items.

## What a level beyond the highest one can make better, by one point.
enum Point { HEALTH, ATTACK, DEFENSE, SPEED }

## So many points of speed are enough, else nobody could steer any more.
const MOST_SPEED: int = 20
## Below this share of the health some items help.
const LITTLE_HEALTH: float = 0.3
## Seconds without a hit until some items help, and how long others do after one.
const STEADY_AFTER: float = 10.0
const RAGE_TIME: float = 5.0
const _SLUDGE_HEALS: float = 1.35 # times as much as it hurts all others
const PHYSICAL: MoveRecord.Category = MoveRecord.Category.PHYSICAL
const SPECIAL: MoveRecord.Category = MoveRecord.Category.SPECIAL

## Null when only the record is known, see of().
var species: SpeciesData:
	set(next):
		species = next
		if next:
			record = next.record()
var record: SpeciesRecord
var level: int
var items: Dictionary[StatUpgrade, int] = {}
## It can still evolve.
var is_young: bool = false
## Factor on its attacks, for the time of a mega form.
var power: float = 1.0

## Points from the levels beyond the highest one.
var points: Dictionary[Point, int] = {}

## Factors from badges on its attacks and from friendship on its health.
var trained: float = 1.0
var sturdy: float = 1.0
## Factors on its speed and its attacks for the time of a berry.
var swiftness: float = 1.0
var fury: float = 1.0
## Small bonuses of golden attacks, by the key of the move: MoveMastery.Perk.
var perks: Dictionary[String, int] = {}
## The weather and its factor on the attacks of its type.
var sky: WeatherData.Kind = WeatherData.Kind.PLAIN
var sky_power: float = 1.0

## Null for helpers and for everybody else without one.
var ability: AbilityBook.Ability
## Null is neutral.
var nature: NatureBook.Nature
## Share of its health that is there, and how many enemies were defeated. Some abilities ask for them.
var health: float = 1.0
var defeated: int = 0
## Seconds since the last hit.
var untouched: float = RAGE_TIME

var _rules: LeaderRules = LeaderRules.values()
var _formula: SpeciesRules = SpeciesRules.values()


func _init(leader: SpeciesData, start_level: int) -> void:
	species = leader
	level = start_level


## For anybody in the SpeciesBook, without a walking picture and a speed.
static func of(kind: SpeciesRecord, at_level: int) -> StatSheet:
	var sheet: StatSheet = StatSheet.new(null, at_level)
	sheet.record = kind
	return sheet


func add(item: StatUpgrade) -> void:
	items[item] = level_of(item) + 1


## One more point for one of the values, by chance. Says which one.
func add_point(dice: RandomNumberGenerator) -> Point:
	var open: Array[Point] = [Point.HEALTH, Point.ATTACK, Point.DEFENSE]
	if point(Point.SPEED) < MOST_SPEED:
		open.append(Point.SPEED)
	var which: Point = open[dice.randi_range(0, open.size() - 1)]
	points[which] = point(which) + 1
	return which


func point(which: Point) -> int:
	return points.get(which, 0)


func all_points() -> int:
	return points.values().reduce(func(sum: int, one: int) -> int: return sum + one, 0)


## From a save file, in the order of Point.
func restore_points(saved: Array) -> void:
	points.clear()
	for which: Point in Point.values():
		if which < saved.size() and (saved[which] is float or saved[which] is int):
			points[which] = maxi(0, int(saved[which] as float))


func level_of(item: StatUpgrade) -> int:
	return items.get(item, 0)


## Whether it is there, also as a part of a fused one.
func holds(item: StatUpgrade) -> bool:
	return items.has(item) or items.keys().any(func(one: StatUpgrade) -> bool: return one.first == item or one.second == item)


## Two complete items become one, and a place is free.
func fuse(fused: StatUpgrade) -> void:
	items.erase(fused.first)
	items.erase(fused.second)
	items[fused] = 1


func bonus(stat: StatUpgrade.Stat) -> float:
	var sum: float = 0.0
	for item: StatUpgrade in items:
		sum += item.worth(stat, items[item])
	if _has(AbilityBook.Effect.STAT) and ability.about[0] == stat:
		sum += ability.amount
	return sum


## What the weather adds to an attack of this type, as a factor.
func weather(type: PokeType.Kind) -> float:
	return sky_power if WeatherData.STRONGER.has(sky) and WeatherData.STRONGER[sky] == type else 1.0


## What the items and the ability add to a hit of this attack, as a factor.
func boost(attack_data: AttackData, effectiveness: float) -> float:
	var sum: float = 1.0 + _ability_for(attack_data, effectiveness)
	for item: StatUpgrade in items:
		sum += _boost_of(item, items[item], attack_data, effectiveness)
	return maxf(0.1, sum)


func _boost_of(item: StatUpgrade, at_level: int, attack_data: AttackData, effectiveness: float) -> float:
	var sum: float = 0.0
	if _helps(item.stat, item, attack_data, effectiveness):
		sum += item.amount * at_level
	if item.other_amount != 0.0 and _helps(item.other_stat, item, attack_data, effectiveness):
		sum += item.other_amount * at_level
	if item.is_fused():
		sum += _boost_of(item.first, item.first.most_levels, attack_data, effectiveness) + _boost_of(item.second, item.second.most_levels, attack_data, effectiveness)
	return sum


func _helps(stat: StatUpgrade.Stat, item: StatUpgrade, attack_data: AttackData, effectiveness: float) -> bool:
	match stat:
		StatUpgrade.Stat.TYPE:
			return attack_data.has_type(item.type)
		StatUpgrade.Stat.PHYSICAL:
			return attack_data.category() == PHYSICAL
		StatUpgrade.Stat.SPECIAL:
			return attack_data.category() == SPECIAL
		StatUpgrade.Stat.EXPERT:
			return effectiveness > 1.0
		StatUpgrade.Stat.PINCH:
			return health < LITTLE_HEALTH
		StatUpgrade.Stat.STEADY:
			return untouched >= STEADY_AFTER
		StatUpgrade.Stat.RAGE:
			return untouched < RAGE_TIME
	return false


## Factor for the damage of a critical hit.
func critical() -> float:
	return AttackBook.rules().critical * (1.0 + bonus(StatUpgrade.Stat.SHARP))


func _has(effect: AbilityBook.Effect) -> bool:
	return ability != null and ability.effect == effect


func _ability_for(attack_data: AttackData, effectiveness: float) -> float:
	if ability == null:
		return 0.0
	var helps: bool = false
	match ability.effect:
		AbilityBook.Effect.STAT:
			helps = ability.about[0] == (StatUpgrade.Stat.PHYSICAL if attack_data.category() == PHYSICAL else StatUpgrade.Stat.SPECIAL)
		AbilityBook.Effect.PINCH:
			helps = health < AbilityBook.PINCH_BELOW and attack_data.has_type(ability.about[0] as PokeType.Kind)
		AbilityBook.Effect.TYPE:
			helps = attack_data.has_type(ability.about[0] as PokeType.Kind)
		AbilityBook.Effect.HURT:
			helps = health < 0.5
		AbilityBook.Effect.FRESH:
			helps = health >= 0.5
		AbilityBook.Effect.OWN:
			helps = record.types.any(attack_data.has_type)
		AbilityBook.Effect.WEAK:
			helps = effectiveness < 1.0
		AbilityBook.Effect.MOVE:
			helps = ability.fits(attack_data)
		AbilityBook.Effect.RAGE:
			return ability.amount * mini(floori(float(defeated) / AbilityBook.RAGE_FOR), AbilityBook.RAGE_STEPS)
	return ability.amount if helps else 0.0


## Factor for the damage that a hit of this type does to it.
func harm_from(type: PokeType.Kind) -> float:
	if _has(AbilityBook.Effect.HARM) or _has(AbilityBook.Effect.WHOLE) and health >= AbilityBook.WHOLE_FROM or _has(AbilityBook.Effect.GUARD) and type in ability.about:
		return 1.0 - ability.amount
	return 1.0


## Factors for the damage to bosses, for the chance of everything else an attack does, and for what a berry heals.
func against_bosses() -> float:
	return (1.0 + bonus(StatUpgrade.Stat.BOSS)) * (1.0 + ability.amount if _has(AbilityBook.Effect.BOSS) else 1.0)


func extras() -> float:
	return 1.0 + ability.amount if _has(AbilityBook.Effect.EXTRAS) else 1.0


func berries() -> float:
	return 1.0 + bonus(StatUpgrade.Stat.BERRIES) + (ability.amount if _has(AbilityBook.Effect.BERRY) else 0.0)


func _nature(value: NatureBook.Value) -> float:
	return nature.factor(value) if nature else 1.0


## Damage of one hit against somebody usual, as the player reads it. Without luck and without weaknesses.
func damage_of(attack_data: AttackData, at_level: int) -> float:
	var exact: float = DamageRules.exact(attack_data.levels[at_level - 1].power, attack_data.type, attack(attack_data.category()), record.types, _formula.value(_formula.usual_defense), [])
	return exact * boost(attack_data, 1.0) * weather(attack_data.type)


## Damage per second against a crowd of somebody usual. This is what makes different attacks comparable: a level can hit more
## enemies or come more often instead of hitting harder.
func force_of(attack_data: AttackData, at_level: int) -> float:
	var rules: AttackRules = AttackBook.rules()
	var power_now: float = rules.crowd_damage * attack_data.growth(at_level) * rules.overall * AttackBook.strength_of(attack_data.move)
	var exact: float = DamageRules.exact(power_now, attack_data.type, attack(attack_data.category()), record.types, _formula.value(_formula.usual_defense), [])
	return exact * boost(attack_data, 1.0) * weather(attack_data.type) * haste() / (1.0 - perk_for(attack_data, MoveMastery.Perk.SOONER)) * (1.0 + bonus(StatUpgrade.Stat.CRITICAL) * (critical() - 1.0))


## All attacks together.
func force_with(slots: Array[AttackSlot]) -> float:
	var sum: float = 0.0
	for slot: AttackSlot in slots:
		sum += force_of(slot.attack, slot.level) * slot.share
	return sum


## Seconds from one use to the next.
func pause_of(attack_data: AttackData, at_level: int) -> float:
	return attack_data.levels[at_level - 1].cooldown * (1.0 - perk_for(attack_data, MoveMastery.Perk.SOONER)) / haste()


## Share by which a golden attack is larger or sooner. A fused one has half of each of its two moves.
func perk_for(attack_data: AttackData, which: MoveMastery.Perk) -> float:
	if perks.is_empty():
		return 0.0
	var sum: float = 0.0
	var keys: PackedStringArray = attack_data.keys()
	for key: String in keys:
		sum += MoveMastery.PERK if perks.get(key, -1) == which else 0.0
	return sum / keys.size()


## Health that comes back by itself in a minute.
func healing() -> float:
	return (bonus(StatUpgrade.Stat.REGENERATION) + (bonus(StatUpgrade.Stat.SLUDGE) * _SLUDGE_HEALS if _likes_sludge() else 0.0)) * max_hp() * 60.0


## Health that gets lost by itself in a minute.
func wounds() -> float:
	return (bonus(StatUpgrade.Stat.WOUND) + (0.0 if _likes_sludge() else bonus(StatUpgrade.Stat.SLUDGE))) * max_hp() * 60.0


func _likes_sludge() -> bool:
	return PokeType.Kind.POISON in record.types


## The same with one more of this item.
func with(item: StatUpgrade) -> StatSheet:
	var other: StatSheet = StatSheet.new(species, level)
	other.record = record
	other.items = items.duplicate()
	other.points = points
	other.is_young = is_young
	other.power = power
	other.trained = trained
	other.sturdy = sturdy
	other.perks = perks
	other.sky = sky
	other.sky_power = sky_power
	other.ability = ability
	other.nature = nature
	other.health = health
	other.defeated = defeated
	other.untouched = untouched
	other.add(item)
	return other


func max_hp() -> int:
	return roundi(_formula.value(record.hp) * _formula.leader_health * (1.0 + _rules.health_growth * (level - _rules.base_level)) * (1.0 + bonus(StatUpgrade.Stat.MAX_HP)) * sturdy) + point(Point.HEALTH)


## Physical moves use the attack, special ones the special attack.
func attack(category: MoveRecord.Category = PHYSICAL) -> float:
	var base: int = record.special_attack if category == SPECIAL else record.attack
	return _formula.value(base) * AttackBook.balance_of(record) * power * trained * fury * _nature(NatureBook.Value.SPECIAL_ATTACK if category == SPECIAL else NatureBook.Value.ATTACK) * _growth() * (1.0 + bonus(StatUpgrade.Stat.ATTACK)) + point(Point.ATTACK)


func defense(category: MoveRecord.Category = PHYSICAL) -> float:
	var base: int = record.special_defense if category == SPECIAL else record.defense
	return _formula.value(base) * _nature(NatureBook.Value.SPECIAL_DEFENSE if category == SPECIAL else NatureBook.Value.DEFENSE) * _growth() * (1.0 + bonus(StatUpgrade.Stat.DEFENSE) + (bonus(StatUpgrade.Stat.YOUNG) if is_young else 0.0)) + point(Point.DEFENSE)


func speed() -> float:
	return swiftness * species.speed * _nature(NatureBook.Value.SPEED) * (1.0 + bonus(StatUpgrade.Stat.SPEED) + (bonus(StatUpgrade.Stat.FLEE) if health < LITTLE_HEALTH else 0.0)) + point(Point.SPEED)


## Attacks come this many times as fast.
func haste() -> float:
	return 1.0 + bonus(StatUpgrade.Stat.HASTE) + (ability.amount if _has(AbilityBook.Effect.SKY) and sky in ability.about else 0.0)


func pickup_radius() -> float:
	return _rules.pickup_radius * (1.0 + bonus(StatUpgrade.Stat.MAGNET))


func _growth() -> float:
	return 1.0 + _rules.growth * (level - _rules.base_level)
