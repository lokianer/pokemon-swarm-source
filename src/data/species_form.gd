class_name SpeciesForm
extends RefCounted
## Another form that a Pokémon can take during a round: Mega-Glurak X, Zenitform of Shaymin. It has its own types, values and pictures,
## but stays the same kind with the same number, so eggs, evolutions and the Pokédex do not notice it.
##
## The file comes from tools/form_sheets.py.

const _DATA: String = "res://assets/pokemon/forms.json"
const _STONES: Texture2D = preload("res://assets/items/mega_stones.png")
const _STONE: float = 24.0
const _FIRST_HERO: int = 5001 # number of the first form in the HeroBook

static var _all: Array[SpeciesForm] = []

## "charizard_mega_x"
var key: String
## National number of the kind.
var number: int
var title: String:
	get:
		return _english if Say.is_english else _german
## Stays until the end of the round. The others, mega and primal forms, come and go.
var lasting: bool
## The kind as it is in this form.
var record: SpeciesRecord
## Number for HeroBook.picture().
var hero: int
## Has to be picked up before a mega or primal form can be taken. Null for lasting forms, they come as a card.
var stone: StatUpgrade

static var _next_stone: int = 0

var _german: String
var _english: String


static func all() -> Array[SpeciesForm]:
	if _all.is_empty():
		for data: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(_DATA)) as Array:
			_all.append(SpeciesForm.new(data, _all.size()))
	return _all


## The forms whose stones can lie around for this kind.
static func with_stone(kind: int) -> Array[SpeciesForm]:
	return of(kind).filter(func(form: SpeciesForm) -> bool: return form.stone != null)


static func of(kind: int) -> Array[SpeciesForm]:
	return all().filter(func(form: SpeciesForm) -> bool: return form.number == kind)


## Null if there is none.
static func find(wanted: String) -> SpeciesForm:
	for form: SpeciesForm in all():
		if form.key == wanted:
			return form
	return null


func _init(data: Dictionary, index: int) -> void:
	key = data["key"]
	number = int(data["number"] as float)
	_german = data["title"]
	_english = data["english"]
	lasting = data["lasting"]
	hero = _FIRST_HERO + index
	record = SpeciesBook.record(number).in_form(data)
	if lasting:
		return
	var icon: AtlasTexture = AtlasTexture.new()
	icon.atlas = _STONES
	icon.region = Rect2(_next_stone * _STONE, 0.0, _STONE, _STONE)
	_next_stone += 1
	stone = StatUpgrade.new()
	stone.title = data["stone"]
	stone.icon = icon
	stone.most_levels = 1


## What happens with it, for its card or its stone.
func text() -> String:
	var types: String = LocalText.types(record.types, Say.text("und"))
	if lasting:
		return Say.text("Bis zum Ende der Runde. Typ %s.") % types
	var data: RoundData = load("res://data/round.tres")
	return Say.text("Alle %d s für %d s. Typ %s.") % [roundi(data.mega_time + data.mega_pause), roundi(data.mega_time), types]
