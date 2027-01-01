class_name DexFilter
extends RefCounted
## Whom the collection shows, and in which order: one type or all of them, and everybody or only those that are still missing.

enum Order { NUMBER, VALUES, SIZE }

const ALL: int = -1

var order: Order = Order.NUMBER
var type: int = ALL # a PokeType.Kind
var is_missing: bool = false


func is_open() -> bool:
	return type == ALL and not is_missing


func clear() -> void:
	type = ALL
	is_missing = false


func lets(profile: Profile, number: int) -> bool:
	return (type == ALL or type in SpeciesBook.record(number).types) and not (is_missing and profile.is_owned(number))


## Out of everybody that can be met up to now.
func of_all(profile: Profile) -> Array[int]:
	var all: Array[int] = []
	all.assign(Array(SpeciesBook.numbers_up_to(profile.open_generation())))
	return all if is_open() else all.filter(func(number: int) -> bool: return lets(profile, number))


## "Feuer", "Fehlende" or "Alle"
func word() -> String:
	return PokeType.title(type as PokeType.Kind) if type != ALL else Say.text("Fehlende") if is_missing else Say.text("Alle")
