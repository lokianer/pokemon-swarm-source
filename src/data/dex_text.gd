class_name DexText
extends RefCounted
## What the Pokédex writes about every kind, in both languages, and how large and heavy it is. The texts are those of the games, tools/fetch_entries.py brings them.

const _FILE: String = "res://assets/text/entries.json"

static var _texts: Dictionary = {}


## Regional forms have none of their own.
static func of(number: int) -> String:
	var record: SpeciesRecord = SpeciesBook.record(number)
	if SpeciesBook.is_regional(number):
		return Say.text("Eine Regionalform von %s.") % SpeciesBook.record(record.national).title
	return _line(_read(), number)


## "Schatten-Pokémon". A regional form is of the same kind as its usual one.
static func kind_of(number: int) -> String:
	return _line(_read().get("kinds", {}) as Dictionary, SpeciesBook.record(number).national)


## In metres, 0 if nobody knows.
static func height_of(number: int) -> float:
	return _size(number, 0)


## In kilograms, 0 if nobody knows.
static func weight_of(number: int) -> float:
	return _size(number, 1)


static func _line(of_both: Dictionary, number: int) -> String:
	var all: Array = of_both.get("en" if Say.is_english else "de", [])
	return all[number - 1] if number <= all.size() else ""


## Two numbers for everybody, in tenths.
static func _size(number: int, which: int) -> float:
	var all: Array = _read().get("sizes", [])
	var place: int = (number - 1) * 2 + which
	return (all[place] as float) / 10.0 if place < all.size() else 0.0


static func _read() -> Dictionary:
	if _texts.is_empty() and FileAccess.file_exists(_FILE):
		_texts = JSON.parse_string(FileAccess.get_file_as_string(_FILE))
	return _texts
