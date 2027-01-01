class_name SettingsPage
extends MenuPage
## Sound, light, stick and whatever else can be set. Everything works at once and is saved when the page is left. Left and right change the
## marked value, a finger pulls it to where it wants it.

## The same text as docs/evolutions.md, for the browser.
const _GUIDE: String = "https://lokianer.github.io/pokemon-swarm-source/"
const _STEP: float = 0.1 # of a slider
## Has a page of its own instead of a value.
const _KEYS: StringName = &"keys"
const _ORDER: Array[StringName] = [&"music", &"effects", &"cries", &"light", &"stick_size", &"vibration", &"damage_numbers", &"map", &"trainer", &"frame_rate", &"language", &"updates"]
## Least and most of those with a slider. The others only have two sides.
const _SLIDERS: Dictionary[StringName, Vector2] = {
	&"music": Vector2(0.0, 1.0),
	&"effects": Vector2(0.0, 1.0),
	&"cries": Vector2(0.0, 1.0),
	&"light": Vector2(GameSettings.WEAKEST_LIGHT, 1.0),
	&"stick_size": Vector2(GameSettings.SMALLEST_STICK, GameSettings.LARGEST_STICK),
}
const _TITLES: Dictionary[StringName, String] = {
	&"music": "MUSIK",
	&"effects": "GERÄUSCHE",
	&"cries": "RUFE",
	&"light": "HELLIGKEIT",
	&"keys": "TASTEN",
	&"stick_size": "STICK",
	&"vibration": "VIBRATION",
	&"damage_numbers": "SCHADENSZAHLEN",
	&"map": "KARTE",
	&"trainer": "TRAINER",
	&"frame_rate": "BILDRATE",
	&"language": "SPRACHE",
	&"updates": "ONLINE-CHECK",
	&"discord": "DISCORD-STATUS",
	&"upright": "AUSRICHTUNG",
}
const _TEXTS: Dictionary[StringName, String] = {
	&"music": "Lautstärke der Musik.",
	&"effects": "Lautstärke der Geräusche.",
	&"cries": "Lautstärke der Pokémon-Rufe.",
	&"light": "Gilt für Menüs und Runde.",
	&"keys": "Tastatur und Gamepad selbst belegen.",
	&"stick_size": "Größe des Touch-Sticks.",
	&"vibration": "Vibriert bei Treffern und Bossen.",
	&"damage_numbers": "Zeigt den Schaden über Gegnern.",
	&"map": "Zeigt Gelände und Pokébälle.",
	&"trainer": "Zeigt deine Figur im Menü und im Lager.",
	&"frame_rate": "120 braucht mehr Akku.",
	&"language": "Auch für Namen und Attacken.",
	&"updates": "Sucht beim Start auf GitHub nach Updates.",
	&"discord": "Zeigt in Discord, was du spielst.",
	&"upright": "Gilt bei einem Bildschirm.",
}
## Somebody who can do that: sings, booms, calls, glows, scratches with its claws, grabs, shakes the ground, hits, sees everything from above, plays a part, runs, talks, lives in the net, sits in devices, turns.
const _FACES: Dictionary[StringName, int] = {
	&"music": 39,
	&"effects": 101,
	&"cries": 18,
	&"light": 4,
	&"keys": 52,
	&"stick_size": 66,
	&"vibration": 50,
	&"damage_numbers": 57,
	&"map": 16,
	&"trainer": 122,
	&"frame_rate": 135,
	&"language": 441,
	&"updates": 137,
	&"discord": 479,
	&"upright": 327,
}

const _MAPS: Array[String] = ["AUS", "KLEIN", "GROSS"]

## Only with one screen it can be wide or upright.
static var can_turn: bool = false

var _above: PosterUpper


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	var all: Array[StringName] = _ORDER.duplicate()
	if KeyBook.is_possible():
		all.insert(all.find(&"stick_size"), _KEYS)
	if DiscordStatus.is_possible():
		all.append(&"discord")
	if can_turn:
		all.append(&"upright")
	list.fill(all, 1, 44.0)


func title() -> String:
	return Say.text("EINSTELLUNGEN")


func rows() -> Array[Array]:
	if field: # nothing is replaced under a running round
		return [[LIST], [BACK, &"guide", NOTE]]
	return [[LIST], [&"transfer", &"erase"], [BACK, &"guide", NOTE]]


func heights() -> Array[float]:
	if field:
		return [220.0, 50.0]
	return [176.0, 50.0, 44.0]


func kind(entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(_FACES[entry]).types[0] if _FACES.has(entry) else PokeType.Kind.STEEL


func look(entry: StringName) -> EntryLook:
	if entry == NOTE:
		return EntryLook.make(Say.text("VERSION"), Lettering.SMALL, [version()], kind(entry))
	if entry == &"guide":
		return EntryLook.make(Say.text("GUIDE"), Lettering.SMALL, [], PokeType.Kind.GRASS)
	if entry == &"erase":
		return EntryLook.make(Say.text("LÖSCHEN"), Lettering.MEDIUM, [Say.text("Alle Daten")], kind(entry))
	return EntryLook.make(Say.text("SPIELSTAND"), Lettering.MEDIUM, [Say.text("Export und Import")], kind(entry)) if entry == &"transfer" else super(entry)


static func version() -> String:
	return ProjectSettings.get_setting("application/config/version", "")


## In the language of the game.
static func guide_page() -> String:
	return _GUIDE if Say.is_english else _GUIDE + "de/"


func closed() -> void:
	profile.save()


# --- Values

func value_text(entry: StringName) -> String:
	if entry == _KEYS:
		return Say.text("UMLEGEN")
	if entry == &"upright":
		return Say.text("HOCHFORMAT") if profile.settings.upright else Say.text("QUERFORMAT")
	if entry == &"language":
		return "ENGLISH" if Say.is_english else "DEUTSCH"
	if entry == &"map":
		return Say.text(_MAPS[profile.settings.map])
	var value: Variant = profile.settings.get(entry)
	if _SLIDERS.has(entry):
		return LocalText.percent(value as float)
	if entry == &"frame_rate":
		return Say.text("%d FPS") % profile.settings.frame_rate
	return Say.text("AN") if (value as bool) else Say.text("AUS")


## Where the slider stands, 0 to 1. For the others which side is on.
func _share(entry: StringName) -> float:
	if _SLIDERS.has(entry):
		return inverse_lerp(_SLIDERS[entry].x, _SLIDERS[entry].y, profile.settings.get(entry) as float)
	if entry == &"frame_rate":
		return 1.0 if profile.settings.frame_rate == GameSettings.FRAME_RATES[1] else 0.0
	if entry == &"language":
		return float(Say.is_english)
	if entry == &"map":
		return profile.settings.map / float(_MAPS.size() - 1)
	return 1.0 if (profile.settings.get(entry) as bool) else 0.0


## How many there are to choose from without a slider.
func _sides(entry: StringName) -> int:
	return _MAPS.size() if entry == &"map" else 2


## One step as a part of the whole way.
func _stride(entry: StringName) -> float:
	if not _SLIDERS.has(entry):
		return 1.0 / (_sides(entry) - 1)
	return _STEP / (_SLIDERS[entry].y - _SLIDERS[entry].x)


func _set_share(entry: StringName, share: float) -> void:
	var next: float = clampf(share, 0.0, 1.0)
	if _SLIDERS.has(entry):
		var value: float = snappedf(lerpf(_SLIDERS[entry].x, _SLIDERS[entry].y, next), _STEP)
		if is_equal_approx(value, profile.settings.get(entry) as float):
			return
		profile.settings.set(entry, value)
	elif entry == &"map":
		profile.settings.map = roundi(next * (_MAPS.size() - 1))
	elif is_equal_approx(roundf(next), _share(entry)):
		return
	elif entry == &"language":
		Say.is_english = next > 0.5
		profile.settings.language = "en" if Say.is_english else "de"
		profile.renew()
	elif entry == &"frame_rate":
		profile.settings.frame_rate = GameSettings.FRAME_RATES[1 if next > 0.5 else 0]
	else:
		profile.settings.set(entry, next > 0.5)
	if _above and _above.poster.kicker == Say.text(_TITLES[entry]): # the same picture, only the number is another one
		_above.poster.headline = value_text(entry)
		_above.poster.share = _share(entry) if _SLIDERS.has(entry) else -1.0
		_above.wake()


func turn(entry: StringName, direction: int) -> bool:
	if not list.has(entry) or entry == _KEYS:
		return false
	_set_share(entry, _share(entry) + direction * _stride(entry))
	return true


## The button for choosing goes round: after the loudest comes silence.
func choose(entry: StringName) -> void:
	if entry == &"guide":
		WebPage.open(guide_page())
		return
	if entry == _KEYS:
		flow.open(KeysPage.new())
		return
	if entry == &"erase":
		flow.open(ErasePage.new())
		return
	if entry == &"transfer":
		flow.open(TransferPage.new())
		return
	var next: float = _share(entry) + _stride(entry)
	_set_share(entry, next if next < 1.01 else 0.0)


## Pulls the slider, or taps on it. A tap on the name only marks it.
func slide(entry: StringName, place: Vector2, is_tap: bool) -> bool:
	if not _SLIDERS.has(entry):
		return false
	flow.mark(entry)
	var bar: Rect2 = _bar(list.area_at(list.entries.find(entry)))
	if not is_tap or place.y > bar.position.y - 9.0:
		_set_share(entry, (place.x - bar.position.x) / bar.size.x)
	return true


# --- Looks

func _bar(area: Rect2) -> Rect2:
	return Rect2(area.position.x + 14.0, area.end.y - 17.0, area.size.x - 34.0, 7.0)


func draw_cell(on: CanvasItem, entry: StringName, area: Rect2, view: EntriesLower) -> void:
	var here: bool = entry == marked
	var light: PackedColorArray = Ramp.of(kind(entry)) if here else view.ramp
	Slant.fill(on, area.grow_individual(0, 0, 0, -2), light[Ramp.DEEP] if here else light[Ramp.INK])
	if here:
		view.draw_frame(on, area.grow_individual(0, 0, 0, -2), light[Ramp.LIGHT])
	var line: float = area.position.y + 17.0
	var word: Color = light[Ramp.GLOW] if here else Ramp.pale(view.ramp)
	Lettering.write(on, Lettering.SMALL, Slant.to_screen(area.position.x + 14.0, line).floor(), Say.text(_TITLES[entry]), word, light[Ramp.MID] if here else Color(0, 0, 0, 0))
	Lettering.write_right(on, Lettering.SMALL, Slant.to_screen(area.end.x - 20.0, line).floor(), value_text(entry), light[Ramp.LIGHT] if here else word)
	if entry == _KEYS:
		return
	var bar: Rect2 = _bar(area)
	var full: Color = light[Ramp.LIGHT] if here else view.ramp[Ramp.LIGHT].lerp(view.ramp[Ramp.INK], 0.45)
	if _SLIDERS.has(entry):
		Slant.fill(on, bar, light[Ramp.INK] if here else light[Ramp.SHADE])
		var long: float = roundf(bar.size.x * _share(entry))
		Slant.fill(on, Rect2(bar.position, Vector2(long, bar.size.y)), full)
		Slant.fill(on, Rect2(bar.position + Vector2(long - 4.0, -3.0), Vector2(8.0, bar.size.y + 6.0)), word)
		return
	var sides: int = _sides(entry)
	var wide: float = (bar.size.x + 4.0) / sides
	for side: int in sides: # the one that counts is lit
		var part: Rect2 = Rect2(bar.position + Vector2(side * wide, 0), Vector2(wide - 4.0, bar.size.y))
		Slant.fill(on, part, full if side == roundi(_share(entry) * (sides - 1)) else light[Ramp.INK] if here else light[Ramp.SHADE])


func poster(entry: StringName) -> Poster:
	if entry == &"guide":
		return Poster.make(PokeType.Kind.GRASS, Say.text("GUIDE"), Say.text("NACHSCHLAGEN"), Lettering.wrap(Lettering.TEXT, Say.text("Entwicklungen, nächste Generation und Fernkampf. Öffnet sich im Browser."), 190.0), HeroBook.picture(137))
	if entry == &"transfer" or entry == &"erase":
		return TransferPage.summary(profile, profile.has_run(), Say.text("SPIELSTAND"))
	if not _FACES.has(entry):
		return super(entry)
	var show: Poster = Poster.make(kind(entry), Say.text(_TITLES[entry]), value_text(entry), Lettering.wrap(Lettering.TEXT, Say.text(_TEXTS[entry]), 190.0), HeroBook.picture(_FACES[entry]))
	show.share = _share(entry) if _SLIDERS.has(entry) else -1.0
	show.flock = Flock.of(show.kind, profile)
	show.formation = Herd.Formation.STREAM
	return show


func upper(entry: StringName) -> PageView:
	_above = PosterUpper.new(poster(entry))
	_above.is_running = true
	return _above
