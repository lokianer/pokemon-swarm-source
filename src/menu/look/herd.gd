class_name Herd
extends RefCounted
## The swarm of one screen: small Pokémon that run to their places in a formation. Another entry means another formation,
## and they really go there. Both sheets of a screen draw the same swarm, each in its own light and with its own species.

enum Formation { GONE, STREAM, STAMPEDE, PARADE, RING, GRID, SLEEP, THROUGH }

const _HURRY: float = 330.0 # pixels per second on the way to a new place
const _STEP: float = 7.0 # pixels until the next walking picture
const _HOP: float = 0.3 # seconds in the air
const _FAR: float = 900.0


class Runner:
	extends RefCounted
	var at: Vector2 = Vector2(-99, -99) ## Where the feet are.
	var goal: Vector2 = Vector2.ZERO
	var look: int = 0 ## Row of pictures: 0 down, 1 up, 2 left, 3 right.
	var walked: float = 0.0
	var air: float = -1.0 ## Seconds since the jump, negative while waiting for it.
	var height: float = 0.0
	var luck: float = 0.0


## Time that runs faster after a choice.
var pace: float = 0.0
var runners: Array[Runner] = []

var _formation: Formation = Formation.GONE
var _area: Rect2 = Rect2(0, 0, 100, 100)
var _middle: Vector2 = Vector2.ZERO
var _clock: float = 0.0
var _boost: float = 0.0
var _fresh: bool = true


func _init(count: int = 46) -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	for i: int in count:
		var runner: Runner = Runner.new()
		runner.luck = rng.randf()
		runners.append(runner)


## `area` is where they may be, `middle` what they gather around.
func form(formation: Formation, area: Rect2, middle: Vector2 = Vector2.ZERO) -> void:
	_fresh = _fresh or _formation == Formation.GONE
	_formation = formation
	_area = area
	_middle = middle


## A choice at this place: the closest ones jump first, and for a moment everybody is faster.
func startle(from: Vector2) -> void:
	_boost = 1.0
	for runner: Runner in runners:
		runner.air = -runner.at.distance_to(from) / _FAR


func step(delta: float) -> void:
	_boost = move_toward(_boost, 0.0, delta * 1.6)
	var quick: float = delta * (1.0 + 2.6 * _boost * _boost)
	_clock += quick
	pace += quick
	for i: int in runners.size():
		_step_runner(i, runners[i], delta)
	_fresh = false


func _step_runner(i: int, runner: Runner, delta: float) -> void:
	var before: Vector2 = runner.at
	var goal: Vector2 = _goal(i, runner)
	if _fresh or goal.distance_to(runner.goal) > 160.0 and not _is_seen(runner.at):
		runner.at = goal
		before = goal
	runner.goal = goal
	runner.at = runner.at.move_toward(goal, _HURRY * delta * (1.0 + _boost))
	var way: Vector2 = runner.at - before
	if way.length() > 6.0 * delta:
		runner.walked = fmod(runner.walked + way.length(), _STEP * 2.0)
		if absf(way.x) > absf(way.y) * (0.75 if runner.look >= 2 else 1.3):
			runner.look = 3 if way.x > 0.0 else 2
		else:
			runner.look = 0 if way.y > 0.0 else 1
	else:
		runner.look = _resting_look(i, runner)
		runner.walked = 0.0
	runner.height = 0.0
	if runner.air > -5.0:
		runner.air += delta
		if runner.air > _HOP:
			runner.air = -9.0
		elif runner.air > 0.0:
			runner.height = roundf(sin(PI * runner.air / _HOP) * 9.0)
	if _formation == Formation.RING: # one after the other jumps for joy
		var turn: float = fposmod(_clock * 0.55 - float(i) / runners.size() * 2.0, 1.0)
		if turn < 0.13:
			runner.height = maxf(runner.height, roundf(sin(PI * turn / 0.13) * 8.0))


func _goal(i: int, runner: Runner) -> Vector2:
	var count: int = runners.size()
	match _formation:
		Formation.STREAM: # down along the slant, towards the lower screen
			var lanes: int = maxi(3, floori(_area.size.x / 30.0))
			var lane: int = i % lanes
			var long: float = _area.size.y + 90.0
			var share: float = fposmod(floorf(float(i) / lanes) * lanes / count + lane * 0.37 + runner.luck * 0.05 + _clock * (0.10 + 0.012 * (lane % 3)), 1.0)
			var y: float = _area.position.y - 20.0 + long * share
			return Vector2(_area.position.x + (lane + 0.5) * _area.size.x / lanes + (_area.end.y - y) * Slant.LEAN, y)
		Formation.STAMPEDE: # to the left, where the big one looks
			var lines: int = maxi(3, floori(_area.size.y / 24.0))
			var line: int = i % lines
			var wide: float = _area.size.x + 120.0
			var gone: float = fposmod(floorf(float(i) / lines) * lines / count + line * 0.29 + runner.luck * 0.06 + _clock * (0.16 + 0.03 * (line % 3)), 1.0)
			var x: float = _area.end.x + 60.0 - wide * gone
			return Vector2(x, _area.position.y + (line + 0.5) * _area.size.y / lines - (x - _area.get_center().x) * Slant.RISE)
		Formation.THROUGH: # a single file through an open surface
			var files: int = maxi(1, floori(_area.size.y / 21.0))
			var file: int = i % files
			var span: float = maxf(_area.size.x + 80.0, float(count) / files * 25.0)
			var on: float = fposmod((floorf(float(i) / files) + 0.4 * (file % 2) + runner.luck * 0.45) * files / count + _clock * 46.0 / span, 1.0)
			var to: float = _area.end.x + 40.0 - span * on
			return Vector2(to, _area.position.y + (file + 0.95 + (runner.luck - 0.5) * 0.4) * _area.size.y / files - (to - _area.get_center().x) * Slant.RISE)
		Formation.PARADE: # rows at equal distance, for looking at them
			var ranks: int = maxi(3, floori(_area.size.y / 36.0))
			var rank: int = i % ranks
			var each: int = ceili(float(count) / ranks)
			var length: float = maxf(each * 34.0, _area.size.x + 40.0)
			var along: float = fposmod((floorf(float(i) / ranks) + 0.5 * (rank % 2)) / each + _clock * 0.05 * (1.0 if rank % 2 == 0 else -1.0), 1.0)
			var px: float = _area.get_center().x + (along - 0.5) * length
			return Vector2(px, _area.position.y + (rank + 1.0) * _area.size.y / ranks - (px - _area.get_center().x) * Slant.RISE)
		Formation.RING:
			var circle: int = 0 if i < count * 0.42 else 1
			var number: int = i if circle == 0 else i - ceili(count * 0.42)
			var most: float = ceilf(count * 0.42) if circle == 0 else floorf(count * 0.58)
			var angle: float = TAU * (number + 0.5 * circle) / most + _clock * 0.05
			return _middle + Vector2.from_angle(angle) * (_area.size * 0.5) * (0.66 if circle == 0 else 1.0)
		Formation.GRID:
			var columns: int = maxi(1, floori(_area.size.x / 34.0))
			var lying: int = ceili(float(count) / columns)
			var place: Vector2 = Vector2(i % columns + 0.5, floorf(float(i) / columns) + 1.0) * Vector2(_area.size.x / columns, _area.size.y / lying)
			return _area.position + place - Vector2(0, (place.x - _area.size.x * 0.5) * Slant.RISE)
		Formation.SLEEP:
			var beds: int = maxi(1, floori(_area.size.x / 30.0))
			var deep: int = ceili(float(count) / beds)
			var bed: Vector2 = Vector2(i % beds + 0.2 + runner.luck * 0.6 + 0.4 * (floori(float(i) / beds) % 2), floorf(float(i) / beds) + 0.6 + 0.4 * fposmod(runner.luck * 7.0, 1.0))
			return _area.position + bed * Vector2(_area.size.x / beds, _area.size.y / deep)
	return runner.at


func _resting_look(i: int, runner: Runner) -> int:
	match _formation:
		Formation.RING:
			var way: Vector2 = _middle - runner.at
			if absf(way.x) > absf(way.y) * 1.4:
				return 3 if way.x > 0.0 else 2
			return 0 if way.y > 0.0 else 1
		Formation.GRID: # they all turn at the same time, like parts of a machine
			return [0, 2, 1, 3][posmod(floori(_clock * 0.9 - (i % 3) * 0.08), 4)]
	return 0


func _is_seen(at: Vector2) -> bool:
	return _area.grow(20.0).has_point(at)


## Draws those whose feet are between the two heights, the ones further back first. Species are national numbers.
## `back` and `front` are the light at the back and at the front, their alpha says how much of their own colours it covers.
## Those in `unknown` are only shapes in the colour `shape`.
func draw(on: CanvasItem, species: PackedInt32Array, above: float, below: float, back: Color, front: Color, unknown: PackedInt32Array = [], shape: Color = Color(0, 0, 0, 0)) -> void:
	var seen: Array[Runner] = []
	var numbers: Dictionary[Runner, int] = {}
	for i: int in runners.size():
		if runners[i].at.y >= above and runners[i].at.y < below:
			seen.append(runners[i])
			numbers[runners[i]] = species[i % species.size()]
	seen.sort_custom(func(a: Runner, b: Runner) -> bool: return a.at.y < b.at.y)
	for runner: Runner in seen:
		var number: int = numbers[runner]
		var depth: float = clampf((runner.at.y - _area.position.y) / maxf(1.0, _area.size.y), 0.0, 1.0)
		var light: Color = shape if number in unknown else back.lerp(front, depth)
		paint(on, number, runner.look, runner.walked >= _STEP, runner.at - Vector2(0, runner.height), light)


## One small Pokémon with its feet at this place. Looks: 0 down, 1 up, 2 left, 3 right.
static func paint(on: CanvasItem, number: int, look: int, second: bool, feet: Vector2, light: Color = Color(0, 0, 0, 0), shiny: bool = false) -> void:
	var record: SpeciesRecord = SpeciesBook.record(number)
	var strip: AtlasTexture = record.picture(shiny)
	var side: float = record.side
	var source: Rect2 = Rect2(strip.region.position + Vector2((mini(look, 2) * 2 + (1 if second else 0)) * side, 0), Vector2(side, side))
	var corner: Vector2 = (feet - Vector2(side * 0.5, side - 2.0)).floor()
	on.draw_texture_rect_region(strip.atlas, Rect2(corner, Vector2(-side if look == 3 else side, side)), source, light)
