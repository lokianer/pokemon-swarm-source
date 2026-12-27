class_name SpeciesRecord
extends RefCounted
## One kind of Pokémon as in the games: values, types, evolutions, attacks and walking pictures. Comes from the SpeciesBook.

## National number, 1 to 1025. The regional forms have numbers of their own from 1026 on.
var number: int = 0
## The number in the Pokédex of the games: 58 for Hisui-Fukano as for Fukano.
var national: int = 0
## "alola", "galar", "hisui" or "paldea", else empty.
var region: String = ""
## English name in small letters: "charmander".
var key: String = ""
var title: String:
	get:
		return _english if Say.is_english else _german
## SpeciesBook.REGIONAL for regional forms.
var generation: int = 1
## Has to be open before it can be met.
var since: int = 1
## One or two.
var types: Array[PokeType.Kind] = []
## Keys of the abilities it can have in the games. See AbilityBook.
var abilities: PackedStringArray = []
var hp: int = 0
var attack: int = 0
var defense: int = 0
var special_attack: int = 0
var special_defense: int = 0
var speed: int = 0
## 1 to 3, counted over all generations: Pikachu is 2 because of Pichu.
var stage: int = 1
## Stage 1, so it can come out of an egg. See also hatches_with().
var hatches: bool = true
## National number of the stage before, 0 for stage 1.
var evolves_from: int = 0
var evolutions: Array[EvolutionRecord] = []
var is_baby: bool = false
var is_legendary: bool = false
var is_mythical: bool = false
var is_ultra_beast: bool = false
var is_paradox: bool = false
## 3 (hardly ever) to 255 (very easy).
var catch_rate: int = 45
## What it is worth when it is defeated.
var experience: int = 60
## All attacks it learns by level, sorted by level.
var moves: Array[LearnedMove] = []
## Attacks it can only be taught in the games, with the level from which they count here. For those who learn too little.
var taught: Array[LearnedMove] = []
## It has no attack of its own that it could use: they come from the stage before or after, or it is Verzweifler.
var has_borrowed_moves: bool = false
## Width and height of one picture: 32, for 25 very large kinds 64.
var side: int = 32
## The part of a picture that the body fills from the front.
var body: Rect2i

## One of the SpeciesForms, not the usual form.
var is_form: bool = false

var _german: String
var _english: String
var _at: Vector2i
var _pictures: Array[AtlasTexture] = [null, null]


func _init(data: Dictionary) -> void:
	number = int(data["number"] as float)
	national = int(data.get("national", number) as float)
	region = data.get("region", "")
	key = data["key"]
	_german = data["title"]
	_english = data["english"]
	generation = int(data["generation"] as float)
	since = int(data.get("since", generation) as float)
	for type: String in data["types"] as Array:
		types.append(PokeType.Kind[type])
	abilities = PackedStringArray(data["abilities"] as Array)
	var stats: PackedInt32Array = PackedInt32Array(data["stats"] as Array)
	hp = stats[0]
	attack = stats[1]
	defense = stats[2]
	special_attack = stats[3]
	special_defense = stats[4]
	speed = stats[5]
	stage = int(data["stage"] as float)
	hatches = data["hatches"]
	evolves_from = int(data["from"] as float) if data["from"] != null else 0
	for evolution: Dictionary in data["evolutions"] as Array:
		evolutions.append(EvolutionRecord.new(evolution))
	var flags: Array = data["flags"]
	is_baby = "baby" in flags
	is_legendary = "legendary" in flags
	is_mythical = "mythical" in flags
	is_ultra_beast = "ultra_beast" in flags
	is_paradox = "paradox" in flags
	catch_rate = int(data["catch_rate"] as float)
	experience = int(data["experience"] as float)
	for learned: Array in data["moves"] as Array:
		moves.append(LearnedMove.new(int(learned[0] as float), SpeciesBook.move(learned[1] as String)))
	for learned: Array in data["taught"] as Array:
		taught.append(LearnedMove.new(int(learned[0] as float), SpeciesBook.move(learned[1] as String)))
	has_borrowed_moves = data["borrowed"]
	side = int(data["side"] as float)
	var at: PackedInt32Array = PackedInt32Array(data["at"] as Array)
	_at = Vector2i(at[0], at[1])
	var box: PackedInt32Array = PackedInt32Array(data["body"] as Array)
	body = Rect2i(box[0], box[1], box[2], box[3])


## The same kind with the types, values and pictures of another form. See SpeciesForm.
func in_form(form: Dictionary) -> SpeciesRecord:
	var data: Dictionary = SpeciesBook.raw(number).duplicate()
	for part: String in ["types", "stats", "at", "side", "body"]:
		data[part] = form[part]
	var changed: SpeciesRecord = SpeciesRecord.new(data)
	changed.is_form = true
	var own: String = form["move"]
	if own != "" and not changed.moves.any(func(learned: LearnedMove) -> bool: return learned.move.key == own):
		changed.moves.append(LearnedMove.new(1, SpeciesBook.move(own)))
	return changed


## Somebody else with the same values, for people: name, picture and the part of it that the body fills.
func disguised(name_for_all: String, strip: Texture2D, box: Rect2i) -> SpeciesRecord:
	var data: Dictionary = SpeciesBook.raw(number).duplicate()
	data["types"] = ["NORMAL"]
	data["title"] = name_for_all
	data["english"] = name_for_all
	var other: SpeciesRecord = SpeciesRecord.new(data)
	other.side = 32
	other.body = box
	var whole: AtlasTexture = AtlasTexture.new()
	whole.atlas = strip
	whole.region = Rect2(Vector2.ZERO, strip.get_size())
	other._pictures = [whole, whole]
	return other


## Six walking pictures in a row: down, up, left, two of each. Right is left mirrored.
func picture(shiny: bool = false) -> AtlasTexture:
	var index: int = 1 if shiny else 0
	if _pictures[index] == null:
		var strip: AtlasTexture = AtlasTexture.new()
		strip.atlas = SpeciesBook.sheet(0 if is_form else generation, shiny)
		strip.region = Rect2(_at, Vector2(side * 6, side))
		_pictures[index] = strip
	return _pictures[index]


## All six values together.
func total() -> int:
	return hp + attack + defense + special_attack + special_defense + speed


## The higher one of its two attack values.
func best_attack() -> int:
	return maxi(attack, special_attack)


## Attacks with a real power it knows at this level, the newest last. Never empty: who learns the first one later has it from the start.
func attacks_at(level: int) -> Array[MoveRecord]:
	var known: Array[MoveRecord] = []
	for learned: LearnedMove in moves:
		if learned.move.power > 0 and (learned.level <= level or known.is_empty()):
			known.append(learned.move)
	return known


## The earliest stage that exists when only the generations up to this one count: Pikachu for 1, Pichu for 2.
func first_stage(up_to: int = SpeciesBook.GENERATIONS) -> SpeciesRecord:
	var before: SpeciesRecord = SpeciesBook.record(evolves_from) if evolves_from > 0 else null
	return before.first_stage(up_to) if before != null and before.since <= up_to else self


## Whether an egg can hold it when only the generations up to this one count.
func hatches_with(up_to: int) -> bool:
	return since <= up_to and first_stage(up_to) == self


## Evolutions that exist when only the generations up to this one count.
func evolutions_with(up_to: int) -> Array[EvolutionRecord]:
	var found: Array[EvolutionRecord] = []
	for evolution: EvolutionRecord in evolutions:
		if SpeciesBook.since(evolution.into) <= up_to:
			found.append(evolution)
	return found
