class_name PlayedRound
extends RefCounted
## One of the last rounds, for the statistics page and for the average.

## Level at the end, and what went into the nest with the bosses.
var level: int = 0
var levels: int = 0
var defeated: int = 0
var won: bool = false
## Who led, in its last form.
var leader: int = 0


func to_table() -> Dictionary:
	return { "level": level, "levels": levels, "defeated": defeated, "won": won, "leader": leader }


static func from_table(data: Dictionary) -> PlayedRound:
	var played: PlayedRound = PlayedRound.new()
	played.level = maxi(0, SaveFile.take_int(data, "level"))
	played.levels = maxi(0, SaveFile.take_int(data, "levels"))
	played.defeated = maxi(0, SaveFile.take_int(data, "defeated"))
	played.won = SaveFile.take_bool(data, "won")
	played.leader = SaveFile.take_int(data, "leader")
	return played
