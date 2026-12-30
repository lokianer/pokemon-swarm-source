extends TestCase
## The calendar in the arenas: which season a day has, where it can be seen, and the ghosts of Halloween.


func test_which_day_has_which_season() -> void:
	for pair: Array in [[20260101, Season.Kind.WINTER], [20260228, Season.Kind.WINTER], [20260301, Season.Kind.SPRING], [20260531, Season.Kind.SPRING], [20260601, Season.Kind.SUMMER],
			[20260831, Season.Kind.SUMMER], [20260901, Season.Kind.AUTUMN], [20261130, Season.Kind.AUTUMN], [20261201, Season.Kind.WINTER], [0, Season.Kind.NONE]]:
		equal(Season.of_day(pair[0] as int), pair[1], "day %d" % pair[0])
	equal([20261024, 20261025, 20261031, 20261101, 0].map(Season.is_halloween), [false, true, true, false, false], "a week of Halloween")


func test_where_it_can_be_seen() -> void:
	for id: StringName in [&"desert", &"volcano", &"snow_field", &"ice_cave", &"jungle", &"safari_meadow"]:
		check(not Season.reaches(ArenaBook.find(id)), "%s stays as it is" % id)
	for id: StringName in [&"village_green", &"bug_forest", &"country_road", &"night_forest"]:
		check(Season.reaches(ArenaBook.find(id)), "%s changes" % id)
		check(Season.air(Season.Kind.WINTER, ArenaBook.find(id)).title == "Schneefall", "snow falls on %s" % id)
		check(Season.air(Season.Kind.SUMMER, ArenaBook.find(id)) == null, "%s keeps its own air in summer" % id)
	for arena: ArenaData in ArenaBook.all():
		if arena.weather and arena.weather.kind != WeatherData.Kind.PLAIN:
			check(Season.air(Season.Kind.WINTER, arena) == null, "%s keeps its weather" % arena.id)


func test_halloween_brings_ghosts() -> void:
	var data: RoundData = load("res://data/round.tres")
	var arena: ArenaData = ArenaBook.find(&"village_green")
	for world: int in 20:
		var usual: ArenaSky = ArenaSky.over(arena, data, world, 0, 20261010)
		var haunted: ArenaSky = ArenaSky.over(arena, data, world, 0, 20261031)
		equal([haunted.is_night, haunted.weather], [usual.is_night, usual.weather], "the day changes nothing else")
		near(haunted.ghosts(data) - usual.ghosts(data), data.halloween_ghosts, "more of them, by day and by night")
		check("Halloween" in haunted.text() and not "Halloween" in usual.text(), "and it is told")


func test_a_round_keeps_its_day() -> void:
	var profile: Profile = Profiles.evenings()
	for setup: RoundSetup in [profile.setup_for(4, &"volcano"), profile.daily_setup(4)]:
		equal(setup.date, profile.today(), "the day it begins")
		var stage: StageSetup = RoundMemory.stage_from(JSON.parse_string(JSON.stringify(RoundMemory.of_stage(setup.stage))) as Dictionary)
		equal(RoundMemory.setup_from(JSON.parse_string(JSON.stringify(RoundMemory.of_setup(setup))) as Dictionary, stage).date, setup.date, "also after a break")


func test_the_ground_is_painted() -> void:
	var world: World = (load("res://src/world/world.tscn") as PackedScene).instantiate()
	tree.root.add_child(world)
	var data: RoundData = load("res://data/round.tres")
	for pair: Array in [[&"bug_forest", Season.Kind.WINTER], [&"desert", Season.Kind.NONE], [&"village_green", Season.Kind.NONE]]:
		var arena: ArenaData = ArenaBook.find(pair[0] as StringName)
		world.begin(3, arena, ArenaSky.over(arena, data, 3, 0, 20261224))
		equal(world._below.get_shader_parameter("season"), pair[1], "%s in winter" % arena.id)
	equal(world._below.get_shader_parameter("sheet"), (load(ArenaBook.find(&"village_green").tiles) as TileBook).sheets[3], "the village has a picture of its own for it")
	world.free()
