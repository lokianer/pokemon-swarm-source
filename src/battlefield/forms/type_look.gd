class_name TypeLook
extends RefCounted
## How the attacks of a type look: three shades of its colour and the pictures they are put together from.
## Most moves have some pictures of their own, see EffectBook.own_parts().

static var _all: Dictionary[PokeType.Kind, TypeLook] = {}
static var _moves: Dictionary[String, TypeLook] = {}
static var _seconds: Dictionary[TypeLook, TypeLook] = {}

var kind: PokeType.Kind
var main: Color
var light: Color
var dark: Color
## See EffectBook.Part.
var fly: EffectPicture
var hit: EffectPicture
var area: EffectPicture
var trail: EffectPicture
var fan: EffectPicture
var orbit: EffectPicture
var fall: EffectPicture
var burst: EffectPicture
var stream: EffectPicture
var lie: EffectPicture
var wave: EffectPicture
var mark: EffectPicture
var jump: EffectPicture
## Parts that belong to the move and not to its type.
var own: Dictionary = {}
## How many of them run along with a ring, 0: as many as fit.
var count: int = 0
## The user falls down himself.
var himself: bool = false


static func of(type: PokeType.Kind) -> TypeLook:
	if not _all.has(type):
		_all[type] = TypeLook.new(type)
	return _all[type]


## The look of an attack: the one of its type, unless its move has pictures of its own.
static func of_attack(attack: AttackData) -> TypeLook:
	var key: String = attack.move.key if attack.move and attack.show == null else ""
	if EffectBook.own_parts(key).is_empty() and not EffectBook.falls_himself(key):
		return of(attack.type)
	if not _moves.has(key):
		_moves[key] = TypeLook.new(attack.type, key)
	return _moves[key]


## The same in the second colour of its type, for attacks that have reached silver.
static func second_of(attack: AttackData) -> TypeLook:
	var usual: TypeLook = of_attack(attack)
	if not _seconds.has(usual):
		_seconds[usual] = usual._in_second_colour(attack.move.key)
	return _seconds[usual]


func _in_second_colour(move_key: String) -> TypeLook:
	var other: TypeLook = TypeLook.new(kind, move_key)
	other.main = EffectBook.second_tint(main, kind)
	other.light = EffectBook.second_tint(light, kind)
	other.dark = EffectBook.second_tint(dark, kind)
	other.own = own.duplicate()
	for which: EffectBook.Part in other.own:
		other.own[which] = EffectBook.second(own[which] as EffectPicture)
	for part: StringName in [&"fly", &"hit", &"area", &"trail", &"fan", &"orbit", &"fall", &"burst", &"stream", &"lie", &"wave", &"mark", &"jump"]:
		other.set(part, EffectBook.second(get(part) as EffectPicture))
	return other


func _init(type: PokeType.Kind, move_key: String = "") -> void:
	kind = type
	own = EffectBook.own_parts(move_key)
	count = EffectBook.own_count(move_key)
	himself = EffectBook.falls_himself(move_key)
	var colour: Color = EffectBook.own_colour(move_key, PokeType.COLORS[type])
	main = _vivid(colour)
	light = colour.lightened(0.78)
	dark = colour.darkened(0.62)
	fly = _part(EffectBook.Part.FLY)
	hit = _part(EffectBook.Part.HIT)
	area = _part(EffectBook.Part.AREA)
	trail = _part(EffectBook.Part.TRAIL)
	fan = _part(EffectBook.Part.FAN)
	orbit = _part(EffectBook.Part.ORBIT)
	fall = _part(EffectBook.Part.FALL)
	burst = _part(EffectBook.Part.BURST)
	stream = _part(EffectBook.Part.STREAM)
	lie = _part(EffectBook.Part.LIE)
	wave = _part(EffectBook.Part.WAVE)
	mark = _part(EffectBook.Part.MARK)
	jump = _part(EffectBook.Part.JUMP)


func _part(which: EffectBook.Part) -> EffectPicture:
	return own[which] if own.has(which) else EffectBook.part(kind, which)


## A little stronger than on the cards: it has to stand out from grass, sand and snow. Pale colours become bright instead.
static func _vivid(color: Color) -> Color:
	if color.s < 0.35:
		return Color.from_hsv(color.h, color.s, minf(1.0, color.v * 1.38))
	return Color.from_hsv(color.h, minf(1.0, color.s * 1.25), minf(1.0, color.v * 1.12))
