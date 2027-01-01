class_name GameSettings
extends RefCounted
## What the player has set. Change a value and changed goes out, so that it works at once. Call Profile.save() when the page is left.

signal changed


const SMALLEST_STICK: float = 0.8
const LARGEST_STICK: float = 1.4
const FRAME_RATES: Array[int] = [60, 120]
const WEAKEST_LIGHT: float = 0.4

## Volumes from 0 to 1.
var music: float = 0.8:
	set(value):
		music = clampf(value, 0.0, 1.0)
		changed.emit()
var effects: float = 0.8:
	set(value):
		effects = clampf(value, 0.0, 1.0)
		changed.emit()
var cries: float = 0.8:
	set(value):
		cries = clampf(value, 0.0, 1.0)
		changed.emit()
## How bright the picture is, for playing in the dark: 1 is the usual picture.
var light: float = 1.0:
	set(value):
		light = clampf(value, WEAKEST_LIGHT, 1.0)
		changed.emit()
var vibration: bool = true:
	set(value):
		vibration = value
		changed.emit()
var damage_numbers: bool = true:
	set(value):
		damage_numbers = value
		changed.emit()
## The map in the corner of the field, a MiniMap.Mode.
var map: int = MiniMap.Mode.OFF:
	set(value):
		map = clampi(value, 0, MiniMap.Mode.size() - 1)
		changed.emit()
## Factor for the size of the stick on the glass.
var stick_size: float = 1.0:
	set(value):
		stick_size = clampf(value, SMALLEST_STICK, LARGEST_STICK)
		changed.emit()
## One of FRAME_RATES.
var frame_rate: int = 60:
	set(value):
		frame_rate = value if value in FRAME_RATES else FRAME_RATES[0]
		changed.emit()

## With one screen: field above panel, instead of side by side as on a handheld.
var upright: bool = false:
	set(value):
		upright = value
		changed.emit()
## "de" or "en", empty as long as the player has not chosen: then it is the language of the device.
var language: String = "":
	set(value):
		language = value if value in ["de", "en"] else ""
		changed.emit()

## Whether the game may ask online for a newer version when it starts.
var updates: bool = true:
	set(value):
		updates = value
		changed.emit()

## Whether the own trainer is to be seen in the menus and at the camp.
var trainer: bool = true:
	set(value):
		trainer = value
		changed.emit()

## Whether Discord shows what is played. Only on a computer.
var discord: bool = false:
	set(value):
		discord = value
		changed.emit()

## Keys and buttons of a gamepad that are not the usual ones, see KeyBook.
var keys: Dictionary[StringName, int] = {}:
	set(value):
		keys = value
		changed.emit()
var buttons: Dictionary[StringName, int] = {}:
	set(value):
		buttons = value
		changed.emit()

var _rest: Dictionary = {}


func to_table() -> Dictionary:
	var data: Dictionary = _rest.duplicate()
	data.merge({
		"music": music, "effects": effects, "cries": cries, "light": light, "vibration": vibration, "damage_numbers": damage_numbers, "map": map,
		"stick_size": stick_size, "frame_rate": frame_rate, "language": language, "upright": upright, "updates": updates, "discord": discord, "trainer": trainer,
		"keys": keys, "buttons": buttons,
	}, true)
	return data


func restore(data: Dictionary) -> void:
	music = SaveFile.take_float(data, "music", music)
	effects = SaveFile.take_float(data, "effects", effects)
	cries = SaveFile.take_float(data, "cries", cries)
	light = SaveFile.take_float(data, "light", light)
	vibration = SaveFile.take_bool(data, "vibration", vibration)
	damage_numbers = SaveFile.take_bool(data, "damage_numbers", damage_numbers)
	map = SaveFile.take_int(data, "map", map)
	stick_size = SaveFile.take_float(data, "stick_size", stick_size)
	frame_rate = SaveFile.take_int(data, "frame_rate", frame_rate)
	language = SaveFile.take_text(data, "language")
	upright = SaveFile.take_bool(data, "upright", upright)
	updates = SaveFile.take_bool(data, "updates", updates)
	discord = SaveFile.take_bool(data, "discord", discord)
	trainer = SaveFile.take_bool(data, "trainer", trainer)
	keys = _take_numbers(data, "keys")
	buttons = _take_numbers(data, "buttons")
	_rest = data


static func _take_numbers(data: Dictionary, name: String) -> Dictionary[StringName, int]:
	var found: Dictionary[StringName, int] = {}
	var table: Dictionary = SaveFile.take_table(data, name)
	for what: String in table.keys():
		var number: int = SaveFile.take_int(table, what, KeyBook.NOTHING)
		if StringName(what) in KeyBook.ORDER and number != KeyBook.NOTHING:
			found[StringName(what)] = number
	return found
