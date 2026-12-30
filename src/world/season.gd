class_name Season
extends RefCounted
## What the calendar does to the arenas under an open sky: snow, falling leaves or blossoms, and the ghosts of Halloween.

enum Kind {
	NONE, ## No date is known, so nothing changes.
	SPRING,
	SUMMER,
	AUTUMN,
	WINTER,
}

const _AIR: Dictionary[Kind, WeatherData] = {
	Kind.SPRING: preload("res://data/season_blossoms.tres"),
	Kind.AUTUMN: preload("res://data/season_leaves.tres"),
	Kind.WINTER: preload("res://data/season_snow.tres"),
}
const _HALLOWEEN: Vector2i = Vector2i(1025, 1031) # month and day of the first and the last one


## A day as LocalText.day_number() gives it, 0 for none.
static func of_day(day: int) -> Kind:
	if day <= 0:
		return Kind.NONE
	var month: int = floori(day / 100.0) % 100
	return (floori(month % 12 / 3.0) + 3) % 4 + Kind.SPRING as Kind


## The last week of October.
static func is_halloween(day: int) -> bool:
	return day % 10000 >= _HALLOWEEN.x and day % 10000 <= _HALLOWEEN.y


## Whether an arena changes with the year: not under a roof, and not where it is always hot or cold.
static func reaches(arena: ArenaData) -> bool:
	return arena.has_seasons and arena.climate in [ArenaData.Climate.OPEN, ArenaData.Climate.NIGHT]


## What drifts through the air of an arena, null if it keeps its own.
static func air(kind: Kind, arena: ArenaData) -> WeatherData:
	if not reaches(arena) or arena.weather and arena.weather.kind != WeatherData.Kind.PLAIN:
		return null
	return _AIR.get(kind)
