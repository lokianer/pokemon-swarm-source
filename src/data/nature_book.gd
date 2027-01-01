class_name NatureBook
extends RefCounted
## The natures of the games: each makes one value higher and another one lower. Everybody begins without one, and every heart of
## friendship brings four to choose from, so that five hearts bring all of them.

enum Value { ATTACK, DEFENSE, SPECIAL_ATTACK, SPECIAL_DEFENSE, SPEED }

const EACH_HEART: int = 4
const UP: float = 1.1
const DOWN: float = 0.9
const _VALUES: Dictionary[Value, String] = {
	Value.ATTACK: "Angriff",
	Value.DEFENSE: "Verteidigung",
	Value.SPECIAL_ATTACK: "Sp.-Angriff",
	Value.SPECIAL_DEFENSE: "Sp.-Verteid.",
	Value.SPEED: "Tempo",
}
## Key: German name, English name, higher, lower.
const _DATA: Dictionary[String, Array] = {
	"bold": ["Kühn", "Bold", Value.DEFENSE, Value.ATTACK],
	"modest": ["Mäßig", "Modest", Value.SPECIAL_ATTACK, Value.ATTACK],
	"calm": ["Still", "Calm", Value.SPECIAL_DEFENSE, Value.ATTACK],
	"timid": ["Scheu", "Timid", Value.SPEED, Value.ATTACK],
	"lonely": ["Solo", "Lonely", Value.ATTACK, Value.DEFENSE],
	"mild": ["Mild", "Mild", Value.SPECIAL_ATTACK, Value.DEFENSE],
	"gentle": ["Zart", "Gentle", Value.SPECIAL_DEFENSE, Value.DEFENSE],
	"hasty": ["Hastig", "Hasty", Value.SPEED, Value.DEFENSE],
	"adamant": ["Hart", "Adamant", Value.ATTACK, Value.SPECIAL_ATTACK],
	"impish": ["Pfiffig", "Impish", Value.DEFENSE, Value.SPECIAL_ATTACK],
	"careful": ["Sacht", "Careful", Value.SPECIAL_DEFENSE, Value.SPECIAL_ATTACK],
	"rash": ["Hitzig", "Rash", Value.SPECIAL_ATTACK, Value.SPECIAL_DEFENSE],
	"jolly": ["Froh", "Jolly", Value.SPEED, Value.SPECIAL_ATTACK],
	"naughty": ["Frech", "Naughty", Value.ATTACK, Value.SPECIAL_DEFENSE],
	"lax": ["Lasch", "Lax", Value.DEFENSE, Value.SPECIAL_DEFENSE],
	"naive": ["Naiv", "Naive", Value.SPEED, Value.SPECIAL_DEFENSE],
	"brave": ["Mutig", "Brave", Value.ATTACK, Value.SPEED],
	"relaxed": ["Locker", "Relaxed", Value.DEFENSE, Value.SPEED],
	"quiet": ["Ruhig", "Quiet", Value.SPECIAL_ATTACK, Value.SPEED],
	"sassy": ["Forsch", "Sassy", Value.SPECIAL_DEFENSE, Value.SPEED],
}


class Nature:
	extends RefCounted
	var key: String
	var better: Value
	var worse: Value
	var title: String:
		get:
			return _english if Say.is_english else _german

	var _german: String
	var _english: String

	func _init(own_key: String, data: Array) -> void:
		key = own_key
		_german = data[0]
		_english = data[1]
		better = data[2]
		worse = data[3]

	func factor(value: Value) -> float:
		return UP if value == better else DOWN if value == worse else 1.0

	## "Angriff +10 %, Tempo -10 %"
	func text() -> String:
		return "%s +%s, %s -%s" % [Say.text(_VALUES[better]), LocalText.percent(UP - 1.0), Say.text(_VALUES[worse]), LocalText.percent(1.0 - DOWN)]


static var _all: Dictionary[String, Nature] = {}


## Null for "", which is neutral, and for a key that does not exist.
static func find(key: String) -> Nature:
	if _all.is_empty():
		for name: String in _DATA:
			_all[name] = Nature.new(name, _DATA[name])
	return _all.get(key)


## The keys that somebody with so many hearts has. A further heart only adds some, and asking again gives the same.
static func of(luck: int, number: int, hearts: int) -> PackedStringArray:
	var keys: Array = _DATA.keys()
	Luck.shuffle(keys, Luck.of(luck, "natures", number))
	return PackedStringArray(keys.slice(0, hearts * EACH_HEART))


## In words also for neutral.
static func title_of(key: String) -> String:
	return find(key).title if find(key) else Say.text("Neutral")
