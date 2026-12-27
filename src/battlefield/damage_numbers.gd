class_name DamageNumbers
extends Node2D
## Small numbers that rise from a hit. Gold: very effective. Grey: not very effective. Red: the player was hit.
## Hits close to each other add up to one number in the colour of the largest part, and no number lies on another one: a crowd
## stays visible.

const _TIME: float = 0.7
const _RISE: float = 9.0
const _MOST: int = 24
const _JOIN: float = 34.0 # pixels
const _JOIN_TIME: float = 0.3 # seconds a number still grows
const _GLYPHS: String = "0123456789!+"
## Not very effective, usual, very effective.
const _COLORS: Array[Color] = [Color("aab4c4"), Color.WHITE, Palette.GOLD]
const _ROW: float = 9.0 # pixels a number moves up if another one is in its way
const _TRIES: int = 4


class Number:
	extends RefCounted
	## Middle of the first hit, to find hits that belong to it.
	var place: Vector2
	## Where its middle begins to rise.
	var at: Vector2
	var amount: int = 0
	## The same as in _COLORS.
	var parts: PackedInt32Array = [0, 0, 0]
	var color: Color
	var glyphs: PackedInt32Array
	var digits: EffectPicture
	## Pixels from one digit to the next.
	var step: int = 5
	var time: float = 0.0


var _numbers: Array[Number] = []


func show_hit(at: Vector2, hit: DamageRules.Hit) -> void:
	var kind: int = 1 if hit.effectiveness == 1.0 else 2 if hit.effectiveness > 1.0 else 0
	for number: Number in _numbers:
		if number.amount > 0 and number.time < _JOIN_TIME and number.place.distance_squared_to(at) < _JOIN * _JOIN:
			number.amount += hit.amount
			number.parts[kind] += hit.amount
			var largest: int = number.parts.find(maxi(number.parts[0], maxi(number.parts[1], number.parts[2])))
			number.color = _COLORS[largest]
			_write(number, "%d%s" % [number.amount, "!" if largest == 2 else ""])
			return
	show_text(at, "%d%s" % [hit.amount, "!" if kind == 2 else ""], _COLORS[kind], false)
	var newest: Number = _numbers.back()
	newest.amount = hit.amount
	newest.parts[kind] = hit.amount


## How many numbers can be seen, and what they add up to.
func count() -> int:
	return _numbers.size()


func total() -> int:
	var sum: int = 0
	for number: Number in _numbers:
		sum += number.amount
	return sum


## Digits, + and !, nothing else.
func show_text(at: Vector2, text: String, color: Color, big: bool) -> void:
	if _numbers.size() >= _MOST:
		_numbers.pop_front()
	var number: Number = Number.new()
	number.digits = EffectBook.shared("digits_large" if big else "digits")
	number.step = 6 if big else 5
	number.place = at
	number.at = at
	number.color = color
	_write(number, text)
	_numbers.append(number)


func _write(number: Number, text: String) -> void:
	var longer: bool = text.length() > number.glyphs.size()
	number.glyphs.clear()
	for letter: String in text:
		number.glyphs.append(maxi(0, _GLYPHS.find(letter)))
	if longer:
		_make_room(number)


## Moves it up until it lies on no other number.
func _make_room(number: Number) -> void:
	for i: int in _TRIES:
		var free: bool = true
		for other: Number in _numbers:
			if other != number and _area(other).intersects(_area(number)):
				free = false
				break
		if free:
			return
		number.at.y -= _ROW


## What it covers now.
func _area(number: Number) -> Rect2:
	var size: Vector2 = Vector2(number.glyphs.size() * number.step + 1, number.digits.size.y - 2)
	return Rect2(number.at - Vector2(0, _risen(number)) - size * 0.5, size)


func _risen(number: Number) -> float:
	var left: float = 1.0 - number.time / _TIME
	return _RISE * (1.0 - left * left)


func _process(delta: float) -> void:
	if _numbers.is_empty():
		return
	for i: int in range(_numbers.size() - 1, -1, -1):
		_numbers[i].time += delta
		if _numbers[i].time >= _TIME:
			_numbers.remove_at(i)
	queue_redraw()


func _draw() -> void:
	for number: Number in _numbers:
		var tint: Color = Color(number.color, clampf((1.0 - number.time / _TIME) * 4.0, 0.0, 1.0))
		var at: Vector2 = (number.at - Vector2((number.glyphs.size() - 1) * number.step * 0.5, _risen(number))).round()
		for i: int in number.glyphs.size():
			number.digits.paint(self, at + Vector2(i * number.step, 0), number.glyphs[i], tint)
