class_name ArenaSky
extends RefCounted
## Night and weather over an arena. At night more ghosts come, and each weather makes the attacks of one type stronger.

const _COMING: Dictionary[WeatherData.Kind, WeatherData] = {
	WeatherData.Kind.RAIN: preload("res://data/rain.tres"),
	WeatherData.Kind.SUN: preload("res://data/sun.tres"),
	WeatherData.Kind.SANDSTORM: preload("res://data/sandstorm.tres"),
	WeatherData.Kind.HAIL: preload("res://data/hail.tres"),
}

var is_night: bool = false
var weather: WeatherData.Kind = WeatherData.Kind.PLAIN
var season: Season.Kind = Season.Kind.NONE
## It is Halloween, so more ghosts come everywhere and at every time of the day.
var is_haunted: bool = false


## World, stage and the day of the round alone decide, so one that goes on later has the same sky.
static func over(arena: ArenaData, data: RoundData, world_seed: int, stage: int, day: int = 0) -> ArenaSky:
	var sky: ArenaSky = ArenaSky.new()
	sky.season = Season.of_day(day)
	sky.is_haunted = Season.is_halloween(day)
	var luck: RandomNumberGenerator = Luck.in_stage(world_seed, stage, "sky")
	var may_be_dark: bool = luck.randf() < data.night_chance
	var may_change: bool = luck.randf() < data.weather_chance
	sky.is_night = arena.climate == ArenaData.Climate.NIGHT or may_be_dark and arena.climate != ArenaData.Climate.INSIDE
	var able: Array[WeatherData.Kind] = _able(arena, sky.is_night)
	if arena.weather and arena.weather.kind != WeatherData.Kind.PLAIN:
		sky.weather = arena.weather.kind
	elif may_change and not able.is_empty():
		sky.weather = able[luck.randi_range(0, able.size() - 1)]
	return sky


## The weather that comes over an arena, null if it keeps its own.
func coming_over(arena: ArenaData) -> WeatherData:
	return null if arena.weather and arena.weather.kind == weather else _COMING.get(weather)


## Share of all who come that are ghosts, whatever the ground says.
func ghosts(data: RoundData) -> float:
	return (data.night_ghosts if is_night else 0.0) + (data.halloween_ghosts if is_haunted else 0.0)


## What it changes, "" for nothing.
func text() -> String:
	if weather == WeatherData.Kind.PLAIN:
		if is_haunted:
			return Say.text("Halloween: mehr Geister")
		return Say.text("Nacht: mehr Geister") if is_night else ""
	var words: Array[String] = [Say.text(WeatherData.TITLES[weather]), PokeType.title(WeatherData.STRONGER[weather])]
	if is_haunted:
		return Say.text("Halloween und %s: mehr Geister, %s stärker") % words
	return (Say.text("Nacht und %s: mehr Geister, %s stärker") if is_night else Say.text("%s: %s-Attacken stärker")) % words


static func _able(arena: ArenaData, is_dark: bool) -> Array[WeatherData.Kind]:
	var able: Array[WeatherData.Kind] = arena.more_weather.duplicate()
	if arena.climate in [ArenaData.Climate.OPEN, ArenaData.Climate.NIGHT]:
		able.append(WeatherData.Kind.RAIN)
	if arena.climate == ArenaData.Climate.OPEN:
		able.append(WeatherData.Kind.SUN)
	if is_dark:
		able.erase(WeatherData.Kind.SUN)
	return able
