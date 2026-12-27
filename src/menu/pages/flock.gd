class_name Flock
extends RefCounted
## Who runs through a page: small Pokémon of the type that gives the light, the player's own first.

const _MOST: int = 8

static var _known: Dictionary[Vector3i, PackedInt32Array] = {}


## National numbers. Everybody is as large as the others, the few very large kinds stay out.
static func of(type: PokeType.Kind, profile: Profile) -> PackedInt32Array:
	var owned: Array[int] = profile.owned()
	var key: Vector3i = Vector3i(type, owned.size(), profile.open_generation())
	if _known.has(key):
		return _known[key]
	var found: PackedInt32Array = []
	owned.reverse()
	for number: int in owned:
		if found.size() < _MOST and type in SpeciesBook.record(number).types and SpeciesBook.record(number).side == 32:
			found.append(number)
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		for record: SpeciesRecord in SpeciesBook.of_type(type, generation):
			if found.size() < _MOST and record.stage == 1 and record.side == 32 and not record.is_legendary and not record.is_mythical and not record.number in found:
				found.append(record.number)
		if found.size() >= 3: # nobody from a generation that is still closed, except where there are none
			break
	_known[key] = found
	return found


## The families of an arena, those of its main ground more often.
static func living_in(stage: StageSetup, types: Array[PokeType.Kind]) -> PackedInt32Array:
	var found: PackedInt32Array = []
	for i: int in mini(3, types.size()):
		for number: int in stage.families[types[i]]:
			if SpeciesBook.record(number).side == 32 and (i == 0 or not number in found):
				found.append(number)
	return found


## Everybody of the open generations, for the parade of the Pokédex.
static func everybody(profile: Profile) -> PackedInt32Array:
	var found: PackedInt32Array = []
	for record: SpeciesRecord in SpeciesBook.of_generation(profile.open_generation()):
		if record.side == 32:
			found.append(record.number)
	return found
