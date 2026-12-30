class_name TrainerLook
extends RefCounted
## The figure of the player: what it looks like, what it wears, what has been bought for it, and its title. Buying goes through
## Profile.dress(), because the profile holds the coins.

## The chosen title, see TitleBook. Profile.title() says whether it has been earned.
var title: StringName = &""

var _worn: Dictionary[TrainerBook.Part, StringName] = {}
var _bought: Array[StringName] = []


func _init() -> void:
	for part: TrainerBook.Part in TrainerBook.Part.values():
		_worn[part] = TrainerBook.usual(part)


func worn(part: TrainerBook.Part) -> StringName:
	return _worn[part]


## Bought already, or for nothing. A figure has to be chosen first, even the one that is there from the beginning.
func owns(part: TrainerBook.Part, id: StringName) -> bool:
	return id in _bought or part != TrainerBook.Part.FIGURE and TrainerBook.choice(part, id).price == 0


## In coins. The first plain figure costs nothing, every other one does.
func price(part: TrainerBook.Part, id: StringName) -> int:
	var full: int = TrainerBook.choice(part, id).price
	var is_first: bool = part == TrainerBook.Part.FIGURE and full == TrainerBook.PLAIN_PRICE and not has_chosen()
	return 0 if owns(part, id) or is_first else full


## Whether the player has a plain figure already.
func has_chosen() -> bool:
	return _bought.any(func(id: StringName) -> bool: return TrainerBook.FIGURES.has(id) and TrainerBook.FIGURES[id][1] == TrainerBook.PLAIN_PRICE)


## Things to wear, without figures, hairstyles and colours.
func count_things() -> int:
	return _bought.filter(func(id: StringName) -> bool: return TrainerBook.THINGS.values().any(func(some: Dictionary) -> bool: return some.has(id))).size()


func buy(id: StringName) -> void:
	if not id in _bought:
		_bought.append(id)


func wear(part: TrainerBook.Part, id: StringName) -> void:
	if TrainerBook.has(part, id):
		_worn[part] = id


## The same one with something else on, for looking at it before.
func trying(part: TrainerBook.Part, id: StringName) -> TrainerLook:
	var twin: TrainerLook = TrainerLook.new()
	twin._worn = _worn.duplicate()
	twin.wear(part, id)
	return twin


## The same for all that look alike.
func key() -> String:
	return " ".join(_worn.values())


func to_table() -> Dictionary:
	var data: Dictionary = { "title": String(title), "bought": _bought.map(func(id: StringName) -> String: return String(id)) }
	for part: TrainerBook.Part in _worn:
		data[TrainerBook.KEYS[part]] = String(_worn[part])
	return data


## Things that this version does not know stay bought.
func restore(data: Dictionary) -> void:
	for id: Variant in SaveFile.take_list(data, "bought"):
		if id is String:
			buy(StringName(id as String))
	for part: TrainerBook.Part in TrainerBook.Part.values():
		var saved: Variant = data.get(TrainerBook.KEYS[part])
		if saved is String and TrainerBook.has(part, StringName(saved as String)) and owns(part, StringName(saved as String)):
			_worn[part] = StringName(saved as String)
	var kept: Variant = data.get("title")
	title = StringName(kept as String) if kept is String else &""
