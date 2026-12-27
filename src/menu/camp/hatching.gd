class_name Hatching
extends RefCounted
## How the egg looks at every moment of a visit, and the way of whoever jumps out of it, for the pictures of both screens.

const JUMP_TIME: float = 0.5
const _PIECES: int = 22 # of the shell
const _FALL: float = 520.0
const _QUICK: float = 0.2 # seconds a crack needs
const _HIGH: float = 46.0 # pixels the jump goes over its goal


## The type whose light comes out: gold as long as nobody knows what a golden mark brings.
static func kind(visit: NestVisit) -> PokeType.Kind:
	return PokeType.Kind.ELECTRIC if visit.is_golden() and visit.is_running() else EggPicture.kind(visit.result.number)


## 0 to 1.
static func crack(visit: NestVisit) -> float:
	if visit.part < NestVisit.Part.CRACK_1:
		return 0.0
	return minf(1.0, (visit.part - NestVisit.Part.CRACK_1 + ease(clampf(visit.age / _QUICK, 0.0, 1.0), 0.4)) / 3.0)


## Light inside, 0 to 1.
static func glow(visit: NestVisit) -> float:
	match visit.part:
		NestVisit.Part.EGG:
			return 0.5 * smoothstep(0.1, 0.6, visit.age) + 0.06 * sin(visit.age * 9.0)
		NestVisit.Part.CRACK_1:
			return 0.62 + 0.08 * sin(visit.age * 14.0)
		NestVisit.Part.CRACK_2:
			return 0.78 + 0.08 * sin(visit.age * 18.0)
		NestVisit.Part.CRACK_3:
			return 0.92 + 0.08 * sin(visit.age * 26.0)
		NestVisit.Part.SHAPE:
			return 0.7 + 0.1 * sin(visit.age * 11.0)
	return 0.0


## Half of the width of the slit of light that runs from the egg through both screens. The cut opens from it.
static func slit(visit: NestVisit) -> float:
	if visit.part != NestVisit.Part.CRACK_3:
		return 0.0
	return roundf(ease(visit.share(), 1.8) * 9.0 + 1.0 + sin(visit.age * 40.0) * 0.8)


## Draws it on the plane: `u` is its middle, `low` its lower end.
static func draw_slit(on: CanvasItem, half: float, u: float, low: float, ramp: PackedColorArray) -> void:
	const FAR: float = 400.0
	if half > 0.0:
		Slant.fill(on, Rect2(u - half - 7.0, -FAR, 2.0, FAR + low), ramp[Ramp.LIGHT])
		Slant.fill(on, Rect2(u + half + 5.0, -FAR, 2.0, FAR + low), ramp[Ramp.LIGHT])
		Slant.fill(on, Rect2(u - half - 2.0, -FAR, half * 2.0 + 4.0, FAR + low), ramp[Ramp.LIGHT])
		Slant.fill(on, Rect2(u - half, -FAR, half * 2.0, FAR + low), ramp[Ramp.GLOW])


## Where somebody is on the way out of the egg, seen from the goal. `from`: the egg, seen from there. `age`: seconds.
static func jump(from: Vector2, age: float) -> Vector2:
	var share: float = clampf(age / JUMP_TIME, 0.0, 1.0)
	var left: float = pow(1.0 - share, 1.6)
	return Vector2(from.x * left, from.y * left - sin(PI * share) * _HIGH * (1.0 if from.y > 0.0 else 0.6))


## Pieces of the shell fly off in all directions. `from`: the middle of the egg.
static func draw_pieces(on: CanvasItem, from: Vector2, ramp: PackedColorArray, age: float) -> void:
	for i: int in _PIECES:
		var luck: float = fmod(i * 0.618, 1.0)
		var turn: float = TAU * i / _PIECES + luck
		var push: Vector2 = Vector2(cos(turn), sin(turn) - 0.55) * (150.0 + 190.0 * luck)
		var at: Vector2 = from + Vector2(cos(turn) * 34.0, sin(turn) * 44.0) + push * age + Vector2(0, _FALL * age * age * 0.5)
		var spin: float = turn + age * (4.0 + 9.0 * luck) * (1.0 if i % 2 == 0 else -1.0)
		var side: float = 5.0 + 8.0 * luck
		var piece: PackedVector2Array = []
		for k: int in 3:
			piece.append((at + Vector2.from_angle(spin + k * 2.1) * side * (1.0 if k > 0 else 1.5)).round())
		if absf((piece[1] - piece[0]).cross(piece[2] - piece[0])) > 2.0:
			on.draw_colored_polygon(piece, ramp[[Ramp.MID, Ramp.LIGHT, Ramp.DEEP, Ramp.GLOW][i % 4]])


## Whoever has hatched leaves the lower screen, still made of light. `way`: from its goal on the other screen to the egg.
static func draw_leaving(on: CanvasItem, picture: HeroPicture, egg: Vector2, way: Vector2, ramp: PackedColorArray, age: float) -> void:
	if age < JUMP_TIME * 0.7:
		var middle: Vector2 = egg + jump(way, age) - way
		on.draw_texture_rect_region(picture, Rect2((middle - picture.body.get_center() * 2.0).round(), Vector2(128, 128)), Rect2(0, 0, 64, 64), ramp[Ramp.GLOW])
