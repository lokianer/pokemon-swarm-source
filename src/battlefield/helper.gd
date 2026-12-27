class_name Helper
extends Walker
## A Pokémon from the collection that walks along and uses its first attack by itself. Nobody can hurt it.

const _GHOST: Color = Color(1.0, 1.0, 1.0, 0.82)
const _HURRY: float = 4.5 # share of the way to its place that it makes in a second
const _STANDS: float = 0.05 # pixels in one moment that do not count as walking

var slot: AttackSlot


func join(kind: SpeciesData, at: Vector2, level: int, share: float) -> void:
	show_species(kind)
	position = at
	_picture.self_modulate = _GHOST
	slot = AttackSlot.new(AttackBook.first_for(species.record()), species)
	slot.user = self
	slot.sheet = StatSheet.of(species.record(), level)
	slot.share = share
	reset_physics_interpolation()


func step(delta: float, place: Vector2) -> void:
	var before: Vector2 = position
	position = position.lerp(place, 1.0 - exp(-_HURRY * delta))
	var way: Vector2 = position - before
	walk(way if way.length() > _STANDS else Vector2.ZERO)


func _is_wild() -> bool:
	return false
