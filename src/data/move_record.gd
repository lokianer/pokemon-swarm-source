class_name MoveRecord
extends RefCounted
## A move that does damage, with the values of the games.

enum Category { PHYSICAL, SPECIAL }
## How it gets to the enemy: it flies there, the user touches the enemy, or it hits everybody around.
enum Use { FLY, HIT, AREA }
## One enemy, all enemies, everybody around the user, or whoever is unlucky.
enum Target { ONE, FOES, ALL, RANDOM }
## Whose weight makes it stronger: nobody's, that of the target, or that of the user compared with the target.
enum Weighs { NOBODY, TARGET, USER }

## English name in small letters: "flame_wheel".
var key: String = ""
var title: String:
	get:
		return _english if Say.is_english else _german
var type: PokeType.Kind = PokeType.Kind.NORMAL
## 0: the damage follows a rule of its own, for example "as much as the user has lost".
var power: int = 0
var category: Category = Category.PHYSICAL
var use: Use = Use.FLY
var pp: int = 10
## In percent, 0: never misses.
var accuracy: int = 100
var target: Target = Target.ONE
var contact: bool = false
## Above zero: comes before the others.
var priority: int = 0
var strikes: int = 1
## Two to five strikes, as luck has it.
var strikes_vary: bool = false
## Rule of its own in the games, "hit" for most: "two_turns_attack".
var effect: String = "hit"
var weighs: Weighs = Weighs.NOBODY
var extras: Array[MoveExtra] = []
## Shares of the damage that hurt or heal the user.
var recoil: float = 0.0
var drain: float = 0.0
var sound: bool = false
var pulse: bool = false
var wind: bool = false
var explosion: bool = false
var slicing: bool = false
var biting: bool = false
var punching: bool = false
var ballistic: bool = false

var _german: String
var _english: String


func _init(own_key: String, data: Dictionary) -> void:
	key = own_key
	_german = data["title"]
	_english = data["english"]
	type = PokeType.Kind[data["type"]]
	power = int(data["power"] as float)
	category = Category[data["category"]]
	use = Use[(data["use"] as String).to_upper()]
	pp = int(data["pp"] as float)
	accuracy = int(data["accuracy"] as float)
	target = Target[(data["target"] as String).to_upper()]
	contact = data.get("contact", false)
	priority = int(data.get("priority", 0.0) as float)
	strikes = int(data.get("strikes", 1.0) as float)
	strikes_vary = data.get("vary", false)
	effect = data.get("effect", "hit")
	weighs = Weighs.TARGET if effect == "low_kick" else Weighs.USER if effect == "heat_crash" else Weighs.NOBODY
	for extra: Array in data.get("extras", []) as Array:
		extras.append(MoveExtra.new(extra))
	recoil = data.get("recoil", 0.0)
	drain = data.get("drain", 0.0)
	var flags: Array = data.get("flags", [])
	sound = "sound" in flags
	pulse = "pulse" in flags
	wind = "wind" in flags
	explosion = "explosion" in flags
	slicing = "slicing" in flags
	biting = "biting" in flags
	punching = "punching" in flags
	ballistic = "ballistic" in flags


func has_extra(kind: MoveExtra.Kind) -> bool:
	for extra: MoveExtra in extras:
		if extra.kind == kind:
			return true
	return false
