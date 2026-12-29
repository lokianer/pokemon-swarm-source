extends TestCase
## The clock of the waves: how many enemies come when, over any number of stages.

const _TICK: float = 1.0 / 60.0

var _data: RoundData = load("res://data/round.tres")


func _director(luck: int = 1) -> WaveDirector:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = luck
	return WaveDirector.new(_data, rng)


## Enemies that come in so many seconds while enough others are there.
func _count(waves: WaveDirector, seconds: float) -> int:
	var sum: int = 0
	for i: int in roundi(seconds / _TICK):
		for order: WaveDirector.Order in waves.step(_TICK, 999):
			if not (order.ring or order.rush):
				sum += order.count
	return sum


func test_flood_and_ebb() -> void:
	var waves: WaveDirector = _director()
	check(waves.is_flood(), "a wave begins with the flood")
	var flood: int = _count(waves, 28.1)
	check(not waves.is_flood(), "then comes the ebb")
	var ebb: int = _count(waves, 12.0)
	near(flood, 28.0 * 2.17 * 0.75 * 1.32, "flood of the first wave", 4.0)
	near(ebb, 12.0 * 2.4 * 0.75 * 0.25, "ebb of the first wave", 3.0)
	equal(waves.wave(), 1, "the second wave")


func test_more_and_more_come() -> void:
	var waves: WaveDirector = _director()
	var counts: Array[int] = []
	for i: int in 6:
		counts.append(_count(waves, 40.0))
	check(counts[5] > counts[0] * 3, "the sixth wave has far more than the first: %s" % [counts])
	check(counts[3] > counts[1], "and the fourth more than the second: %s" % [counts])


func test_rings_close_in() -> void:
	var waves: WaveDirector = _director()
	var rings: Dictionary[int, int] = {}
	for i: int in 240 * 60:
		for order: WaveDirector.Order in waves.step(_TICK, 999):
			if order.ring:
				check(not rings.has(waves.wave()), "one ring in a wave")
				rings[waves.wave()] = order.count
	equal(rings, {0: 6, 2: 12, 5: 16} as Dictionary[int, int], "rings by wave")


func test_a_rush_breaks_out_once() -> void:
	var seen: Dictionary[int, bool] = {}
	for luck: int in 30:
		var waves: WaveDirector = _director(luck)
		var rushes: int = 0
		for i: int in 240 * 60:
			for order: WaveDirector.Order in waves.step(_TICK, 999):
				if order.rush:
					rushes += 1
					seen[waves.wave()] = true
					check(_data.waves[waves.wave()].can_rush and waves.is_flood(), "in wave %d" % waves.wave())
					check(order.count >= 10, "a rush of %d" % order.count)
		equal(rushes, 1, "rushes in the first stage")
	check(seen.size() == 3, "not always in the same wave: %s" % [seen.keys()])


func test_the_clock_stands_still_at_the_boss() -> void:
	var waves: WaveDirector = _director()
	near(waves.until_boss(), 240.0, "seconds until the boss")
	_count(waves, 239.0)
	check(not waves.is_boss_time(), "one second to go")
	near(waves.until_boss(), 1.0, "seconds until the boss", 0.1)
	_count(waves, 1.1)
	check(waves.is_boss_time(), "the boss is due")
	near(waves.minutes(), 4.0, "minutes")
	var company: int = _count(waves, 20.0)
	near(waves.minutes(), 4.0, "the clock stands still")
	near(company, 20.0 * 5.0 * 0.35, "a third of the enemies still comes", 5.0)


func test_the_next_stage_goes_on_where_the_last_one_ended() -> void:
	var waves: WaveDirector = _director()
	_count(waves, 250.0)
	waves.begin_stage(1)
	near(waves.minutes(), 4.0, "minutes")
	equal(waves.wave(), 0, "wave")
	check(not waves.is_boss_time(), "no boss yet")
	near(_count(waves, 28.0), 28.0 * 5.17 * 0.75 * 1.32, "flood of the first wave of the second stage", 8.0)
	waves.begin_stage(6)
	near(waves.minutes(), 24.0, "minutes of the seventh stage: there is no last one")


func test_the_field_is_never_quite_empty() -> void:
	var waves: WaveDirector = _director()
	_count(waves, 30.0)
	var came: int = 0
	for order: WaveDirector.Order in waves.step(_TICK, 0):
		came += order.count
	check(came >= 5, "in the ebb %d come at once if nobody is there" % came)
	came = 0
	for order: WaveDirector.Order in waves.step(_TICK, 60):
		came += order.count
	check(came <= 1, "but not if there are enough")


func test_the_same_luck_gives_the_same_waves() -> void:
	var orders: Array[String] = ["", ""]
	for turn: int in 2:
		var waves: WaveDirector = _director(9)
		for i: int in 60 * 60:
			for order: WaveDirector.Order in waves.step(_TICK, 50):
				orders[turn] += "%d:%d%s " % [i, order.count, order.rush]
	equal(orders[0], orders[1], "orders")


## The table of the design, section 3.
func test_formulas() -> void:
	near(_data.enemies_per_second(4.0), 5.0, "enemies per second after four minutes")
	near(_data.ring_at(4.0), 17.8, "ring after four minutes")
	equal(_data.wild_level_at(0.0, 1), 3, "wild level at the start")
	equal(_data.wild_level_at(12.0, 1), 63, "wild level after twelve minutes")
	equal(_data.wild_level_at(4.0, 3), 25, "a little more with the third generation")
	near(_data.toughness_at(_data.health_doubles), 2.0, "health doubles in this time")
	near(_data.touch_at(4.0), 0.062, "share of the health for a touch")
	near(_data.touch_at(0.0), 0.02, "the very first ones hardly hurt")
	near(_data.touch_at(0.5), 0.03605, "half a minute later")
	near(_data.touch_at(1.0), 0.053, "from here on in full")
	near(_data.boss_health_at(0), 1200.0, "first boss")
	near(_data.boss_health_at(2), 4800.0, "third boss")
	near(_data.boss_health_at(3), 4800.0 * _data.toughness_at(4.0), "the fourth boss grows like everybody", 1.0)
	equal([_data.points_for(5), _data.points_for(16), _data.points_for(41), _data.points_for(96)], [3, 13, 107, 665], "points for a level")


func test_cards_by_level() -> void:
	var levels: Array[int] = []
	for level: int in range(6, 97):
		if _data.gives_card(level):
			levels.append(level)
	equal(levels.slice(0, 11), [6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32], "levels with a card")
	equal(levels.filter(func(level: int) -> bool: return level <= 41).size(), 13, "cards in the first stage")
	equal(levels.size(), 27, "cards in three stages")


func test_level_up() -> void:
	var progress: Progress = Progress.new(_data)
	equal([progress.level, progress.needed()], [5, 3], "start")
	progress.add(2)
	check(not progress.rise(), "two points are not enough")
	progress.add(1)
	check(progress.rise(), "three points are enough")
	equal([progress.level, progress.points], [6, 0], "points are used up")
	progress.add(progress.needed() + _data.points_for(7) + 2)
	check(progress.rise() and progress.rise() and not progress.rise(), "a big gain gives two levels, not three")
	equal([progress.level, progress.points], [8, 2], "the rest is kept")


func test_levels_beyond_the_highest_one() -> void:
	var progress: Progress = Progress.new(_data)
	progress.add(1000000)
	while progress.rise():
		pass
	equal(progress.level, 100, "its strength stays that of the highest level")
	check(progress.beyond > 100 and progress.shown() == 100 + progress.beyond, "but it goes on: %d" % progress.shown())
	var before: int = progress.beyond
	progress.points = progress.needed() + 3
	check(progress.rise(), "a full bar still counts")
	equal([progress.level, progress.beyond, progress.points], [100, before + 1, 3], "one more")
	check(progress.needed() > _data.points_for(100), "each costs a little more")
