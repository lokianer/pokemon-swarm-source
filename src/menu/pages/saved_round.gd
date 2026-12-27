class_name SavedRound
extends RefCounted
## What the menus say about the round that waits to go on, see Profile.run.


static func leader(profile: Profile) -> SpeciesRecord:
	return SpeciesBook.record(clampi(_number(profile, "species"), 1, SpeciesBook.count()) if profile.has_run() else GoalPosters.partner(profile))


static func light(profile: Profile) -> PokeType.Kind:
	return leader(profile).types[0]


static func look(profile: Profile) -> EntryLook:
	return EntryLook.make(Say.text("FORTSETZEN"), Lettering.LARGE, [Say.text("%s, Level %d") % [leader(profile).title, _number(profile, "level")]], light(profile), _picture(profile))


static func poster(profile: Profile) -> Poster:
	var show: Poster = Poster.make(light(profile), Say.text("GESPEICHERTE RUNDE"), RoundResult.time_text(_number(profile, "clock")), [], _picture(profile))
	var result: RoundResult = RoundMemory.result_from(_table(profile, "result"))
	var arena: ArenaTable.Arena = ArenaTable.find(result.arenas[-1]) if not result.arenas.is_empty() else null
	show.lines = [Say.text("%s, Level %d") % [leader(profile).title, _number(profile, "level")], Say.text("%s besiegt") % LocalText.count(result.defeated)]
	if arena:
		show.lines.append(Say.text("Etappe %d: %s") % [result.arenas.size(), arena.title])
	show.flock = Flock.of(show.kind, profile)
	return show


static func _picture(profile: Profile) -> Texture2D:
	return HeroBook.picture(leader(profile).number, _table(profile, "setup").get("shiny") == true)


static func _table(profile: Profile, key: String) -> Dictionary:
	var value: Variant = profile.run.get(key)
	return value if value is Dictionary else {}


static func _number(profile: Profile, key: String) -> int:
	var value: Variant = profile.run.get(key)
	return int(value as float) if RoundMemory.is_number(value) else 0
