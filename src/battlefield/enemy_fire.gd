class_name EnemyFire
extends Node2D
## What wild Pokémon do beside walking: shots, throws, clouds and rushes. Only a few of all who could do it are gunners at the same time, the others
## walk up to the leader like everybody. Everything is shown before it hurts. Uses no dice, so a round stays the same round.

const _LOOK: float = 0.2 # seconds between two searches for gunners
const _LOST: float = 60.0 # pixels beyond the reach at which somebody is no gunner any more
const _SHOT_BODY: float = 4.0 # radius
const _HIGH: float = 46.0 # pixels a throw rises
const _AHEAD: float = 0.5 # seconds of its way that a shot threatens
const _BURST: float = 0.3 # seconds
const _FADE: float = 0.35
const _PUFFS: int = 7
const _SHADOWS: int = 2 # that a rush leaves behind


class Shot:
	extends RefCounted
	var kind: RangedBook.Kind
	var look: TypeLook
	var hit: DamageRules.Hit
	## A throw starts at `from` and lands at `at`, everything else is at `at`.
	var from: Vector2
	var at: Vector2
	var speed: Vector2 = Vector2.ZERO
	var time: float = 0.0


var shots: Array[Shot] = []
var gunners: Array[Enemy] = []

var _field: Battlefield
var _rules: RoundData
var _ground: Node2D
var _wait: float = 0.0
var _is_empty: bool = true


func _ready() -> void:
	_ground = Node2D.new()
	_ground.z_index = -1 - z_index # below all Pokémon
	_ground.draw.connect(_paint_ground)
	add_child(_ground)


func setup(field: Battlefield) -> void:
	_field = field
	_rules = field.round_data
	clear()


func clear() -> void:
	for gunner: Enemy in gunners:
		_dismiss(gunner)
	gunners.clear()
	shots.clear()
	_redraw()


## Not at the beginning, never in the very first round, and not while a boss shows its own places on the ground.
func is_open() -> bool:
	return not _field.setup.is_first and not _field.setup.is_rush() and _field.swarm.boss == null and _field.waves.minutes() >= _rules.ranged_from


## Everything that is being announced or on its way.
func running() -> int:
	var count: int = shots.size()
	for gunner: Enemy in gunners:
		if gunner.aiming > 0.0 or gunner.rushing > 0.0:
			count += 1
	return count


func step(delta: float, seen: Rect2) -> void:
	if _field.swarm.still <= 0.0: # else nobody hurts anybody
		_wait -= delta
		if _wait <= 0.0:
			_wait = _LOOK
			_choose_gunners(seen)
		for gunner: Enemy in gunners:
			_serve(gunner, delta, seen)
		for i: int in range(shots.size() - 1, -1, -1):
			if not _move(shots[i], delta):
				shots.remove_at(i)
	_redraw()


## Somebody was beaten. Some leave a cloud.
func leave_cloud(enemy: Enemy, seen: Rect2) -> void:
	if RangedBook.kind_of(enemy.species.number) == RangedBook.Kind.CLOUD and is_open() and running() < _rules.ranged_most and seen.has_point(enemy.position):
		_add(enemy, RangedBook.Kind.CLOUD, enemy.position)


## Whether it hurts at this place on the ground, or is going to.
func threatens(point: Vector2) -> bool:
	var body: float = _field.player.species.radius
	for shot: Shot in shots:
		if shot.kind == RangedBook.Kind.SHOOTER:
			var middle: Vector2 = point + _field.player.middle() - _field.player.position
			if Geometry2D.get_closest_point_to_segment(middle, shot.at, shot.at + shot.speed * _AHEAD).distance_to(middle) < _SHOT_BODY + body:
				return true
		elif shot.at.distance_to(point) < _radius(shot):
			return true
	for gunner: Enemy in gunners:
		if gunner.alive and _is_charger(gunner) and (gunner.aiming > 0.0 or gunner.rushing > 0.0):
			var last: Vector2 = gunner.position + gunner.rush * (gunner.rushing if gunner.rushing > 0.0 else _rush_time(gunner))
			if Geometry2D.get_closest_point_to_segment(point, gunner.position, last).distance_to(point) < gunner.species.radius + body:
				return true
	return false


func _choose_gunners(seen: Rect2) -> void:
	var leader: Vector2 = _field.player.position
	var is_open_now: bool = is_open()
	for gunner: Enemy in gunners.duplicate():
		if not gunner.alive or not gunner.is_gunner or not is_open_now or gunner.position.distance_to(leader) > _rules.ranged_reach + _LOST:
			_dismiss(gunner)
			gunners.erase(gunner)
	if not is_open_now:
		return
	for enemy: Enemy in _field.swarm.enemies:
		if gunners.size() >= _rules.ranged_most:
			return
		if enemy.is_gunner or enemy is Boss or enemy.is_resting or not seen.has_point(enemy.position):
			continue
		var kind: RangedBook.Kind = RangedBook.kind_of(enemy.species.number)
		if kind != RangedBook.Kind.NONE and kind != RangedBook.Kind.CLOUD:
			enemy.is_gunner = true
			enemy.keeps = _rules.ranged_distance if kind == RangedBook.Kind.SHOOTER else 0.0
			enemy.ready_in = _LOOK * (1 + gunners.size()) # not all at once
			gunners.append(enemy)


func _dismiss(gunner: Enemy) -> void:
	gunner.is_gunner = false
	gunner.keeps = 0.0
	gunner.aiming = 0.0
	gunner.rushing = 0.0


func _serve(gunner: Enemy, delta: float, seen: Rect2) -> void:
	if not gunner.alive or not gunner.is_gunner: # beaten, or somebody else took its place
		return
	if gunner.held > 0.0:
		gunner.aiming = 0.0
		gunner.rushing = 0.0
		gunner.ready_in = _rules.ranged_pause
	elif gunner.rushing > 0.0: # the swarm moves it
		pass
	elif gunner.aiming > 0.0:
		gunner.aiming -= delta
		if gunner.aiming <= 0.0:
			gunner.ready_in = _rules.ranged_pause
			_fire(gunner)
	else:
		gunner.ready_in -= delta
		if gunner.ready_in <= 0.0 and running() < _rules.ranged_most and seen.has_point(gunner.position) and _can_begin(gunner):
			gunner.aiming = _rules.ranged_warning


## Near enough. A rush also needs a free way, and is settled now: whoever leaves the lane is safe.
func _can_begin(gunner: Enemy) -> bool:
	var gap: Vector2 = _field.player.position - gunner.position
	if not _is_charger(gunner):
		return gap.length() <= _rules.ranged_reach
	if gap.length() < _rules.rush_from or gap.length() > _rules.rush_reach:
		return false
	var way: Vector2 = gap.normalized()
	var free: float = _field.world.free_way(gunner.position, way, _rules.rush_length, Swarm.HALF, gunner.species.blocked_by)
	if free < gap.length():
		return false
	gunner.rush = way * _rules.rush_speed
	gunner.rush_length = free
	gunner.turn(way)
	return true


func _is_charger(gunner: Enemy) -> bool:
	return RangedBook.kind_of(gunner.species.number) == RangedBook.Kind.CHARGER


func _rush_time(gunner: Enemy) -> float:
	return gunner.rush_length / _rules.rush_speed


func _fire(gunner: Enemy) -> void:
	var leader: Player = _field.player
	if _is_charger(gunner):
		gunner.rushing = _rush_time(gunner)
		return
	if RangedBook.kind_of(gunner.species.number) == RangedBook.Kind.THROWER:
		_add(gunner, RangedBook.Kind.THROWER, leader.position)
	else:
		var shot: Shot = _add(gunner, RangedBook.Kind.SHOOTER, gunner.middle())
		shot.speed = (leader.middle() - shot.at).normalized() * _rules.shot_speed


## What it costs is settled now: whoever sent it may be gone when it arrives.
func _add(enemy: Enemy, kind: RangedBook.Kind, at: Vector2) -> Shot:
	var shot: Shot = Shot.new()
	var type: PokeType.Kind = RangedBook.type_of(enemy.species.number)
	shot.kind = kind
	shot.look = TypeLook.of(type)
	shot.hit = _field.hit_with(enemy, enemy.touch * _rules.ranged_share, type)
	shot.from = enemy.middle()
	shot.at = at
	shots.append(shot)
	return shot


## False if it is over.
func _move(shot: Shot, delta: float) -> bool:
	var before: float = shot.time
	shot.time += delta
	match shot.kind:
		RangedBook.Kind.SHOOTER:
			shot.at += shot.speed * delta
			if shot.at.distance_to(_field.player.middle()) < _SHOT_BODY + _field.player.species.radius and _hurt(shot):
				return false
			return shot.time * _rules.shot_speed < _rules.shot_range
		RangedBook.Kind.THROWER:
			if before < _rules.throw_time and shot.time >= _rules.throw_time and _is_in(shot):
				_hurt(shot)
			return shot.time < _rules.throw_time + _BURST
	if shot.time >= _rules.ranged_warning and _is_in(shot) and _field.sheet.bonus(StatUpgrade.Stat.GROUND) <= 0.0:
		_hurt(shot)
	return shot.time < _rules.ranged_warning + _rules.cloud_time


func _is_in(shot: Shot) -> bool:
	return shot.at.distance_to(_field.player.position) < _radius(shot)


func _hurt(shot: Shot) -> bool:
	if _field.player.is_safe() or _field.player.hp <= 0:
		return false
	_field.hurt_player(shot.hit)
	return true


func _radius(shot: Shot) -> float:
	return _rules.throw_radius if shot.kind == RangedBook.Kind.THROWER else _rules.cloud_radius


func _redraw() -> void:
	var is_empty: bool = shots.is_empty() and gunners.is_empty()
	if not (is_empty and _is_empty):
		queue_redraw()
		_ground.queue_redraw()
	_is_empty = is_empty


func _paint_ground() -> void:
	for gunner: Enemy in gunners:
		if gunner.alive and gunner.aiming > 0.0 and _is_charger(gunner):
			var shown: float = _rules.ranged_warning - gunner.aiming
			RamMove.paint_lane(_ground, gunner.position, gunner.rush.normalized(), gunner.rush_length, gunner.species.radius, shown / _rules.ranged_warning, shown)
	for shot: Shot in shots:
		if shot.kind == RangedBook.Kind.THROWER and shot.time < _rules.throw_time:
			var near: float = shot.time / _rules.throw_time
			var color: Color = BossMove.WARN.lerp(BossMove.NOW, near)
			_ground.draw_circle(shot.at.round(), _rules.throw_radius - 1.0, Color(color, 0.12 + 0.2 * near))
			AttackPaint.ring(_ground, shot.at.round(), _rules.throw_radius, color)
			AttackPaint.ring(_ground, shot.at.round(), maxf(3.0, _rules.throw_radius * (1.0 - near)), Color(color, 0.85), 2)
		elif shot.kind == RangedBook.Kind.CLOUD:
			var grown: float = minf(1.0, shot.time / _rules.ranged_warning)
			AttackPaint.puddle(_ground, shot.at, _rules.cloud_radius * (0.4 + 0.6 * grown), Color(shot.look.main.lerp(shot.look.dark, 0.35), 0.75 * grown * _left(shot)))
			AttackPaint.ring(_ground, shot.at.round(), _rules.cloud_radius, Color(BossMove.WARN.lerp(BossMove.NOW, grown), 0.8 * _left(shot)))


func _draw() -> void:
	for gunner: Enemy in gunners:
		if not gunner.alive:
			continue
		if _is_charger(gunner):
			if gunner.rushing > 0.0:
				_paint_rush(gunner)
		elif gunner.aiming > 0.0:
			var near: float = 1.0 - gunner.aiming / _rules.ranged_warning
			var look: TypeLook = TypeLook.of(RangedBook.type_of(gunner.species.number))
			var at: Vector2 = gunner.middle().round()
			AttackPaint.ring(self, at, lerpf(18.0, 7.0, near), BossMove.WARN.lerp(BossMove.NOW, near))
			look.hit.paint(self, at + (_field.player.middle() - at).normalized() * gunner.species.radius, look.hit.frame_after(near), Color(1.0, 1.0, 1.0, 0.4 + 0.6 * near))
	for shot: Shot in shots:
		match shot.kind:
			RangedBook.Kind.SHOOTER:
				shot.look.fly.paint(self, shot.at, shot.look.fly.frame_at(shot.time, shot.speed))
			RangedBook.Kind.THROWER:
				_paint_throw(shot)
			RangedBook.Kind.CLOUD:
				_paint_cloud(shot)


## Pictures of itself stay behind, but not before the place where it began.
func _paint_rush(gunner: Enemy) -> void:
	var way: Vector2 = gunner.rush.normalized()
	var look: TypeLook = TypeLook.of(RangedBook.type_of(gunner.species.number))
	var done: float = (_rush_time(gunner) - gunner.rushing) * _rules.rush_speed
	for i: int in range(1, _SHADOWS + 1):
		if done > i * 11.0:
			AttackPaint.runner(self, gunner, gunner.middle() - way * i * 11.0, way, done - i * 11.0, Color(look.light, 0.45 - 0.14 * i))


func _paint_throw(shot: Shot) -> void:
	var share: float = shot.time / _rules.throw_time
	if share < 1.0:
		var at: Vector2 = shot.from.lerp(shot.at, share)
		AttackPaint.shadow(self, at, 10.0, 0.6)
		shot.look.fly.paint(self, at - Vector2(0, _HIGH * 4.0 * share * (1.0 - share)), shot.look.fly.frame_at(shot.time, shot.at - shot.from))
	else:
		var gone: float = (shot.time - _rules.throw_time) / _BURST
		for i: int in 6:
			shot.look.hit.paint(self, shot.at + Vector2.from_angle(TAU * i / 6.0) * _rules.throw_radius * (0.3 + 0.6 * gone), shot.look.hit.frame_after(gone), Color(1.0, 1.0, 1.0, 1.0 - gone * gone))


func _paint_cloud(shot: Shot) -> void:
	var grown: float = minf(1.0, shot.time / _rules.ranged_warning)
	for i: int in _PUFFS:
		var age: float = fposmod(shot.time * 0.7 + float(i) / _PUFFS, 1.0)
		var at: Vector2 = shot.at + Vector2.from_angle(i * 2.4) * _rules.cloud_radius * grown * sqrt((i + 0.5) / _PUFFS) * 0.8 - Vector2(0, 12.0 * age)
		shot.look.trail.paint(self, at, shot.look.trail.frame_after(age), Color(1.0, 1.0, 1.0, grown * _left(shot) * (1.0 - age * 0.5)))


func _left(shot: Shot) -> float:
	return clampf((_rules.ranged_warning + _rules.cloud_time - shot.time) / _FADE, 0.0, 1.0)
