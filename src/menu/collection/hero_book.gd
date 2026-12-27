class_name HeroBook
extends RefCounted
## The big pictures of all species: HeroBook.picture(6) is number 6, HeroBook.picture(6, true) the same in its shiny colours.
##
## Give it to Sheet.hero() and Sheet.shade(), or draw its first 64 x 64 pixels. A picture is unpacked when somebody asks for it. That
## takes a fraction of a millisecond, so nothing has to be loaded in advance or in the background.

const _SHEET: String = "res://assets/menu/heroes/gen%d.tres"
const _FORMS: String = "res://assets/menu/heroes/forms.tres"
const _UNKNOWN: String = "res://assets/menu/heroes/unknown.tres"
const _FIRST_FORM: int = 5001 # see SpeciesForm.hero
const _KEPT: int = 48 # pictures that stay unpacked, the ones used last

static var _sheets: Dictionary[int, HeroSheet] = {}
static var _pictures: Dictionary[int, HeroPicture] = {} # the one used last at the end


## The picture with the question mark if there is no such number. Shared, so do not change it.
static func picture(number: int, shiny: bool = false) -> HeroPicture:
	var key: int = number * 2 + (1 if shiny else 0)
	var found: HeroPicture = _pictures.get(key)
	if found == null:
		found = _unpack(number, shiny)
		if _pictures.size() >= _KEPT:
			_pictures.erase(_pictures.keys()[0])
	else:
		_pictures.erase(key)
	_pictures[key] = found
	return found


static func _unpack(number: int, shiny: bool) -> HeroPicture:
	var sheet: HeroSheet = _sheet(number)
	var own: int = number if sheet.has(number) else sheet.first
	var image: Image = Image.new()
	image.load_png_from_buffer(sheet.file(own, shiny))
	var made: HeroPicture = HeroPicture.new()
	made.set_image(image)
	made.body = sheet.body(own)
	return made


static func _sheet(number: int) -> HeroSheet:
	if number >= _FIRST_FORM:
		if not _sheets.has(_FIRST_FORM):
			_sheets[_FIRST_FORM] = load(_FORMS)
		if _sheets[_FIRST_FORM].has(number):
			return _sheets[_FIRST_FORM]
	var generation: int = SpeciesBook.generation_of(number) if number >= 1 and number <= SpeciesBook.count() else 0
	if not _sheets.has(generation):
		_sheets[generation] = load(_SHEET % generation if generation > 0 else _UNKNOWN)
	return _sheets[generation]
