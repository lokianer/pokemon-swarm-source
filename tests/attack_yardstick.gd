extends SceneTree
## Measures all attacks with the same yardstick and writes what it finds into the data files.
##   godot --headless --path . --script res://tests/attack_yardstick.gd -- kinds [set]
## Compares all kinds of Pokémon with their four best attacks and prints who is furthest from the middle. `set` writes
## usual_might into data/leader.tres.

## godot --headless --path . --script res://tests/attack_yardstick.gd -- forms [only=quake,beam] [crowd=40] [set]
## Damage per second of every form at every level against the usual crowd: always 40 enemies, a player who keeps away from
## them, and only damage that really costs health. `set` writes the factor and the power of the levels into the files, so that
## all forms do the same at level 1 and every further level half as much again. Run it two or three times: who hits harder needs
## fewer hits, so the first answer is not exact.

## godot --headless --path . --script res://tests/attack_yardstick.gd -- shows [only=ELECTRIC+STEEL] [set]
## The same for the fused attacks with a show of their own, each does as much as a usual form at the highest level.

const _LEADER: String = "res://data/leader.tres"
const _SHOWS: String = "res://data/attacks/fusion_shows.json"
const _FORM: String = "res://data/attacks/forms/%s.tres"
const _OUTLIERS: int = 6
const _CROWD: int = 40
const _WORLDS: Array[int] = [101, 102, 103, 104, 105]
const _TICKS: int = 60 * 20 # in each world
const _START: int = 60 * 5 # until the crowd is there
## Everything is measured ten times as large as in the game, so that rounding does not count.
const _FINE: float = 10.0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var wanted: PackedStringArray = OS.get_cmdline_user_args()
	if "kinds" in wanted:
		_compare_kinds("set" in wanted)
	if "forms" in wanted:
		_compare_forms(wanted)
	if "shows" in wanted:
		_compare_shows(wanted)
	quit()


func _compare_shows(wanted: PackedStringArray) -> void:
	var only: PackedStringArray = _option(wanted, "only").split(",", false)
	var level: int = AttackBook.rules().forms[0].levels.size()
	for show: FusionShow in FusionShow.all().values():
		if not only.is_empty() and not show.pair in only:
			continue
		var attack: AttackData = AttackData.new()
		attack.steps = [1.0]
		show.shape(attack, 1.0 / AttackBook.rules().overall)
		var share: float = _measure(attack, 1, _wanted_at(level), _CROWD) / _wanted_at(level)
		print("%-16s %3.0f %%, factor %.3f" % [show.pair, 100.0 * share, show.factor])
		if "set" in wanted:
			_write(_SHOWS, '"%s":\\{"form":"[A-Z]+","factor":[0-9.]+' % show.pair.replace("+", "\\+"), '"%s":{"form":"%s","factor":%.3f' % [show.pair, AttackData.Form.keys()[show.form], show.factor / share])


## Does exactly as much damage as the power of the attack says.
class EvenSheet:
	extends StatSheet
	var against: SpeciesData

	func attack(category: MoveRecord.Category = PHYSICAL) -> float:
		return _FINE * (against.special_defense if category == SPECIAL else against.defense)


func _compare_forms(wanted: PackedStringArray) -> void:
	var only: PackedStringArray = _option(wanted, "only").to_upper().split(",", false)
	var crowd: int = int(_option(wanted, "crowd")) if _option(wanted, "crowd") else _CROWD
	for form: AttackForm in AttackBook.rules().forms:
		var title: String = AttackData.Form.keys()[form.form]
		if not only.is_empty() and not title in only:
			continue
		var done: PackedFloat32Array = _measure_levels(_plain(form), crowd)
		if not "set" in wanted:
			continue
		var file: String = _FORM % title.to_lower()
		var first: float = _wanted_at(1) / done[0]
		_write(file, "factor = [0-9.]+", "factor = %.3f" % (form.factor * first))
		for level: int in range(2, form.levels.size() + 1):
			var power: float = form.levels[level - 1].power * _wanted_at(level) / done[level - 1] / first
			_write(file, 'id="level_%d"\\]\\s+script = ExtResource\\("2_level"\\)\\s+power = [0-9.]+' % level, 'id="level_%d"]\nscript = ExtResource("2_level")\npower = %.2f' % [level, power])


## Damage per second an attack should do at this level, and at the same time the health of everybody in the crowd: so each
## of them stands about one second of it, as in a real round.
func _wanted_at(level: int) -> float:
	return AttackBook.rules().crowd_damage * pow(AttackBook.rules().level_step, level - 1)


func _measure_levels(attack: AttackData, crowd: int) -> PackedFloat32Array:
	var done: PackedFloat32Array = []
	var line: PackedStringArray = []
	for level: int in range(1, attack.levels.size() + 1):
		done.append(_measure(attack, level, _wanted_at(level), crowd))
		line.append("%6.1f (%3.0f %%)" % [done[level - 1], 100.0 * done[level - 1] / _wanted_at(level)])
	print("%-10s %s | power %s" % [attack.title, " ".join(line), " ".join(attack.levels.map(func(level: AttackLevel) -> String: return "%.1f" % level.power))])
	return done


func _option(wanted: PackedStringArray, title: String) -> String:
	for word: String in wanted:
		if word.begins_with(title + "="):
			return word.get_slice("=", 1)
	return ""


## An attack of this form with a power that is usual in the games.
func _plain(form: AttackForm) -> AttackData:
	var attack: AttackData = AttackData.new()
	attack.title = form.title
	attack.form = form.form
	attack.reach = form.reach
	attack.shot_speed = form.speed
	for shared: AttackLevel in form.levels:
		var level: AttackLevel = shared.duplicate()
		level.power *= form.factor
		attack.levels.append(level)
	return attack


## Damage per second that costs health, when everybody has so much health.
func _measure(attack: AttackData, level: int, health: float, crowd: int) -> float:
	var neutral: AttackData = attack.duplicate()
	neutral.move = attack.move if attack.move else SpeciesBook.move("tackle")
	neutral.show = attack.show
	neutral.type = PokeType.Kind.WATER # nothing special against the enemies here, and not a type of the leader
	var sum: float = 0.0
	for world: int in _WORLDS:
		var test: AttackField = AttackField.new(self, world)
		var enemy: SpeciesData = SpeciesData.of(AttackField.ENEMY)
		var sheet: EvenSheet = EvenSheet.new(test.field.sheet.species, 5)
		sheet.against = enemy
		test.field.sheet = sheet
		for i: int in level:
			test.attacks.learn(neutral)
		test.run_like_a_player(_START, crowd, health * _FINE / enemy.max_hp)
		test.reset()
		test.run_like_a_player(_TICKS, crowd, health * _FINE / enemy.max_hp)
		sum += test.worth / _FINE / (_TICKS * AttackField.TICK)
		test.close()
	return sum / _WORLDS.size()


func _compare_kinds(write: bool) -> void:
	var rules: LeaderRules = LeaderRules.values()
	var usual: PackedFloat32Array = []
	for number: int in range(1, SpeciesBook.count() + 1):
		usual.append(AttackBook.usual_might_of(SpeciesBook.record(number)))
	usual.sort()
	var middle: float = usual[usual.size() >> 1]
	print("might of the one in the middle: %.0f, in the file: %.0f; without any balance the strongest does %.2f times as much as the weakest" % [middle, rules.usual_might, usual[usual.size() - 1] / usual[0]])
	if write:
		_write(_LEADER, "usual_might = [0-9.]+", "usual_might = %.1f" % middle)
	for level: int in rules.compared_at:
		var might: Dictionary[int, float] = {}
		for number: int in range(1, SpeciesBook.count() + 1):
			might[number] = AttackBook.might_at(SpeciesBook.record(number), level) * AttackBook.balance_of(SpeciesBook.record(number)) / rules.usual_might
		var numbers: Array = might.keys()
		numbers.sort_custom(func(a: int, b: int) -> bool: return might[a] < might[b])
		var weak: PackedStringArray = []
		var strong: PackedStringArray = []
		for i: int in _OUTLIERS:
			weak.append(_told(numbers[i], might))
			strong.append(_told(numbers[numbers.size() - 1 - i], might))
		var most: int = numbers[numbers.size() - 1]
		var edge: int = roundi(numbers.size() * 0.02)
		print("Lv %d: spread %.2f, without the outer 2 %% on both sides %.2f | weakest %s | strongest %s" % [level, might[most] / might[numbers[0]], might[numbers[numbers.size() - 1 - edge]] / might[numbers[edge]], ", ".join(weak), ", ".join(strong)])


func _told(number: int, might: Dictionary[int, float]) -> String:
	return "%s %.2f" % [SpeciesBook.record(number).title, might[number]]


## Changes one number and leaves the rest of the file as somebody has written it.
func _write(path: String, pattern: String, line: String) -> void:
	var text: String = FileAccess.get_file_as_string(path)
	var found: RegExMatch = RegEx.create_from_string(pattern).search(text)
	if found == null:
		printerr("%s has no line like %s" % [path, pattern])
		return
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text.substr(0, found.get_start()) + line + text.substr(found.get_end()))
	print("%s: %s" % [path, line])
