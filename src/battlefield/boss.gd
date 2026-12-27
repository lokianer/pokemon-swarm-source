class_name Boss
extends Enemy
## Walks up, shows where it is going to strike and strikes. After every third time it is tired and easy to hurt.
## It knows several attacks, each of them is a BossMove. Below half of its health it has one more.

## The text says what has happened to it.
signal got_tired(text: String)
## Something heavy has landed.
signal shook(pixels: float)

enum Mood { WALK, WARN, ACT, TIRED }

const _LOOK_AHEAD: float = 6.0 # pixels between two places where something could be in the way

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

var _rules: BossRules = BossRules.values()
var _time: float = 0.0
var _attacks: int = 0
var _enough: int = 0 # health at which it flees
var _serious: int = 0 # health from which on it uses everything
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
	_serious = roundi(max_hp * 0.5)
	_time = _rules.walk_time


func learn(kinds: Array[BossMove.Kind]) -> void:
	moves.assign(kinds.map(func(kind: BossMove.Kind) -> BossMove: return BossMove.make(kind, self)))
	move = moves[0]


## Never the same twice in a row.
func _choose_move() -> void:
	var count: int = moves.size() if hp <= _serious else maxi(1, moves.size() - 1)
	var others: Array[BossMove] = moves.slice(0, count).filter(func(one: BossMove) -> bool: return one != move)
	if not others.is_empty():
		move = others[rng.randi_range(0, others.size() - 1)]


func steer(way: Vector2, distance: float, delta: float) -> Vector2:
	var speed: Vector2 = Vector2.ZERO
	_time -= delta
	match mood:
		Mood.WALK:
			if is_met and _time <= 0.0 and distance < move.reach() and (_time < -_rules.patience or move.is_open()):
				_change(Mood.WARN, move.begin())
			else:
				speed = way * species.speed * (_rules.hurry if distance > _rules.far else 1.0)
		Mood.WARN:
			move.step(delta)
			if _time <= 0.0:
				_attacks += 1
				_change(Mood.ACT, move.strike())
				_shake()
		Mood.ACT:
			move.step(delta)
			_shake()
			speed = move.speed(delta)
			if _time <= 0.0 and _attacks % _rules.tired_after == 0:
				_change(Mood.TIRED, _rules.tired_time)
				got_tired.emit(moves[0].tired_text() % species.title)
				_choose_move()
			elif _time <= 0.0:
				_choose_move()
				_change(Mood.WALK, _rules.walk_time)
		Mood.TIRED:
			if _time <= 0.0:
				_change(Mood.WALK, _rules.walk_time * 0.6)
	_raise()
	_ground.queue_redraw()
	_air.queue_redraw()
	return speed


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
	var far: float = 0.0
	while far < most:
		var next: Vector2 = position + way * minf(far + _LOOK_AHEAD, most)
		if world.slide(position + way * far, next - position - way * far, Swarm.HALF, species.blocked_by).distance_squared_to(next) > 0.01:
			break
		far = minf(far + _LOOK_AHEAD, most)
	return far


## Comes with a share of its full health. A legend is worth several fights: after one of them it flees.
func arrive_hurt(share: float, fights: int) -> void:
	hp = maxi(1, roundi(max_hp * share))
	_enough = hp - roundi(float(max_hp) / fights)
	_serious = hp - roundi(float(max_hp) / fights * 0.5)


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
