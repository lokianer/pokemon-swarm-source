extends TestCase
## The ways a boss fights. Everything is announced on the ground, and whoever walks away in time is not hit.

const _TICK: float = 1.0 / 60.0
## Relaxo, Tauros, Bisaflor, Gengar, and for what everybody can do Glurak, Mewtu, Geowaz.
const _WHO: Dictionary[BossMove.Kind, int] = {BossMove.Kind.STOMP: 143, BossMove.Kind.RAM: 128, BossMove.Kind.THROW: 3, BossMove.Kind.LEAP: 94,
		BossMove.Kind.FAN: 6, BossMove.Kind.NOVA: 150, BossMove.Kind.QUAKE: 76,
		BossMove.Kind.DASH: 59, BossMove.Kind.HOPS: 106, BossMove.Kind.CIRCLE: 20, BossMove.Kind.VOLLEY: 9, BossMove.Kind.TRAIL: 110,
		BossMove.Kind.WAVE: 130, BossMove.Kind.HUNT: 49, BossMove.Kind.STRIPES: 26, BossMove.Kind.SHELTER: 68, BossMove.Kind.SWEEP: 149, BossMove.Kind.PULL: 18}
## What it can do best.
const _BEST: Array[BossMove.Kind] = [BossMove.Kind.STOMP, BossMove.Kind.RAM, BossMove.Kind.THROW, BossMove.Kind.LEAP]

const _GRID: int = 16 # pixels between two places that are looked at
const _AROUND: int = 15

var _screen: SubViewport
var _field: Battlefield


func test_every_kind_fights_in_one_of_four_ways() -> void:
	var count: Dictionary[BossMove.Kind, int] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		var kind: BossMove.Kind = BossMove.kind_for(SpeciesBook.record(number))
		count[kind] = count.get(kind, 0) + 1
	equal(count.size(), 4, "all four are there")
	for kind: BossMove.Kind in count:
		check(count[kind] >= 100, "%s: %d" % [BossMove.Kind.keys()[kind], count[kind]])
	for kind: BossMove.Kind in _BEST:
		equal(BossMove.kind_for(SpeciesBook.record(_WHO[kind])), kind, SpeciesBook.record(_WHO[kind]).title)


func test_who_stands_still_is_hit() -> void:
	for kind: BossMove.Kind in _WHO:
		_begin(_WHO[kind])
		_field.swarm.boss.learn([kind] as Array[BossMove.Kind])
		var hits: int = _fight(3, false)
		check(hits >= 3, "%s hits %d of 3 times" % [BossMove.Kind.keys()[kind], hits])
		_end()


## Everybody can get away by walking, even the slowest leader.
func test_who_walks_away_is_not_hit() -> void:
	for kind: BossMove.Kind in _WHO:
		_begin(_WHO[kind])
		_field.swarm.boss.learn([kind] as Array[BossMove.Kind])
		equal(_fight(6, true), 0, "%s hits" % BossMove.Kind.keys()[kind])
		_end()


## The ground shows it for at least 0.7 seconds before it hurts.
func test_everything_is_announced() -> void:
	for kind: BossMove.Kind in _WHO:
		_begin(_WHO[kind])
		_field.swarm.boss.learn([kind] as Array[BossMove.Kind])
		var boss: Boss = _field.swarm.boss
		var shown: float = 0.0
		var shortest: float = INF
		var was_hit: bool = false
		for i: int in 60 * 14:
			_step(Vector2.ZERO)
			var here: Vector2 = _field.player.position
			if boss.hits(here):
				shortest = minf(shortest, INF if was_hit else shown)
			if boss.threatens(here):
				shown += _TICK
			else:
				shown = 0.0
			was_hit = boss.hits(here)
		check(shortest >= 0.7 and shortest < INF, "%s: %.2f s before" % [BossMove.Kind.keys()[kind], shortest])
		_end()


## Nothing hurts at a place that the ground has not shown long enough, wherever that is. A ram ends at walls.
func test_it_only_hurts_where_it_was_announced() -> void:
	for kind: BossMove.Kind in _WHO:
		for arena: StringName in [&"village_green", &"rock_cave"]:
			_begin(_WHO[kind], arena)
			_field.swarm.boss.learn([kind] as Array[BossMove.Kind])
			var boss: Boss = _field.swarm.boss
			var shown: Dictionary[Vector2i, float] = {}
			var shortest: float = INF
			var here: Vector2i = Vector2i.ZERO
			for i: int in 60 * 11:
				if boss.mood == Boss.Mood.WALK or here == Vector2i.ZERO:
					here = Vector2i(_field.player.position / _GRID)
					shown.clear()
				_step(Vector2.ZERO)
				if not boss.is_busy() or i % 3 != 0:
					continue
				for x: int in range(-_AROUND, _AROUND + 1):
					for y: int in range(-_AROUND, _AROUND + 1):
						var cell: Vector2i = here + Vector2i(x, y)
						var point: Vector2 = cell * _GRID
						if boss.hits(point):
							shortest = minf(shortest, shown.get(cell, 0.0))
						elif boss.threatens(point):
							shown[cell] = shown.get(cell, 0.0) + _TICK * 3.0
			check(shortest >= 0.7 and shortest < INF, "%s in %s: %.2f s before" % [BossMove.Kind.keys()[kind], arena, shortest])
			_end()


## Six different ones from the beginning, never the same twice in a row, and a seventh one when it gets serious.
func test_a_boss_knows_several_attacks() -> void:
	var sets: Dictionary[Array, bool] = {}
	for number: int in range(1, SpeciesBook.count() + 1):
		var kinds: Array[BossMove.Kind] = BossMove.kinds_for(SpeciesBook.record(number))
		sets[kinds] = true
		check(kinds.size() == 7 and kinds[0] == BossMove.kind_for(SpeciesBook.record(number)), SpeciesBook.record(number).title)
		for i: int in 7:
			check(kinds.find(kinds[i]) == i, "%s knows each one once" % SpeciesBook.record(number).title)
	check(sets.size() >= 60, "%d ways to fight" % sets.size())
	for is_serious: bool in [false, true]:
		_begin(143)
		var boss: Boss = _field.swarm.boss
		if is_serious:
			boss.hp = roundi(boss.max_hp * 0.4)
		var seen: Dictionary[BossMove, bool] = {}
		var last: BossMove = null
		var before: Boss.Mood = boss.mood
		for i: int in 60 * 220:
			_step(Vector2.ZERO)
			if boss.mood == Boss.Mood.WARN and before != Boss.Mood.WARN:
				check(boss.move != last, "not the same again")
				last = boss.move
				seen[last] = true
			before = boss.mood
		equal(seen.size(), 8 if is_serious else 7, "with the blast, serious: %s" % is_serious)
		equal(boss.is_angry, is_serious, "angry")
		_end()


## Between two attacks it goes around the leader, and the later attacks it does on its way.
func test_it_never_stands_around() -> void:
	for kind: BossMove.Kind in [BossMove.Kind.THROW, BossMove.Kind.DASH, BossMove.Kind.HOPS, BossMove.Kind.CIRCLE, BossMove.Kind.VOLLEY, BossMove.Kind.TRAIL,
			BossMove.Kind.WAVE, BossMove.Kind.HUNT, BossMove.Kind.STRIPES, BossMove.Kind.SHELTER] as Array[BossMove.Kind]:
		_begin(_WHO[kind])
		var boss: Boss = _field.swarm.boss
		boss.learn([kind] as Array[BossMove.Kind])
		var walked: Dictionary[Boss.Mood, float] = {Boss.Mood.WALK: 0.0, Boss.Mood.ACT: 0.0}
		for i: int in 60 * 20:
			var before: Vector2 = boss.position
			_step(Vector2.ZERO)
			if kind == BossMove.Kind.SHELTER and boss.mood == Boss.Mood.WARN: # it has to be there before it bursts
				walked[Boss.Mood.ACT] += boss.position.distance_to(before)
			walked[boss.mood] = walked.get(boss.mood, 0.0) + boss.position.distance_to(before)
		for mood: Boss.Mood in [Boss.Mood.WALK, Boss.Mood.ACT] as Array[Boss.Mood]:
			check(walked[mood] > 60.0, "%s: %.0f pixels in mood %d" % [BossMove.Kind.keys()[kind], walked[mood], mood])
		_end()


## The lane of a ram does not go on behind a wall, and the boss does not leave it.
func test_a_ram_ends_at_a_wall() -> void:
	_begin(_WHO[BossMove.Kind.RAM], &"rock_cave")
	_field.swarm.boss.learn([BossMove.Kind.RAM] as Array[BossMove.Kind])
	var boss: Boss = _field.swarm.boss
	var from: Vector2 = _before_a_wall(_field.player.position)
	boss.position = from
	_field.player.position = from + Vector2.RIGHT * 48.0
	boss._time = 0.0
	_step(Vector2.ZERO)
	equal(boss.mood, Boss.Mood.WARN, "it warns")
	check(boss.threatens(from + Vector2.RIGHT * 40.0), "in front of the wall")
	check(not boss.threatens(from + Vector2.RIGHT * 150.0), "behind the wall")
	var side: float = 0.0
	for i: int in 60 * 3:
		_step(Vector2.ZERO)
		if boss.mood == Boss.Mood.ACT:
			side = maxf(side, absf(boss.position.y - from.y))
		elif boss.mood == Boss.Mood.WALK:
			break
	check(side < 2.0, "%.1f pixels beside the lane" % side)
	check(boss.position.x > from.x + 30.0, "it has run")
	_end()


## Whoever circles around it at a distance used to be left alone for the whole fight.
func test_nobody_keeps_it_waiting_from_afar() -> void:
	for far: float in [90.0, 140.0]:
		_begin(143)
		var boss: Boss = _field.swarm.boss
		var pause: float = 0.0
		var longest: float = 0.0
		for i: int in 60 * 30:
			var gap: Vector2 = _field.player.position - boss.position
			var way: Vector2 = gap.normalized()
			_step((way.orthogonal() + way * clampf((far - gap.length()) * 0.1, -1.0, 1.0)).normalized())
			pause = 0.0 if boss.mood != Boss.Mood.WALK or not boss.is_met else pause + _TICK
			longest = maxf(longest, pause)
		check(longest < 10.0, "%.1f s without an attack at %.0f pixels" % [longest, far])
		_end()


## It runs with its head in front, also when the leader is behind it by now.
func test_it_looks_where_it_runs() -> void:
	_begin(_WHO[BossMove.Kind.RAM])
	_field.swarm.boss.learn([BossMove.Kind.RAM] as Array[BossMove.Kind])
	var boss: Boss = _field.swarm.boss
	var worst: float = 1.0
	var far: float = 0.0
	for i: int in 60 * 12:
		var from: Vector2 = boss.position
		_step(Vector2.ZERO)
		if boss.mood == Boss.Mood.ACT and boss.position.distance_to(from) > 3.0:
			far += boss.position.distance_to(from)
			worst = minf(worst, boss.facing.dot((boss.position - from).normalized()))
	check(far > 100.0, "%.0f pixels" % far)
	check(worst > 0.95, "looks away: %.2f" % worst)
	_end()


func test_what_is_heavy_shakes_the_ground() -> void:
	for kind: BossMove.Kind in _WHO:
		_begin(_WHO[kind])
		_field.swarm.boss.learn([kind] as Array[BossMove.Kind])
		var shakes: Array[float] = []
		_field.swarm.boss.shook.connect(shakes.append)
		_fight(1, true)
		equal(shakes.size(), 1 if kind in [BossMove.Kind.STOMP, BossMove.Kind.CIRCLE, BossMove.Kind.SHELTER, BossMove.Kind.PULL] else 3 if kind == BossMove.Kind.NOVA else 0, BossMove.Kind.keys()[kind] as String)
		_end()


## Everything holds its breath when a legend comes into sight.
func test_a_legend_makes_an_entrance() -> void:
	_begin(144, &"village_green", true)
	var boss: Boss = _field.swarm.boss
	var news: Array[String] = []
	_field.message.connect(news.append)
	var still: float = 0.0
	var closest: float = INF # to the middle of the screen
	for i: int in 60 * 12:
		var before: float = _field.clock
		var from: Vector2 = boss.position
		_step(Vector2.ZERO)
		if _field.clock == before and boss.position == from:
			still += _TICK
			closest = minf(closest, boss.middle().distance_to(_field.view().get_center()))
		elif still > 0.0:
			break
		else:
			check(not boss.is_busy(), "it does not attack before everybody has seen it")
	check(closest < 4.0, "everybody looks at it: %.0f pixels away" % closest)
	near(_field.view().get_center().distance_to(_field.player.position), 0.0, "and then at the leader again", 3.0)
	near(still, _field.round_data.legend_pause, "seconds", 0.05)
	equal(news, ["Legendär: Arktos!"] as Array[String], "news")
	for i: int in 60 * 6:
		var before: float = _field.clock
		_step(Vector2.ZERO)
		if _field.state == Battlefield.State.RUNNING and _field.clock == before:
			check(false, "only once")
			break
	_end()


func test_after_three_attacks_it_has_to_rest() -> void:
	for kind: BossMove.Kind in _WHO:
		_begin(_WHO[kind])
		_field.swarm.boss.learn([kind] as Array[BossMove.Kind])
		var boss: Boss = _field.swarm.boss
		var tired: Array[String] = []
		boss.got_tired.connect(tired.append)
		var warnings: int = 0
		var before: Boss.Mood = boss.mood
		for i: int in 60 * 40:
			_step(Vector2.ZERO)
			if boss.mood == Boss.Mood.WARN and before != Boss.Mood.WARN:
				warnings += 1
			before = boss.mood
			if boss.mood == Boss.Mood.TIRED:
				break
		equal(warnings, 3, "%s: attacks until then" % BossMove.Kind.keys()[kind])
		equal(tired.size(), 1, "everybody hears of it")
		check(boss.softness() > 1.3, "now it is easy to hurt")
		_end()


## Nobody is hurt by touching a boss that is up in the air, and it comes down where it said it would.
func test_a_leap_goes_over_everybody() -> void:
	_begin(_WHO[BossMove.Kind.LEAP])
	_field.swarm.boss.learn([BossMove.Kind.LEAP] as Array[BossMove.Kind])
	var boss: Boss = _field.swarm.boss
	var from: Vector2 = Vector2.ZERO
	for i: int in 60 * 10:
		_step(Vector2.ZERO)
		if boss.is_away():
			from = _field.player.position
			break
	check(boss.is_away(), "it is in the air")
	for i: int in 30:
		_step(Vector2.RIGHT)
	while boss.is_away():
		_step(Vector2.RIGHT)
	check(boss.position.distance_to(from) < 12.0, "%.0f pixels beside" % boss.position.distance_to(from))
	_end()


## Somebody who walks so that the boss is between them and the ball makes it hit itself.
func test_a_ball_can_be_led_into_the_boss() -> void:
	_begin(_WHO[BossMove.Kind.HUNT])
	var boss: Boss = _field.swarm.boss
	boss.learn([BossMove.Kind.HUNT] as Array[BossMove.Kind])
	var news: Array[String] = []
	boss.got_tired.connect(news.append)
	var thrown: int = 0
	var knocked: int = 0
	var before: Boss.Mood = boss.mood
	for i: int in 60 * 90:
		var way: Vector2 = Vector2.ZERO
		if boss.is_busy():
			var behind: Vector2 = boss.position + (boss.move as HuntMove)._ball.direction_to(boss.position) * 50.0
			way = (behind - _field.player.position).limit_length(1.0)
		_step(way)
		thrown += 1 if boss.mood == Boss.Mood.WARN and before != Boss.Mood.WARN else 0
		if boss.mood == Boss.Mood.TIRED and before == Boss.Mood.ACT and boss.time_left() > BossRules.values().tired_time:
			knocked += 1
			check(news.back().contains("Eigentor"), "everybody reads it")
			check(not boss.move.backfired, "only once")
		before = boss.mood
	check(knocked >= 1, "%d of %d balls" % [knocked, thrown])
	print("balls led into the boss: %d of %d" % [knocked, thrown])
	_end()


## Whoever stands still is drawn along, and walking is faster.
func test_a_pull_draws_the_leader_along() -> void:
	for walks: bool in [false, true]:
		_begin(_WHO[BossMove.Kind.PULL])
		var boss: Boss = _field.swarm.boss
		boss.learn([BossMove.Kind.PULL] as Array[BossMove.Kind])
		while boss.mood != Boss.Mood.WARN:
			_step(Vector2.ZERO)
		var before: float = _field.player.position.distance_to(boss.position)
		for i: int in 60:
			_step((_field.player.position - boss.position).normalized() if walks else Vector2.ZERO)
		var gone: float = _field.player.position.distance_to(boss.position) - before
		check(gone > 15.0 if walks else gone < -15.0, "walks: %s, %.0f pixels" % [walks, gone])
		_end()


## There is always a place that stays whole, and it is close enough for the slowest one.
func test_a_shelter_can_be_reached() -> void:
	for arena: StringName in [&"village_green", &"rock_cave"]:
		_begin(_WHO[BossMove.Kind.SHELTER], arena)
		var boss: Boss = _field.swarm.boss
		boss.learn([BossMove.Kind.SHELTER] as Array[BossMove.Kind])
		var count: int = 0
		var before: Boss.Mood = boss.mood
		for i: int in 60 * 40:
			_step(Vector2.ZERO)
			if boss.mood == Boss.Mood.WARN and before != Boss.Mood.WARN:
				var shelters: PackedVector2Array = (boss.move as ShelterMove)._shelters
				count += 1
				check(not shelters.is_empty(), "one is there")
				check(boss.threatens(_field.player.position), "not where the leader stands")
				for at: Vector2 in shelters:
					check(not boss.threatens(at) and not _field.world.is_blocked(at, WorldGenerator.SOLID | WorldGenerator.WET), "safe and free")
			before = boss.mood
		check(count >= 3, "%d times" % count)
		_end()


## In the last third two attacks in a row are different: one on the spot and one on its way.
func test_it_combines_in_the_last_third() -> void:
	_begin(143)
	var boss: Boss = _field.swarm.boss
	boss.hp = roundi(boss.max_hp * 0.2)
	var twice: int = 0
	var mixed: int = 0
	var before: Boss.Mood = boss.mood
	var last: BossMove = null
	for i: int in 60 * 120:
		_step(Vector2.ZERO)
		if boss.mood == Boss.Mood.WARN and before != Boss.Mood.WARN:
			if before == Boss.Mood.ACT:
				twice += 1
				mixed += 1 if boss.move.is_moving() != last.is_moving() else 0
			last = boss.move
		before = boss.mood
	check(twice >= 4, "%d times without a break" % twice)
	check(mixed >= twice * 0.8, "%d of %d are mixed" % [mixed, twice])
	_end()


## Half of its health is gone: it roars once, throws the leader back, warns shorter and sometimes attacks twice.
func test_it_gets_angry() -> void:
	_begin(143)
	var boss: Boss = _field.swarm.boss
	var roars: Array[bool] = []
	boss.roared.connect(func() -> void: roars.append(true))
	boss.position = _field.player.position + Vector2(40, 0)
	boss.hp = roundi(boss.max_hp * 0.45)
	var from: Vector2 = _field.player.position
	for i: int in 40:
		_step(Vector2.ZERO)
	check(from.x - _field.player.position.x > 40.0, "%.0f pixels back" % (from.x - _field.player.position.x))
	var twice: int = 0
	var before: Boss.Mood = boss.mood
	for i: int in 60 * 90:
		_step(Vector2.ZERO)
		if boss.mood == Boss.Mood.WARN and before == Boss.Mood.ACT:
			twice += 1
		before = boss.mood
	equal(roars.size(), 1, "only once")
	check(twice >= 2, "%d times without a break" % twice)
	near(boss.moves[0].haste, BossRules.values().angry_share, "it warns shorter")
	_end()


## Enough damage breaks off the blast, too little does not, and then it hurts more than anything else.
func test_a_blast_can_be_broken_off() -> void:
	for is_strong: bool in [true, false]:
		_begin(143)
		var boss: Boss = _field.swarm.boss
		var news: Array[String] = []
		boss.got_tired.connect(news.append)
		for i: int in 60 * 60:
			_step(Vector2.ZERO)
			if boss.is_charging():
				break
		check(boss.is_charging() and boss.time_left() > 3.0, "it gathers strength for a long time")
		check(boss.threatens(boss.position + Vector2(120, 0)) and not boss.threatens(boss.position + Vector2(140, 0)), "far around it")
		boss.hp -= roundi(boss.max_hp * BossRules.values().blast_need * (1.1 if is_strong else 0.5))
		_step(Vector2.ZERO)
		if is_strong:
			equal(boss.mood, Boss.Mood.TIRED, "broken off")
			check(boss.time_left() > BossRules.values().tired_time, "it rests longer")
			equal(news.size(), 1, "everybody reads it")
		else:
			near(boss.broken(), 0.5, "half of it", 0.01)
			_field.player.position = boss.position + Vector2(100, 0)
			var was_hit: bool = false
			for i: int in 60 * 5:
				_step(Vector2.ZERO)
				was_hit = was_hit or boss.move == boss.blast and boss.hits(_field.player.position)
			check(was_hit, "it bursts")
			check(boss.blast.power > 1.5, "and hurts a lot")
		_end()


## The very first round stays as it was.
func test_the_first_boss_is_gentle() -> void:
	_begin(6)
	var boss: Boss = _field.swarm.boss
	boss.is_gentle = true
	boss.hp = roundi(boss.max_hp * 0.4)
	for i: int in 60 * 30:
		_step(Vector2.ZERO)
		check(not boss.is_angry and not boss.is_charging() and boss.move.haste == 1.0, "no phase, no blast, no hurry")
		if boss.is_angry:
			break
	equal(_field.traces.traces.size(), 0, "nothing on the ground")
	_end()


## Glurak, Gengar, Arktos and Zapdos leave something, Relaxo does not.
func test_some_types_leave_traces() -> void:
	for number: int in [6, 94, 144, 145, 143]:
		_begin(number)
		var boss: Boss = _field.swarm.boss
		var traces: BossTraces = _field.traces
		traces.leave([_field.player.position, _field.player.position + Vector2(50, 0)], boss)
		if number == 143:
			equal(traces.traces.size(), 0, "nothing")
			_end()
			continue
		equal(traces.traces.size(), 2, boss.species.title)
		boss.position += Vector2(2000, 0)
		var lost: Array[float] = []
		_field.player.lost.connect(lost.append)
		var first: float = -1.0
		for i: int in 60 * 3:
			_field.player.hp = _field.player.max_hp
			_field.player.position = traces.traces[0].at
			traces.step(_TICK)
			if first < 0.0 and not lost.is_empty():
				first = i * _TICK
		if number == 144:
			equal(lost.size(), 0, "ice does not hurt")
			check(_field.player.grip > 0.0, "it is slippery")
		else:
			check(first >= 0.65, "%s: %.2f seconds after it was there" % [boss.species.title, first])
			check(lost.size() >= 1 and lost.size() <= 4, "%d hits" % lost.size())
			check(traces.threatens(traces.traces[0].at), "bots see it")
		for i: int in 60 * 3:
			traces.step(_TICK)
		equal(traces.traces.size(), 0, "it goes")
		near(_field.player.grip, 0.0, "firm ground")
		_end()


## Lets it attack so many times and counts how often the leader is hit by it. Walks out of what is announced, or stands still.
func _fight(attacks: int, walks: bool) -> int:
	var boss: Boss = _field.swarm.boss
	var player: Player = _field.player
	var hits: int = 0
	var seen: int = 0
	var before: Boss.Mood = boss.mood
	for i: int in 60 * 60:
		var way: Vector2 = _way_out(boss, player.position) if walks else Vector2.ZERO
		_step(way)
		if boss.hits(player.position):
			hits += 1
			_wait_until_over(boss)
		if boss.mood != before and before == Boss.Mood.ACT:
			seen += 1
			if seen == attacks:
				break
		before = boss.mood
	equal(seen, attacks, "attacks")
	return hits


func _wait_until_over(boss: Boss) -> void:
	while boss.hits(_field.player.position):
		_step(Vector2.ZERO)


## The shortest way to a safe place, away from the boss itself as well.
func _way_out(boss: Boss, at: Vector2) -> Vector2:
	if not boss.threatens(at) and at.distance_to(boss.position) > 60.0:
		return Vector2.ZERO
	var best: Vector2 = Vector2.ZERO
	var best_score: float = -INF
	for i: int in 16:
		var way: Vector2 = Vector2.from_angle(TAU * i / 16.0)
		var score: float = 0.0
		for far: float in [12.0, 24.0, 40.0, 56.0, 72.0]:
			score += (-1.0 if boss.threatens(at + way * far) else 1.0) * (80.0 - far)
			score -= 60.0 if _field.world.is_blocked(at + way * far, WorldGenerator.SOLID | WorldGenerator.WET) else 0.0
			score += minf((at + way * far).distance_to(boss.position), 80.0) * 0.2
		if _field.world.free_way(at, way, 24.0, Swarm.HALF, WorldGenerator.SOLID | WorldGenerator.WET) < 20.0: # a corner that the points above have missed
			score -= 120.0
		if score > best_score:
			best_score = score
			best = way
	return best


## A place with 48 free pixels to the right and rock behind them.
func _before_a_wall(around: Vector2) -> Vector2:
	for ring: int in range(1, 24):
		for i: int in 32:
			var at: Vector2 = ((around + Vector2.from_angle(TAU * i / 32.0) * ring * 16.0) / 16.0).floor() * 16.0 + Vector2(8, 8)
			var blocked: Array[bool] = []
			for step: int in 5:
				blocked.append(_field.world.is_blocked(at + Vector2(16 * step, 0), WorldGenerator.SOLID | WorldGenerator.WET))
			if blocked == ([false, false, false, false, true] as Array[bool]):
				return at
	check(false, "no wall anywhere")
	return around


func _step(way: Vector2) -> void:
	_field.set_move(way)
	_field.player.hp = _field.player.max_hp
	_field._physics_process(_TICK)


## Alone with the boss, who does not lose any health.
func _begin(number: int, arena: StringName = &"village_green", is_legend: bool = false) -> void:
	_screen = SubViewport.new()
	_screen.size = ScreenPlan.FIELD
	tree.root.add_child(_screen)
	_field = (load("res://src/battlefield/battlefield.tscn") as PackedScene).instantiate()
	_screen.add_child(_field)
	_field.set_physics_process(false)
	var setup: RoundSetup = Setups.round_of(101, 143, arena) # Relaxo is slow
	setup.stage.boss = number
	setup.stage.boss_is_legend = is_legend
	_field.begin(setup)
	_field.round_data = _field.round_data.duplicate()
	_field.attacks.slots.clear()
	_field.swarm.most = 0
	_field.set_move(Vector2.RIGHT)
	_field.waves.time = 239.95
	for i: int in 12:
		_field._physics_process(_TICK)
	_field.swarm.most = 0


func _end() -> void:
	tree.root.remove_child(_screen)
	_screen.free()
