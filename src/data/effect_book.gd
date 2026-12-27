class_name EffectBook
extends RefCounted
## Attack pictures for all types: EffectBook.picture(PokeType.Kind.FIRE, MoveRecord.Use.FLY) is a ball of fire.
##
## The files come from tools/import_assets.py, the tables of pictures are in tools/type_effects.py. All of them are in one
## texture, so that everything the attacks paint can go to the graphics card at once.

## What attacks are put together from. The first three are the same as in MoveRecord.Use.
## Trail: stays behind what flies. Fan: flies side by side. Orbit: circles the user. Fall: comes from above. Burst: where it
## lands. Stream: makes a beam. Lie: stays on the ground. Wave: runs outwards. Mark: next to the user. Jump: leaps on.
enum Part { FLY, HIT, AREA, TRAIL, FAN, ORBIT, FALL, BURST, STREAM, LIE, WAVE, MARK, JUMP }

const _DATA: String = "res://assets/effects/types.json"
const _SHEET: String = "res://assets/effects/types.png"
const _SHARED: String = "shared"
const _ICONS: String = "icons"

static var _parts: Dictionary[Vector2i, EffectPicture] = {}
static var _shared: Dictionary[String, EffectPicture] = {}
static var _icons: Dictionary[Vector2i, AtlasTexture] = {}


static func picture(type: PokeType.Kind, use: MoveRecord.Use) -> EffectPicture:
	return part(type, use as int as Part)


static func part(type: PokeType.Kind, which: Part) -> EffectPicture:
	_read()
	return _parts[Vector2i(type, which)]


## Pictures without a type: "dust", "shadow", "arc" and so on, see SHARED and drawings() in tools/type_effects.py.
static func shared(title: String) -> EffectPicture:
	_read()
	return _shared[title]


## A still picture for cards and lists, at most 50 pixels wide and high. Which one it is: ICONS in tools/type_effects.py.
static func icon(type: PokeType.Kind, form: AttackData.Form) -> Texture2D:
	_read()
	return _icons[Vector2i(type, form)]


static func _read() -> void:
	if not _parts.is_empty():
		return
	var sheet: Texture2D = load(_SHEET)
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_DATA))
	for type_key: String in data:
		var pictures: Dictionary = data[type_key]
		if type_key == _ICONS:
			_read_icons(sheet, pictures)
			continue
		for key: String in pictures:
			var made: EffectPicture = EffectPicture.new(sheet, pictures[key] as Dictionary)
			if type_key == _SHARED:
				_shared[key] = made
			else:
				_parts[Vector2i(PokeType.Kind[type_key.to_upper()] as int, Part[key.to_upper()] as int)] = made


static func _read_icons(sheet: Texture2D, places: Dictionary) -> void:
	for type_key: String in places:
		var forms: Dictionary = places[type_key]
		for key: String in forms:
			var place: Array = forms[key]
			var made: AtlasTexture = AtlasTexture.new()
			made.atlas = sheet
			made.region = Rect2(place[0] as float, place[1] as float, place[2] as float, place[3] as float)
			_icons[Vector2i(PokeType.Kind[type_key.to_upper()] as int, AttackData.Form[key.to_upper()] as int)] = made
