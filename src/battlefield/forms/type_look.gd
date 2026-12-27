class_name TypeLook
extends RefCounted
## How the attacks of a type look: three shades of its colour and the pictures they are put together from.

static var _all: Dictionary[PokeType.Kind, TypeLook] = {}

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


static func of(type: PokeType.Kind) -> TypeLook:
	if not _all.has(type):
		_all[type] = TypeLook.new(type)
	return _all[type]


func _init(type: PokeType.Kind) -> void:
	kind = type
	main = _vivid(PokeType.COLORS[type])
	light = PokeType.COLORS[type].lightened(0.78)
	dark = PokeType.COLORS[type].darkened(0.62)
	fly = EffectBook.part(type, EffectBook.Part.FLY)
	hit = EffectBook.part(type, EffectBook.Part.HIT)
	area = EffectBook.part(type, EffectBook.Part.AREA)
	trail = EffectBook.part(type, EffectBook.Part.TRAIL)
	fan = EffectBook.part(type, EffectBook.Part.FAN)
	orbit = EffectBook.part(type, EffectBook.Part.ORBIT)
	fall = EffectBook.part(type, EffectBook.Part.FALL)
	burst = EffectBook.part(type, EffectBook.Part.BURST)
	stream = EffectBook.part(type, EffectBook.Part.STREAM)
	lie = EffectBook.part(type, EffectBook.Part.LIE)
	wave = EffectBook.part(type, EffectBook.Part.WAVE)
	mark = EffectBook.part(type, EffectBook.Part.MARK)
	jump = EffectBook.part(type, EffectBook.Part.JUMP)


## A little stronger than on the cards: it has to stand out from grass, sand and snow. Pale colours become bright instead.
static func _vivid(color: Color) -> Color:
	if color.s < 0.35:
		return Color.from_hsv(color.h, color.s, minf(1.0, color.v * 1.38))
	return Color.from_hsv(color.h, minf(1.0, color.s * 1.25), minf(1.0, color.v * 1.12))
