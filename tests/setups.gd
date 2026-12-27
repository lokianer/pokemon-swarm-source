class_name Setups
extends RefCounted
## Rounds made by hand, for tests, bots and measurements. The game gets its rounds from the Profile.

const _FIRST_LEVEL_WITHOUT_ONE: int = 28 # for evolutions that have no level in the games
const _FAMILIES: int = 3 # that live on a ground


## Evolves by itself, always the first branch.
class HandMadeRound:
	extends RoundSetup

	func next_stage(current: int, level: int) -> int:
		for evolution: EvolutionRecord in SpeciesBook.record(current).evolutions_with(generation):
			var needed: int = evolution.level if evolution.level > 0 else _FIRST_LEVEL_WITHOUT_ONE
			return evolution.into if level >= needed else 0
		return 0


## Rare ones come less often, as in the game.
class HandMadeStage:
	extends StageSetup

	func family_on(type: PokeType.Kind, rng: RandomNumberGenerator) -> int:
		var weights: PackedFloat32Array = []
		for number: int in families[type]:
			weights.append(pow(SpeciesBook.record(number).catch_rate / 255.0, 0.35))
		return families[type][rng.rand_weighted(weights)]


## A round with its first stage. The same numbers always give the same round.
static func round_of(world_seed: int, leader: int = 4, arena: StringName = &"village_green", generation: int = 1) -> RoundSetup:
	var setup: RoundSetup = HandMadeRound.new()
	setup.leader = leader
	setup.generation = generation
	setup.world_seed = world_seed
	setup.stage = stage_of(world_seed, arena, generation)
	return setup


static func stage_of(stage_seed: int, arena: StringName = &"village_green", generation: int = 1) -> StageSetup:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash(Vector2i(stage_seed, 5))
	var stage: StageSetup = HandMadeStage.new()
	stage.arena = arena
	for type: PokeType.Kind in PokeType.Kind.values():
		stage.families[type] = _some_of(_families_of(type, generation), rng)
	var strong: PackedInt32Array = []
	for number: int in SpeciesBook.numbers_up_to(generation):
		var record: SpeciesRecord = SpeciesBook.record(number)
		if record.total() >= 470 and record.evolutions_with(generation).is_empty() and not (record.is_legendary or record.is_mythical):
			strong.append(number)
	stage.boss = strong[rng.randi() % strong.size()]
	return stage


## First stages that have this type themselves or later. Everybody if there are none, for example dark ones in generation 1.
static func _families_of(type: PokeType.Kind, generation: int) -> PackedInt32Array:
	var found: PackedInt32Array = []
	for up_to: int in range(1, generation + 1):
		for record: SpeciesRecord in SpeciesBook.of_type(type, up_to):
			var first: int = record.first_stage(generation).number
			if not (record.is_legendary or record.is_mythical or found.has(first)):
				found.append(first)
	return found if not found.is_empty() else _families_of(PokeType.Kind.NORMAL, generation)


static func _some_of(numbers: PackedInt32Array, rng: RandomNumberGenerator) -> PackedInt32Array:
	var left: Array = Array(numbers)
	var some: PackedInt32Array = []
	while not left.is_empty() and some.size() < _FAMILIES:
		some.append(left.pop_at(rng.randi() % left.size()) as int)
	return some
