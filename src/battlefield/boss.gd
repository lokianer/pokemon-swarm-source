class_name Boss
extends Enemy
## Walks up, shows where it is going to strike and strikes. After every third time it is tired and easy to hurt.
## It never stands around: between two attacks it circles around the leader, and many attacks it does on its way.
## It knows several attacks, each of them is a BossMove. Below half of its health it gets angry: it has one more, warns shorter and sometimes
## attacks twice, in the last third nearly always and then in two different ways. Once in each half it gathers strength for a blast that enough damage breaks off.

## The text says what has happened to it.
signal got_tired(text: String)
## Something heavy has landed.
signal shook(pixels: float)
## It gathers strength, or something else that everybody should read.
signal told(text: String)
## Half of its health is gone, and it lets everybody hear that.
signal roared
## An attack is over and has struck at these places.
signal struck(places: PackedVector2Array)

const _SIMPLE: int = 3 # attacks

enum Mood { WALK, WARN, ACT, TIRED, ROAR }

var mood: Mood = Mood.WALK
var move: BossMove
## What it can do. The first one is what it does best, the last one comes only when it gets serious.
var moves: Array[BossMove] = []
## Where the leader is.
var goal: Vector2 = Vector2.ZERO
## Everybody has seen it. Before that it does not attack.
var is_met: bool = true
## The dice of the round, and the ground it walks on.
var rng: RandomNumberGenerator
var world: World

var is_angry: bool = false
## In the very first round it warns as long as it can, leaves nothing behind and never gets angry.
var is_gentle: bool = false
var blast: BlastMove

var _rules: BossRules = BossRules.values()
var _time: float = 0.0
var _attacks: int = 0
var _enough: int = 0 # health at which it flees
var _serious: int = 0 # health from which on it uses everything
var _whole: int = 1 # health of this fight
var _blasts: int = 0 # that are still to come in this half
var _hp_before: int = 0 # when it began to gather strength
var _side: float = 1.0 # of two ways around the leader
var _is_second: bool = false # of two attacks without a break
var _ground: Node2D
var _air: Node2D

func _init() -> void:
	_shadow_fits = 17.0


func _ready() -> void:
	_ground = _canvas(-1)
	_ground.draw.connect(_paint_ground)
	_air = _canvas(6)
	_air.draw.connect(_paint_air)


func appear(kind: SpeciesData, at: Vector2, order: WaveDirector.Order) -> void:
	super(kind, at, order)
	learn(BossMove.kinds_for(species.record()))
	blast = BlastMove.new(self)
	is_angry = false
	is_gentle = false
	_attacks = 0
	_blasts = 1
	_whole = max_hp
	_serious = roundi(max_hp * 0.5)
	_time = _rules.walk_time
	_side = 1.0


## From now on it knows only these, without the blast.
func learn(kinds: Array[BossMove.Kind]) -> void:
	_blasts = 0
	moves.assign(kinds.map(func(kind: BossMove.Kind) -> BossMove: return BossMove.make(kind, self)))
	move = moves[0]


## Never the same twice in a row. The blast is the last one before it has to rest.
func _choose_move(as_second: bool = false, distance: float = 0.0) -> void:
	if _blasts > 0 and not is_gentle and _attacks % _rules.tired_after == _rules.tired_after - 1:
		_blasts -= 1
		move = blast
		return
	var others: Array[BossMove] = _usable().filter(func(one: BossMove) -> bool: return one != move)
	if as_second: # after one on the spot comes one on its way, and the other way round
		var others_fitting: Array[BossMove] = others.filter(func(one: BossMove) -> bool: return one.is_moving() != move.is_moving() and _reaches(one, distance))
		others = others if others_fitting.is_empty() else others_fitting
	if not others.is_empty():
		move = others[rng.randi_range(0, others.size() - 1)]


## The very first boss only knows the simple ones, and the last one comes when it gets serious.
func _usable() -> Array[BossMove]:
	return moves.slice(0, _SIMPLE if is_gentle else moves.size() if hp <= _serious else maxi(1, moves.size() - 1))


## It has little left.
func _is_desperate() -> bool:
	return is_angry and hp - _enough <= _whole * _rules.last_share


func _reaches(one: BossMove, distance: float) -> bool:
	return distance < one.reach() and one.is_open()


## Takes another attack that gets as far as the leader. False if it has none.
func _choose_reaching(distance: float) -> bool:
	var others: Array[BossMove] = _usable().filter(func(one: BossMove) -> bool: return _reaches(one, distance))
	if others.is_empty():
		return false
	if move == blast: # it comes later
		_blasts += 1
	move = others[rng.randi_range(0, others.size() - 1)]
	return true


func steer(way: Vector2, distance: float, delta: float) -> Vector2:
	var speed: Vector2 = Vector2.ZERO
	_time -= delta
	match mood:
		Mood.WALK:
			if hp <= _serious and is_met and not is_angry and not is_gentle:
				_roar()
			elif is_met and _time <= 0.0 and (_reaches(move, distance) or (_time < -_rules.patience and _choose_reaching(distance))):
				_warn()
			elif is_met and not is_gentle and _time > 0.0 and distance < _rules.circles_within: # it looks for an opening
				if free_way(way.rotated(_side * _rules.circles_by), 12.0) < 8.0:
					_side = -_side
				speed = way.rotated(_side * _rules.circles_by) * species.speed * _rules.circles_pace
			else: # nobody can keep it waiting by staying just out of reach
				speed = way * species.speed * (_rules.hurry if distance > _rules.far or (is_met and _time <= 0.0 and not is_gentle) else 1.0)
		Mood.WARN:
			move.step(delta / move.haste)
			speed = move.sway(delta)
			if move == blast and broken() >= 1.0:
				_break_off()
			elif _time <= 0.0:
				_attacks += 1
				_change(Mood.ACT, move.strike())
				_shake()
		Mood.ACT:
			move.step(delta)
			_shake()
			speed = move.speed(delta)
			if move.backfired:
				move.backfired = false
				_knock_out()
				return Vector2.ZERO
			if _time <= 0.0 and not is_gentle:
				struck.emit(move.places())
			if _time <= 0.0 and _attacks % _rules.tired_after == 0:
				_is_second = false
				_change(Mood.TIRED, _rules.tired_time)
				got_tired.emit(moves[0].tired_text() % species.title)
				_choose_move()
			elif _time <= 0.0:
				var is_last: bool = _is_desperate()
				_choose_move(is_last and not _is_second, distance)
				_is_second = is_angry and not _is_second and move != blast and _reaches(move, distance) and rng.randf() < (_rules.last_chance if is_last else _rules.twice_chance)
				if _is_second:
					_warn()
				else:
					_change(Mood.WALK, _rules.walk_time)
					_side = 1.0 if rng.randf() < 0.5 else -1.0
		Mood.TIRED:
			if _time <= 0.0:
				_change(Mood.WALK, _rules.walk_time * 0.6)
		Mood.ROAR:
			if _time <= 0.0:
				_change(Mood.WALK, _rules.walk_time * 0.4)
	_raise()
	_ground.queue_redraw()
	_air.queue_redraw()
	return speed


func _warn() -> void:
	move.haste = 1.0 if is_gentle else _rules.angry_share if is_angry else _rules.warning_share
	_change(Mood.WARN, move.begin() * move.haste)
	if move == blast:
		_hp_before = hp
		told.emit(Say.text("%s lädt auf!") % species.title)


func _roar() -> void:
	is_angry = true
	_attacks = 0
	_blasts = 1 if moves.size() > 1 else 0
	if move == blast:
		_choose_move()
	_change(Mood.ROAR, _rules.roar_time)
	told.emit(Say.text("%s wird wütend!") % species.title)
	roared.emit()


## The leader was strong enough.
func _break_off() -> void:
	_attacks = 0
	_change(Mood.TIRED, _rules.broken_time)
	got_tired.emit(Say.text("Unterbrochen! %s ist erschöpft.") % species.title)
	_choose_move()


## Its own attack has hit it.
func _knock_out() -> void:
	_attacks = 0
	_is_second = false
	_change(Mood.TIRED, _rules.broken_time)
	got_tired.emit(Say.text("Eigentor! %s ist benommen.") % species.title)
	_choose_move()


## Share of the damage that is needed to break off the blast, 0 to 1.
func broken() -> float:
	return clampf(float(_hp_before - hp) / maxf(1.0, _whole * _rules.blast_need), 0.0, 1.0)


func is_charging() -> bool:
	return mood == Mood.WARN and move == blast


## Seconds until it strikes, or until it does what comes next.
func time_left() -> float:
	return _time


## Looks where it attacks, not where the leader is.
func walk(way: Vector2) -> void:
	if is_busy():
		turn(move.looks())
		super(facing * maxf(way.length(), move.stamping()))
	else:
		super(way)
	_raise()


## Nothing holds a boss or slows it down, only the time goes by.
func pace(delta: float) -> float:
	super(delta)
	return 1.0


## How far it can go in this direction before something stops it.
func free_way(way: Vector2, most: float) -> float:
	return world.free_way(position, way, most, Swarm.HALF, species.blocked_by)


## Comes with a share of its full health. A legend is worth several fights: after one of them it flees.
func arrive_hurt(share: float, fights: int) -> void:
	hp = maxi(1, roundi(max_hp * share))
	_whole = roundi(float(max_hp) / fights)
	_enough = hp - roundi(float(max_hp) / fights)
	_serious = hp - roundi(float(max_hp) / fights * 0.5)


## Half of what it can stand in this fight is gone.
func is_half_beaten() -> bool:
	return hp <= _serious


## One fight has taken as much as it can stand.
func has_enough() -> bool:
	return _enough > 0 and hp <= _enough


func softness() -> float:
	return _rules.tired_softness if mood == Mood.TIRED else 1.0


func lightness() -> float:
	return 0.0


## It warns or attacks.
func is_busy() -> bool:
	return mood == Mood.WARN or mood == Mood.ACT


## Up in the air, where it hurts nobody and passes over everything.
func is_away() -> bool:
	return is_busy() and move.is_away()


## Whether the ground shows that it is going to hurt here.
func threatens(point: Vector2) -> bool:
	return is_busy() and move.threatens(point)


## Whether it hurts here in this moment.
func hits(point: Vector2) -> bool:
	return is_busy() and move.hits(point)


func _change(next: Mood, time: float) -> void:
	mood = next
	_time = time


func _shake() -> void:
	if move.tremor > 0.0:
		shook.emit(move.tremor)
		move.tremor = 0.0


## Up and down with its wings, and with its attack.
func _raise() -> void:
	var bob: float = _BOB * sin(_flapping * _WINGS) if species.height > 0.0 else 0.0
	var seen: float = move.alpha() if is_busy() else 1.0
	_picture.position.y = bob - species.height - (roundf(move.height()) if is_busy() else 0.0)
	_picture.self_modulate.a = _usual_color.a * seen
	_shadow.self_modulate.a = seen


## Paints in the coordinates of the battlefield, so that nothing on the ground walks along.
func _canvas(height: int) -> Node2D:
	var canvas: Node2D = Node2D.new()
	canvas.top_level = true
	canvas.z_index = height
	add_child(canvas)
	return canvas


func _paint_ground() -> void:
	if alive and is_busy():
		move.paint_ground(_ground)


func _paint_air() -> void:
	if alive and is_busy():
		move.paint_air(_air)
	elif alive and mood == Mood.TIRED:
		moves[0].paint_tired(_air, _rules.tired_time - _time)
