class_name AttackData
extends Resource
## One attack. It is used on its own, again and again.

## Quake: ring around the user. Chain: jumps on. Pool: stays on the ground. Orbit: circles the user. Rush: through the crowd.
## Slash: next to the user. Fan: side by side. Impact: from above. Beam: a whole line. Shot: at the closest enemy.
enum Form { QUAKE, CHAIN, POOL, ORBIT, RUSH, SLASH, FAN, IMPACT, BEAM, SHOT }

## Key of the move: "ember".
@export var key: String = ""

@export var title: String = "":
	get:
		if not parts.is_empty():
			return FusionBook.title(parts[0].type, parts[1].type)
		return move.title if move else Say.text(title)
@export var type: PokeType.Kind = PokeType.Kind.NORMAL
@export var form: Form = Form.SHOT
## One line about what it does.
@export var text: String = "":
	get:
		return Say.text(text) + (" " + Say.text(extra) if extra else "")
## A second sentence for what else it does.
@export var extra: String = ""
@export var icon: Texture2D
## Pixels: how far a swipe lands from the body, or how far enemies are looked for.
@export var reach: float = 20.0
## Pixels per second of a shot.
@export var shot_speed: float = 150.0

@export_group("Pictures")
@export var picture: Texture2D

@export_group("Levels")
@export var levels: Array[AttackLevel] = []

## The move of the games it was made from, null for attacks made by hand.
var move: MoveRecord
## The two that were fused into this one, the stronger one first. Empty for all others.
var parts: Array[AttackData] = []
## How much stronger it is than a usual one.
var factor: float = 1.0


## "Strahl": the name of the way in which it reaches the enemies.
func form_title() -> String:
	return AttackBook.rules().forms[form].title


## Keys of the moves in it.
func keys() -> PackedStringArray:
	return PackedStringArray([key]) if parts.is_empty() else PackedStringArray([parts[0].key, parts[1].key])


func has_type(wanted: PokeType.Kind) -> bool:
	return type == wanted or parts.any(func(part: AttackData) -> bool: return part.type == wanted)


## The better one of its types against somebody.
func type_against(types: Array[PokeType.Kind]) -> PokeType.Kind:
	if parts.is_empty() or PokeType.effectiveness(parts[1].type, types) <= PokeType.effectiveness(type, types):
		return type
	return parts[1].type


## Which of the values of user and enemy count.
func category() -> MoveRecord.Category:
	return move.category if move else MoveRecord.Category.PHYSICAL
