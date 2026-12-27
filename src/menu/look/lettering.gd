class_name Lettering
extends RefCounted
## Writes in the typeface of the menus (capitals and digits) or in the two fonts of the game. A line rises with the
## surfaces: every twelve pixels the next letter stands one pixel higher.

const SMALL: FontFile = preload("res://assets/menu/font_small.fnt")
const MEDIUM: FontFile = preload("res://assets/menu/font_medium.fnt")
const LARGE: FontFile = preload("res://assets/menu/font_large.fnt")
const HUGE: FontFile = preload("res://assets/menu/font_huge.fnt")
const TEXT: FontFile = preload("res://assets/fonts/normal.fnt")
const FINE: FontFile = preload("res://assets/fonts/small.fnt")
## Height of a capital.
const CAPITAL: Dictionary[FontFile, float] = {SMALL: 10.0, MEDIUM: 15.0, LARGE: 25.0, HUGE: 40.0, TEXT: 10.0, FINE: 8.0}

const _STEP: float = 12.0


static func width(font: FontFile, text: String) -> float:
	var sum: float = 0.0
	text = _spell(font, text)
	for i: int in text.length():
		var with: FontFile = _with(font, text.unicode_at(i))
		sum += with.get_char_size(text.unicode_at(i), with.fixed_size).x
	return sum


## The typeface of the menus has only capitals and digits: signs like the one for a female come from the usual one.
static func _with(font: FontFile, letter: int) -> FontFile:
	return font if font.has_char(letter) else TEXT


## It has no capital for this one either.
static func _spell(font: FontFile, text: String) -> String:
	return text if font == TEXT or font == FINE else text.replace("ß", "SS")


## Whether there is a letter that neither this typeface nor the usual one has.
static func has_gaps(font: FontFile, text: String) -> bool:
	for i: int in text.length():
		if not _with(font, text.unicode_at(i)).has_char(text.unicode_at(i)):
			return true
	return false


## The text in lines that are not longer than this.
static func wrap(font: FontFile, text: String, wide: float) -> Array[String]:
	var lines: Array[String] = []
	var line: String = ""
	for word: String in text.split(" ", false):
		var longer: String = word if line == "" else line + " " + word
		if line != "" and width(font, longer) > wide:
			lines.append(line)
			line = word
		else:
			line = longer
	if line != "":
		lines.append(line)
	return lines


## Starts at the left end of the base line and returns where the next letter would stand.
## `shadow` is a hard copy to the lower left. With `shown` below 1 only the first part of the letters is there.
static func write(on: CanvasItem, font: FontFile, at: Vector2, text: String, color: Color, shadow: Color = Color(0, 0, 0, 0), depth: int = 1, shown: float = 1.0) -> float:
	text = _spell(font, text)
	var last: int = ceili(text.length() * clampf(shown, 0.0, 1.0))
	if shadow.a > 0.0:
		for i: int in depth:
			_line(on, font, at + Vector2(-1 - i, 1 + i), text, shadow, last)
	return _line(on, font, at, text, color, last)


static func write_centered(on: CanvasItem, font: FontFile, middle: Vector2, text: String, color: Color, shadow: Color = Color(0, 0, 0, 0), depth: int = 1) -> void:
	var wide: float = width(font, text)
	write(on, font, (middle + Vector2(-wide * 0.5, wide * 0.5 * Slant.RISE)).floor(), text, color, shadow, depth)


static func write_right(on: CanvasItem, font: FontFile, end: Vector2, text: String, color: Color, shadow: Color = Color(0, 0, 0, 0), depth: int = 1) -> void:
	var wide: float = width(font, text)
	write(on, font, (end + Vector2(-wide, wide * Slant.RISE)).floor(), text, color, shadow, depth)


static func _line(on: CanvasItem, font: FontFile, at: Vector2, text: String, color: Color, last: int) -> float:
	var x: float = at.x
	var first: int = floori(at.x / _STEP)
	for i: int in last:
		var with: FontFile = _with(font, text.unicode_at(i))
		x += with.draw_char(on.get_canvas_item(), Vector2(x, at.y - floori(x / _STEP) + first), text.unicode_at(i), with.fixed_size, color)
	return x


## 48217 becomes 48.217.
static func number(value: int) -> String:
	var digits: String = str(absi(value))
	var text: String = ""
	for i: int in digits.length():
		if i > 0 and (digits.length() - i) % 3 == 0:
			text += "," if Say.is_english else "."
		text += digits[i]
	return ("-" if value < 0 else "") + text


## 46020 seconds become 12:47.
static func hours(seconds: int) -> String:
	return "%d:%02d" % [floori(seconds / 3600.0), floori(seconds / 60.0) % 60]


static func minutes(seconds: int) -> String:
	return "%d:%02d" % [floori(seconds / 60.0), seconds % 60]
