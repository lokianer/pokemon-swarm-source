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
const _SECOND_SHEET: String = "res://assets/effects/types_second.png"
const _FUSION_DATA: String = "res://assets/effects/fusions/pictures.json"
const _FUSION_SHEET: String = "res://assets/effects/fusions/%s.png"
const _SHARED: String = "shared"
const _SECOND: String = "second"
const _ICONS: String = "icons"
const _MOVES: String = "moves"
const _COLOUR: String = "colour"
const _COUNT: String = "count"
const _ICON: String = "icon"
const _FORM: String = "form"
const _HIMSELF: String = "himself"

static var _parts: Dictionary[Vector2i, EffectPicture] = {}
static var _shared: Dictionary[String, EffectPicture] = {}
static var _icons: Dictionary[Vector2i, AtlasTexture] = {}
## Key of a move: its own pictures, by Part.
static var _own: Dictionary[String, Dictionary] = {}
static var _own_icons: Dictionary[String, AtlasTexture] = {}
static var _own_colours: Dictionary[String, Color] = {}
static var _own_counts: Dictionary[String, int] = {}
static var _own_forms: Dictionary[String, AttackData.Form] = {}
static var _fusions: Dictionary[String, EffectPicture] = {}
## Name of a picture: its values, and the name of its sheet.
static var _fusion_values: Dictionary[String, Dictionary] = {}
static var _fusion_sheets: Dictionary[String, String] = {}
static var _falling: Array[String] = []
## The same pictures in the second colour of their attack, and how far each type turns its colours, as a share of the whole circle.
static var _seconds: Dictionary[EffectPicture, EffectPicture] = {}
static var _turns: Dictionary[PokeType.Kind, float] = {}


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


## Pictures only this move has, by Part. Empty for most: they look like their type. See MOVES in tools/type_effects.py and tools/move_looks.py.
static func own_parts(move_key: String) -> Dictionary:
	_read()
	return _own.get(move_key, {})


## The colour of its rings, or the other one if it has none of its own.
static func own_colour(move_key: String, otherwise: Color) -> Color:
	_read()
	return _own_colours.get(move_key, otherwise)


## How many of its pictures run along with a ring, 0 if that is up to the size of the ring.
static func own_count(move_key: String) -> int:
	_read()
	return _own_counts.get(move_key, 0)


## The form that was chosen for a move by hand, -1 if it follows from the rules.
static func own_form(move_key: String) -> int:
	_read()
	return _own_forms.get(move_key, -1)


## If the user falls onto the crowd himself, in place of a picture.
static func falls_himself(move_key: String) -> bool:
	_read()
	return move_key in _falling


## The icon of a move: its own, or the one of its type and form.
static func icon_of(move: MoveRecord, form: AttackData.Form) -> Texture2D:
	_read()
	return _own_icons[move.key] if _own_icons.has(move.key) else icon(move.type, form)


## Pictures of the fused attacks with a show of their own, by name. See tools/fusion_art.py.
static func fusion(title: String) -> EffectPicture:
	if not _fusions.has(title):
		_read_fusions()
		_fusions[title] = EffectPicture.new(load(_FUSION_SHEET % _fusion_sheets[title]) as Texture2D, _fusion_values[title])
	return _fusions[title]


## Loads the pictures of a fused attack before it is used for the first time. There are several sheets because all of them together
## would be too large for a phone.
static func prepare_fusion(pair: String) -> void:
	_read_fusions()
	var sheet: String = _fusion_values["icon " + pair]["with"]
	for title: String in _fusion_sheets:
		if _fusion_sheets[title] == sheet:
			fusion(title)
	for value: Variant in (FusionShow.all()[pair] as FusionShow).motion.values(): # some of its pictures can be in another sheet
		if value is String and _fusion_sheets.has(value):
			fusion(value as String)


## Gives the memory back. What is needed again is loaded again.
static func forget_fusions() -> void:
	_fusions.clear()


static func _read_fusions() -> void:
	if not _fusion_values.is_empty():
		return
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_FUSION_DATA))
	for sheet: String in data:
		var pictures: Dictionary = data[sheet]
		for title: String in pictures:
			_fusion_values[title] = pictures[title]
			_fusion_sheets[title] = sheet


## The same picture in the second colour. The sheet with them is loaded when the first one is wanted. See tools/second_colours.py.
static func second(picture_: EffectPicture) -> EffectPicture:
	if not _seconds.has(picture_):
		_seconds[picture_] = picture_.on_sheet(load(_SECOND_SHEET) as Texture2D)
	return _seconds[picture_]


static func second_icon(icon_: Texture2D) -> Texture2D:
	var made: AtlasTexture = AtlasTexture.new()
	made.atlas = load(_SECOND_SHEET)
	made.region = (icon_ as AtlasTexture).region
	return made


static func second_tint(color: Color, type: PokeType.Kind) -> Color:
	_read()
	return Color.from_hsv(fposmod(color.h + _turns[type], 1.0), maxf(color.s, 0.3), color.v, color.a)


static func fusion_icon(pair: String) -> Texture2D:
	return fusion("icon " + pair).texture


static func _read() -> void:
	if not _parts.is_empty():
		return
	var sheet: Texture2D = load(_SHEET)
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_DATA))
	for type_key: String in data:
		var pictures: Dictionary = data[type_key]
		if type_key == _SECOND:
			for name_: String in pictures:
				_turns[PokeType.Kind[name_.to_upper()]] = (pictures[name_] as float) / 360.0
			continue
		if type_key == _ICONS:
			_read_icons(sheet, pictures)
			continue
		if type_key == _MOVES:
			_read_moves(sheet, pictures)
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
			_icons[Vector2i(PokeType.Kind[type_key.to_upper()] as int, AttackData.Form[key.to_upper()] as int)] = _cut(sheet, forms[key] as Array)


static func _read_moves(sheet: Texture2D, moves: Dictionary) -> void:
	for move_key: String in moves:
		var uses: Dictionary = moves[move_key]
		var parts: Dictionary[Part, EffectPicture] = {}
		for use: String in uses:
			if use == _ICON:
				_own_icons[move_key] = _cut(sheet, uses[use] as Array)
			elif use == _COLOUR:
				_own_colours[move_key] = Color(uses[use] as String)
			elif use == _COUNT:
				_own_counts[move_key] = int(uses[use] as float)
			elif use == _FORM:
				_own_forms[move_key] = AttackData.Form[(uses[use] as String).to_upper()]
			elif use == _HIMSELF:
				_falling.append(move_key)
			else:
				parts[Part[use.to_upper()] as Part] = EffectPicture.new(sheet, uses[use] as Dictionary)
		_own[move_key] = parts


static func _cut(sheet: Texture2D, place: Array) -> AtlasTexture:
	var made: AtlasTexture = AtlasTexture.new()
	made.atlas = sheet
	made.region = Rect2(place[0] as float, place[1] as float, place[2] as float, place[3] as float)
	return made
