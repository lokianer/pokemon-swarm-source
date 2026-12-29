class_name BossTraces
extends Node2D
## What the attacks of a boss leave on the ground for a few seconds: fire burns, poison lies in puddles, ice is slippery, and sparks jump
## between the places of an electric one. Everything can be seen before it hurts.

const _TYPES: Array[PokeType.Kind] = [PokeType.Kind.FIRE, PokeType.Kind.POISON, PokeType.Kind.ICE, PokeType.Kind.ELECTRIC]
const _FADE: float = 0.4 # seconds
const _STRIKES: float = 0.14 # seconds a spark hurts
const _PUFFS: int = 5


class Trace:
	extends RefCounted
	var type: PokeType.Kind
	var look: TypeLook
	var hit: DamageRules.Hit
	var at: Vector2
	## Where its sparks jump to.
	var next: Vector2
	var time: float = 0.0


var traces: Array[Trace] = []

var _field: Battlefield
var _rules: BossRules = BossRules.values()
var _pause: float = 0.0
var _is_empty: bool = true


func setup(field: Battlefield) -> void:
	_field = field
	clear()


func clear() -> void:
	traces.clear()
	if _field:
		_field.player.grip = 0.0
	_redraw()


## Which type of these leaves something, -1 if none does.
static func type_of(types: Array[PokeType.Kind]) -> int:
	for type: PokeType.Kind in types:
		if type in _TYPES:
			return type
	return -1


func leave(places: PackedVector2Array, boss: Boss) -> void:
	var type: int = type_of(boss.species.types)
	if type < 0:
		return
	for i: int in places.size():
		var trace: Trace = Trace.new()
		trace.type = type as PokeType.Kind
		trace.look = TypeLook.of(trace.type)
		trace.hit = _field.hit_with(boss, boss.touch * _field.boss_power * _rules.trace_share, trace.type)
		trace.at = places[i]
		trace.next = places[(i + 1) % places.size()]
		traces.append(trace)
	while traces.size() > _rules.trace_most:
		traces.pop_front()


func step(delta: float) -> void:
	_pause -= delta
	for trace: Trace in traces:
		trace.time += delta
	traces = traces.filter(func(trace: Trace) -> bool: return trace.time < _rules.trace_warning + _rules.trace_time)
	var here: Vector2 = _field.player.position
	var is_on_ice: bool = false
	var is_shod: bool = _field.sheet.bonus(StatUpgrade.Stat.GROUND) > 0.0
	for trace: Trace in traces:
		if is_shod:
			break
		if trace.type == PokeType.Kind.ICE:
			is_on_ice = is_on_ice or trace.time >= _rules.trace_warning and _is_in(trace, here)
		elif _pause <= 0.0 and _hurts(trace, here) and not _field.player.is_safe() and _field.player.hp > 0:
			_pause = _rules.trace_pause
			_field.hurt_player(trace.hit, true)
	_field.player.grip = _rules.ice_grip if is_on_ice else 0.0
	_redraw()


## Whether it hurts at this place, or is going to. Ice does not.
func threatens(point: Vector2) -> bool:
	return traces.any(func(trace: Trace) -> bool: return trace.type != PokeType.Kind.ICE and _is_in(trace, point))


func _is_in(trace: Trace, point: Vector2) -> bool:
	if trace.type == PokeType.Kind.ELECTRIC:
		return Geometry2D.get_closest_point_to_segment(point, trace.at, trace.next).distance_to(point) < _rules.spark_width
	return trace.at.distance_to(point) < _rules.trace_radius


func _hurts(trace: Trace, point: Vector2) -> bool:
	if trace.type == PokeType.Kind.ELECTRIC and _until_spark(trace) > 0.0:
		return false
	return trace.time >= _rules.trace_warning and _is_in(trace, point)


## Seconds until the next spark, zero or below while it jumps.
func _until_spark(trace: Trace) -> float:
	return _rules.spark_every - _STRIKES - fposmod(trace.time, _rules.spark_every)


func _redraw() -> void:
	if not (_is_empty and traces.is_empty()):
		queue_redraw()
	_is_empty = traces.is_empty()


func _draw() -> void:
	for trace: Trace in traces:
		var grown: float = minf(1.0, trace.time / _rules.trace_warning)
		var left: float = clampf((_rules.trace_warning + _rules.trace_time - trace.time) / _FADE, 0.0, 1.0)
		if trace.type == PokeType.Kind.ELECTRIC:
			_paint_sparks(trace, grown * left)
			continue
		var is_ice: bool = trace.type == PokeType.Kind.ICE
		AttackPaint.puddle(self, trace.at, _rules.trace_radius * (0.4 + 0.6 * grown), Color(trace.look.light if is_ice else trace.look.main.lerp(trace.look.dark, 0.35), (0.6 if is_ice else 0.75) * grown * left))
		AttackPaint.ring(self, trace.at.round(), _rules.trace_radius, Color(Color.WHITE if is_ice else BossMove.WARN.lerp(BossMove.NOW, grown), 0.75 * left))
		if not is_ice:
			for i: int in _PUFFS:
				var age: float = fposmod(trace.time * 0.9 + float(i) / _PUFFS, 1.0)
				trace.look.trail.paint(self, trace.at + Vector2.from_angle(i * 2.4) * _rules.trace_radius * 0.7 * sqrt((i + 0.5) / _PUFFS) - Vector2(0, 10.0 * age), trace.look.trail.frame_after(age), Color(1.0, 1.0, 1.0, grown * left * (1.0 - 0.6 * age)))


func _paint_sparks(trace: Trace, seen: float) -> void:
	var until: float = _until_spark(trace)
	AttackPaint.ring(self, trace.at.round(), 5.0, Color(BossMove.WARN, seen))
	trace.look.trail.paint(self, trace.at, trace.look.trail.frame_at(trace.time), Color(1.0, 1.0, 1.0, seen))
	if until <= 0.0 and trace.time >= _rules.trace_warning:
		AttackPaint.lightning(self, trace.at, trace.next, floori(trace.time * 20.0), int(trace.at.x), Color(1.0, 1.0, 1.0, seen))
	else:
		var near: float = clampf(1.0 - until / _rules.trace_warning, 0.0, 1.0)
		AttackPaint.ray(self, trace.at, trace.next, Color(BossMove.WARN.lerp(BossMove.NOW, near), (0.25 + 0.6 * near) * seen))
