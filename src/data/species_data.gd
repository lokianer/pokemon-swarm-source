class_name SpeciesData
extends RefCounted
## One kind of Pokémon with the values it has in a round: SpeciesData.of(10) is Raupy as an enemy.
## Name, types and pictures come from the SpeciesBook, the values from there through the formulas in SpeciesRules.

enum Way {
	WALK, ## Goes around trees and water.
	SWIM, ## Goes around trees only.
	FLY, ## Floats over everything.
	PASS, ## Goes through everything.
}
enum _Role { ENEMY, LEADER, BOSS, ALPHA }

## National number.
var number: int = 1
var shiny: bool = false
## Whole numbers only, so that pixels stay pixels.
var picture_scale: int = 1

## At the start of a round, without any factor for the time or the player.
var max_hp: float = 10.0
var attack: float = 50.0
var defense: float = 50.0
var special_defense: float = 50.0
## Pixels per second.
var speed: float = 40.0
## Size of the body in pixels, for touching and being hit.
var radius: float = 7.0
## Pixels between the ground and the feet.
var height: float = 0.0
## Pixels from the place on the ground up to the middle of the body.
var middle: float = 9.0
var way: Way = Way.WALK
## Factor for how far hits throw it, from its weight. Only for the many, a giant has its own.
var thrown: float = 1.0
## Flags of the WorldGenerator that it cannot cross.
var blocked_by: int = WorldGenerator.SOLID | WorldGenerator.WET
var touch_type: PokeType.Kind = PokeType.Kind.NORMAL
## Points it leaves behind.
var experience: int = 1

var title: String:
	get:
		return _record.title
var types: Array[PokeType.Kind]:
	get:
		return _record.types
## Six walking pictures in a row: down, up, left, two of each. Right is left mirrored.
var sheet: Texture2D:
	get:
		return _record.picture(shiny)

## Null in its usual form.
var form: SpeciesForm
## Number for HeroBook.picture().
var hero: int:
	get:
		return form.hero if form else number

var _record: SpeciesRecord
var _portrait: AtlasTexture

static var _known: Dictionary[Vector3i, SpeciesData] = {} # (number or that of the form, shiny, role)
static var _people: Dictionary[String, SpeciesData] = {}


## As one of the many. Shared by everybody of this kind.
static func of(national: int, is_shiny: bool = false) -> SpeciesData:
	return _find(national, is_shiny, _Role.ENEMY)


## As the Pokémon of the player.
static func leader(national: int, is_shiny: bool = false) -> SpeciesData:
	return _find(national, is_shiny, _Role.LEADER)


## As the boss of a stage. How much health it has depends on the stage.
static func boss(national: int, is_shiny: bool = false) -> SpeciesData:
	return _find(national, is_shiny, _Role.BOSS)


## As one of the many, but a giant.
static func alpha(national: int, is_shiny: bool = false) -> SpeciesData:
	return _find(national, is_shiny, _Role.ALPHA)


## The Pokémon of the player in another form.
static func leader_as(other: SpeciesForm, is_shiny: bool = false) -> SpeciesData:
	return _find(other.number, is_shiny, _Role.LEADER, other)


static func boss_as(other: SpeciesForm, is_shiny: bool = false) -> SpeciesData:
	return _find(other.number, is_shiny, _Role.BOSS, other)


## Somebody with a walking picture in assets/people.
static func person(picture: String, name_for_all: String) -> SpeciesData:
	if not _people.has(picture):
		var strip: Texture2D = load("res://assets/people/%s.png" % picture)
		var data: SpeciesData = SpeciesData.new(20, false, _Role.ENEMY)
		data._record = data._record.disguised(name_for_all, strip, Rect2i(9, 11, 14, 20))
		data.radius = 8.0
		data.middle = 11.0
		data.blocked_by = 0
		data.thrown = 1.0
		_people[picture] = data
	return _people[picture]


## The entry in the SpeciesBook, or how it is in this form.
func record() -> SpeciesRecord:
	return _record


## The first walking picture alone, for cards and lists.
func portrait() -> Texture2D:
	if _portrait == null:
		_portrait = AtlasTexture.new()
		_portrait.atlas = sheet
		_portrait.region = Rect2(0, 0, sheet.get_width() / 6.0, sheet.get_height())
	return _portrait


static func _find(national: int, is_shiny: bool, role: _Role, other: SpeciesForm = null) -> SpeciesData:
	var key: Vector3i = Vector3i(other.hero if other else national, 1 if is_shiny else 0, role)
	if not _known.has(key):
		_known[key] = SpeciesData.new(national, is_shiny, role, other)
	return _known[key]


func _init(national: int, is_shiny: bool, role: _Role, other: SpeciesForm = null) -> void:
	var rules: SpeciesRules = SpeciesRules.values()
	number = national
	shiny = is_shiny
	form = other
	_record = other.record if other else SpeciesBook.record(national)
	attack = rules.value(maxi(_record.attack, _record.special_attack))
	defense = rules.value(_record.defense)
	special_defense = rules.value(_record.special_defense)
	max_hp = rules.health_of(_record)
	speed = rules.speed_of(_record)
	radius = rules.radius_of(_record)
	touch_type = _record.types[0]
	experience = rules.experience_of(_record)
	if PokeType.Kind.FLYING in _record.types:
		way = Way.FLY
		blocked_by = 0
		height = rules.flying_height
	elif PokeType.Kind.GHOST in _record.types:
		way = Way.PASS
		blocked_by = 0
	elif PokeType.Kind.WATER in _record.types:
		way = Way.SWIM
		blocked_by = WorldGenerator.SOLID
	match role:
		_Role.ENEMY:
			thrown = rules.thrown(DexText.weight_of(national))
		_Role.LEADER:
			attack = rules.value(_record.attack)
			max_hp = rules.value(_record.hp) * rules.leader_health
			speed = rules.leader_speed + _record.speed * rules.leader_speed_per_point
			radius = clampf(rules.leader_radius_flat + _record.body.size.x * rules.leader_radius_share, rules.smallest_radius, rules.leader_largest_radius)
			height = 0.0
		_Role.BOSS:
			picture_scale = rules.boss_scale_of(_record)
			radius = clampf(radius * picture_scale * rules.boss_radius_share, rules.boss_smallest_radius, rules.boss_largest_radius)
		_Role.ALPHA:
			picture_scale = 2
			radius = clampf(radius * 2.0 * rules.boss_radius_share, rules.boss_smallest_radius, rules.boss_largest_radius)
	middle = (_record.side - 2.0 - _record.body.get_center().y) * picture_scale + height
