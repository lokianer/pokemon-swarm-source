class_name FusionShow
extends RefCounted
## A fused attack that moves and looks like no other one: which pairs of types have that and with which values.
## What it does on the battlefield is in src/battlefield/fusions, its pictures are drawn by tools/fusion_art.py.

const _DATA: String = "res://data/attacks/fusion_shows.json"

static var _all: Dictionary[String, FusionShow] = {}

## "ELECTRIC+STEEL".
var pair: String = ""
## The usual form that comes closest, for cards and for items that change a form.
var form: AttackData.Form = AttackData.Form.QUAKE
## Makes it as strong against a crowd as other fused attacks. Set by tests/attack_yardstick.gd.
var factor: float = 1.0
## The same as in AttackLevel and AttackForm.
var size: float = 20.0
var reach: float = 100.0
var speed: float = 0.0
var cooldown: float = 3.0
var text: String = ""
## What it can do besides the damage, on top of what its two attacks can do.
var extra: MoveExtra
## For shows that share a motion: "kind" tells which one, the rest are its values. Empty for those with a class of their own.
var motion: Dictionary = {}


## Null for all pairs that still look like the stronger one of the two.
static func of(first: PokeType.Kind, second: PokeType.Kind) -> FusionShow:
	return all().get(FusionBook.pair(first, second))


static func all() -> Dictionary[String, FusionShow]:
	if _all.is_empty():
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_DATA))
		for key: String in data:
			_all[key] = FusionShow.new(key, data[key] as Dictionary)
	return _all


func _init(key: String, data: Dictionary) -> void:
	pair = key
	form = AttackData.Form[data["form"]]
	factor = data["factor"]
	size = data["size"]
	reach = data["reach"]
	speed = data["speed"]
	cooldown = data["cooldown"]
	text = data["text"]
	motion = data.get("motion", {})
	extra = MoveExtra.new(data["extra"] as Array)


## Everything about `attack` that is up to the show. `strength`: how strong the two are that were fused.
func shape(attack: AttackData, strength: float) -> void:
	var rules: AttackForm = AttackBook.rules().forms[form]
	attack.show = self
	attack.form = form
	attack.reach = reach
	attack.shot_speed = speed
	attack.text = text
	attack.extra = MoveExtra.TEXTS[extra.kind]
	attack.icon = EffectBook.fusion_icon(pair)
	var complete: AttackLevel = rules.levels[rules.levels.size() - 1].duplicate()
	complete.power *= AttackBook.rules().overall * rules.factor * strength * factor
	complete.count = 1
	complete.size = size
	complete.cooldown = cooldown
	attack.grow(complete)


## What one more at a time is worth for something that is always alone: as much as it is for its form.
func worth_of(more: int) -> float:
	var levels: Array[AttackLevel] = AttackBook.rules().forms[form].levels
	var usual: int = levels[levels.size() - 1].count
	return 1.0 + float(more) / usual if usual > 1 else 1.0
