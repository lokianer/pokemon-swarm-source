class_name Poster
extends RefCounted
## What the upper screen shows for a marked entry: one big Pokémon, the light of its type and the most important fact.


## A line with a bar.
class Value:
	extends RefCounted
	var title: String
	var text: String
	var share: float

	func _init(new_title: String, new_text: String, new_share: float) -> void:
		title = new_title
		text = new_text
		share = new_share


## An attack in the place where it stands, with the level it has reached.
class Slot:
	extends RefCounted
	var title: String
	var type: PokeType.Kind
	var icon: Texture2D
	var level: int = 1
	var most: int = 1
	var text: String = ""
	var category: MoveRecord.Category = MoveRecord.Category.PHYSICAL


var kind: PokeType.Kind = PokeType.Kind.NORMAL
var hero: Texture2D
## Whose shape is the giant shadow behind it. Usually its own.
var shadow_of: Texture2D
## The hero is not known yet, so only its shape is to be seen.
var is_secret: bool = false
var formation: Herd.Formation = Herd.Formation.STREAM
## Who runs around it, by national number. Empty: some of its type.
var flock: PackedInt32Array = []
## Those of them that are only shapes.
var unknown: PackedInt32Array = []
var kicker: String = ""
## MoveRecord.Category that stands behind the kicker, -1 for none.
var category: int = -1
var headline: String = ""
var lines: Array[String] = []
var share: float = -1.0
## Marks of the nest that are full, true for golden ones.
var marks: Array[bool] = []
var values: Array[Value] = []
## Short facts in rows, [what, how much]: what stands on the lower screen needs no sentences then.
var facts: Array[PackedStringArray] = []
var slots: Array[Slot] = []
## An icon that floats before the hero, twice as large.
var icon: Texture2D
## The battlefield is to be seen instead of the light.
var over_field: bool = false
## A picture that moves on its own instead of the light, see MenuPage.keep(). It says itself who stands there.
var living: Control
## The trainer of the player stands in the lower left corner, with the title beside it.
var trainer: HeroPicture
var trainer_title: String = ""
## Asleep: it does not move, and the light is low.
var asleep: bool = false


func tell(what: String, how_much: String) -> void:
	facts.append(PackedStringArray([what, how_much]))


static func make(new_kind: PokeType.Kind, new_kicker: String, new_headline: String, new_lines: Array[String] = [], new_hero: Texture2D = null) -> Poster:
	var show: Poster = Poster.new()
	show.kind = new_kind
	show.kicker = new_kicker
	show.headline = new_headline
	show.lines = new_lines
	show.hero = new_hero
	return show
