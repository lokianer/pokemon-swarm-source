class_name WaveDirector
extends RefCounted
## The clock of the waves: how many enemies come now, and when the boss is due. Who comes and how strong is decided elsewhere.


class Order:
	extends RefCounted
	var count: int = 1
	## Closes in from all sides at once.
	var ring: bool = false
	## All of one family, close together from one side.
	var rush: bool = false
	## Only this kind, wherever they appear. Null: the ground decides.
	var species: SpeciesData
	## Wild level, for those that the ground decides.
	var level: int = 1
	## Factor for the health.
	var strength: float = 1.0
	## Share of the usual health of the leader that a touch costs.
	var touch: float = 0.05


## 0 for the first one.
var stage: int = 0
## Seconds of the waves of this stage. Stands still from the moment the boss is due.
var time: float = 0.0

var _data: RoundData
var _rng: RandomNumberGenerator
var _due: float = 0.0 # enemies that should have come by now
var _bunch: int = 1 # so many come together the next time
var _begun: int = -1 # last wave that has begun
var _rushes: PackedFloat32Array = [] # seconds, in order


func _init(data: RoundData, rng: RandomNumberGenerator) -> void:
	_data = data
	_rng = rng
	begin_stage(0)


func begin_stage(index: int) -> void:
	stage = index
	time = 0.0
	_due = 0.0
	_begun = -1
	_plan_rushes()


## Straight to the boss.
func skip() -> void:
	time = _stage_time()


## Everything that changes, for going on later.
func to_table() -> Dictionary:
	return { "stage": stage, "time": time, "due": _due, "bunch": _bunch, "begun": _begun, "rushes": Array(_rushes) }


func restore(data: Dictionary) -> void:
	stage = maxi(0, SaveFile.take_int(data, "stage"))
	time = clampf(SaveFile.take_float(data, "time"), 0.0, _stage_time())
	_due = SaveFile.take_float(data, "due")
	_bunch = maxi(1, SaveFile.take_int(data, "bunch", 1))
	_begun = SaveFile.take_int(data, "begun", -1)
	_rushes = PackedFloat32Array(SaveFile.take_list(data, "rushes").filter(RoundMemory.is_number))


## The clock over all stages, x in the formulas.
func minutes() -> float:
	return stage * _data.stage_minutes() + time / 60.0


## 0 for the first one. While the boss is there, it stays at the last one.
func wave() -> int:
	return mini(floori(time / _data.wave_time), _data.waves.size() - 1)


## Counts one further than the waves: the last part is the boss.
func part() -> int:
	return _data.waves.size() if is_boss_time() else wave()


func is_flood() -> bool:
	return not is_boss_time() and time - wave() * _data.wave_time < _data.flood_time


func is_boss_time() -> bool:
	return time >= _stage_time()


func until_boss() -> float:
	return _stage_time() - time


## `crowd` is how many are there already.
func step(delta: float, crowd: int) -> Array[Order]:
	var orders: Array[Order] = []
	time = minf(time + delta, _stage_time())
	var now: float = minutes()
	var rate: float = _data.enemies_per_second(now)
	if is_boss_time():
		rate *= _data.boss_company
	else:
		var current: WaveData = _data.waves[wave()]
		rate *= current.amount * (_data.flood if is_flood() else _data.ebb)
		if wave() > _begun:
			_begun = wave()
			if current.ring > 0.0:
				orders.append(_order(roundi(_data.ring_at(now) * current.ring), true, false))
		if not _rushes.is_empty() and time >= _rushes[0]:
			_rushes.remove_at(0)
			orders.append(_order(roundi(_data.ring_at(now) * _data.rush_share), false, true))
	_due += rate * delta
	while _due >= _bunch:
		_due -= _bunch
		orders.append(_order(_bunch, false, false))
		_bunch = _rng.randi_range(1, _data.bunch_at(now))
	if crowd < _data.fewest_at(now):
		for i: int in _data.fewest_at(now) - crowd:
			orders.append(_order(1, false, false))
	return orders


## Each in another wave, at any moment of its flood that leaves enough time to fight.
func _plan_rushes() -> void:
	_rushes.clear()
	var free: Array[int] = []
	for i: int in _data.waves.size():
		if _data.waves[i].can_rush:
			free.append(i)
	for i: int in _data.rushes + stage:
		if free.is_empty():
			break
		var chosen: int = free.pop_at(_rng.randi() % free.size())
		_rushes.append((chosen + _rng.randf_range(0.05, 0.5)) * _data.wave_time)
	_rushes.sort()


func _stage_time() -> float:
	return _data.waves.size() * _data.wave_time


func _order(count: int, ring: bool, rush: bool) -> Order:
	var order: Order = Order.new()
	order.count = count
	order.ring = ring
	order.rush = rush
	return order
