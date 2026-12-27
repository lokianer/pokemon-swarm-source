class_name Luck
extends RefCounted
## Random numbers that are the same whenever the same question is asked. So asking again or restarting the app changes nothing.


## `seed_number` belongs to the save file, `what` and `turn` say which decision it is.
static func of(seed_number: int, what: String, turn: int) -> RandomNumberGenerator:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash([seed_number, what, turn])
	return rng


## What a stage of a world holds. A round that goes on later finds the same again.
static func in_stage(world_seed: int, stage: int, what: String) -> RandomNumberGenerator:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash([world_seed, stage, what])
	return rng


static func shuffle(list: Array, rng: RandomNumberGenerator) -> void:
	for i: int in range(list.size() - 1, 0, -1):
		var other: int = rng.randi_range(0, i)
		var kept: Variant = list[i]
		list[i] = list[other]
		list[other] = kept
