class_name BossFight
extends RefCounted
## The boss at the end of a stage, sometimes two at once: who comes, how it is met and how much of it is left.

signal health_changed(share: float)
## The boss of a finale has called somebody.
signal helpers_came

const _IN_SIGHT: float = 30.0 # pixels from the edge of the screen
const _GLIDE: float = 0.45 # seconds the camera needs to a legend, and back

## Seconds since it is there.
var clock: float = 0.0
## Full health of the first one of two, once it is beaten.
var fallen_hp: int = 0
## Something has hit the leader since the boss came.
var was_hurt: bool = false
## The boss of the finale has had its help already.
var has_called: bool = false

var _known_hp: int = 0 # that everybody knows of
var _legend: Boss # everybody looks at it in this moment
var _field: Battlefield


func _init(field: Battlefield) -> void:
	_field = field


## A new stage, nobody is there yet.
func begin() -> void:
	_known_hp = 0
	fallen_hp = 0
	was_hurt = false
	has_called = false


## The waves are over.
func start(seen: Rect2) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	var kind: SpeciesData = SpeciesData.boss(_field.swarm.wildlife.boss())
	order.strength = _field.round_data.boss_health_at(_field.waves.stage) * _field.stage.boss_fights * _field.director.toughness() * _field.round_data.grade_health[_field.setup.grade] / kind.max_hp
	if _field.stage.gym:
		order.strength *= _field.round_data.gym_health
	if _field.setup.is_rush():
		order.strength *= _field.round_data.rush_health[mini(_field.waves.stage, _field.round_data.rush_health.size() - 1)]
	if _field.setup.mode == RoundMode.Kind.LEAGUE:
		order.strength *= _field.round_data.league_health
	if _field.stage.is_finale:
		order.strength *= _field.round_data.finale_health
	if _field.stage.partner:
		order.strength *= _field.round_data.pair_health
	var boss: Boss = _field.swarm.spawn_boss(kind, order, _field.player, seen)
	boss.arrive_hurt(_field.stage.boss_health, _field.stage.boss_fights)
	_listen_to(boss)
	if _field.stage.partner:
		var other: SpeciesData = SpeciesData.boss(_field.stage.partner)
		order.strength *= float(kind.max_hp) / other.max_hp
		var second: Boss = _field.swarm.spawn_boss(other, order, _field.player, seen)
		_listen_to(second)
	clock = 0.0
	boss.is_met = not _field.stage.boss_is_legend
	if _field.stage.partner:
		_field.say(Say.text("Bosse: %s und %s!") % [kind.title, SpeciesBook.record(_field.stage.partner).title])
	elif _field.stage.is_finale:
		_field.say(Say.text("Finale: %s!") % kind.title)
	elif _field.stage.gym:
		_field.say(Say.text("%s: %s!") % [GymBook.find(_field.stage.gym).title, kind.title])
	elif _field.setup.mode == RoundMode.Kind.LEAGUE:
		var member: LeagueBook.Member = LeagueBook.of(_field.setup.league)[_field.waves.stage]
		_field.say(Say.text("Champ %s: %s!") % [member.title, kind.title] if member.is_champion else Say.text("%s: %s!") % [member.title, kind.title])
	else:
		_field.say(Say.text("Legendärer Boss!") if _field.stage.boss_is_legend else Say.text("Boss: %s!") % kind.title)
	_field.boss_appeared.emit(kind.number, _field.stage.boss_is_legend)


## A second boss comes only to later stages. Its types stand what hurts the first one. World and stage alone decide.
func partner() -> int:
	var luck: RandomNumberGenerator = Luck.in_stage(_field.setup.world_seed, _field.waves.stage, "pair")
	if _field.setup.mode != RoundMode.Kind.JOURNEY or _field.waves.stage + 1 < _field.round_data.pair_from or _field.stage.boss_is_legend or _field.stage.gym > 0 or luck.randf() >= _field.round_data.pair_chance:
		return 0
	var weak: Array[PokeType.Kind] = []
	for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		if PokeType.effectiveness(type, SpeciesBook.record(_field.stage.boss).types) > 1.0:
			weak.append(type)
	var best: Array[int] = []
	var most: int = -99
	for type: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		for number: int in FamilyBook.of(_field.setup.generation).strongest_of(type):
			var worth: int = 0
			for danger: PokeType.Kind in weak:
				worth -= signi(roundi((PokeType.effectiveness(danger, SpeciesBook.record(number).types) - 1.0) * 100.0))
			if number == _field.stage.boss or number in best or worth < most:
				continue
			if worth > most:
				best.clear()
				most = worth
			best.append(number)
	return best[luck.randi() % best.size()] if not best.is_empty() else 0


## Share of the health that all bosses of the stage have together. In a finale only the one it is about counts.
func health() -> float:
	if _field.stage.is_finale:
		return float(_field.swarm.boss.hp) / _field.swarm.boss.max_hp if _field.swarm.boss and _field.swarm.boss.alive else 0.0
	var left: float = 0.0
	var whole: float = fallen_hp
	for boss: Boss in _field.swarm.bosses():
		left += boss.hp
		whole += boss.max_hp
	return left / maxf(1.0, whole)


func to_table(boss: Boss) -> Dictionary:
	if boss == null or not boss.alive:
		return {}
	return {
		"level": boss.level, "strength": boss.strength, "touch": boss.touch, "hp": boss.hp, "at": [boss.position.x, boss.position.y],
		"is_met": boss.is_met, "is_angry": boss.is_angry, "clock": clock, "form": boss.species.form.key if boss.species.form else "",
	}


## It stands where it stood, with the health it had.
func restore(data: Dictionary, number: int, was_called: bool = false) -> void:
	var order: WaveDirector.Order = WaveDirector.Order.new()
	order.level = SaveFile.take_int(data, "level", 1)
	order.strength = SaveFile.take_float(data, "strength", 1.0)
	order.touch = SaveFile.take_float(data, "touch")
	var kind: SpeciesData = SpeciesData.boss(number)
	var boss: Boss = _field.swarm.spawn_called(kind, order, _field.player, _field.view()) if was_called else _field.swarm.spawn_boss(kind, order, _field.player, _field.view())
	boss.arrive_hurt(_field.stage.boss_health, _field.stage.boss_fights)
	boss.wound(SaveFile.take_int(data, "hp"))
	boss.position = RoundMemory.place(data.get("at"))
	boss.reset_physics_interpolation()
	_listen_to(boss)
	boss.is_met = SaveFile.take_bool(data, "is_met", true)
	boss.is_angry = SaveFile.take_bool(data, "is_angry")
	clock = SaveFile.take_float(data, "clock")
	var form: SpeciesForm = SpeciesForm.find(SaveFile.take_text(data, "form"))
	if form and form.number == number:
		boss.show_species(SpeciesData.boss_as(form))


func _listen_to(boss: Boss) -> void:
	boss.got_tired.connect(_field.say)
	boss.shook.connect(_field.player.shake)
	boss.told.connect(_field.say)
	boss.roared.connect(_on_roared.bind(boss))
	boss.struck.connect(_field.traces.leave.bind(boss))
	boss.is_gentle = _field.setup.is_first


func _on_roared(boss: Boss) -> void:
	var rules: BossRules = BossRules.values()
	var away: Vector2 = _field.player.position - boss.position
	if away.length() < rules.roar_reach:
		_field.player.throw_back(away.normalized() * rules.roar_push)
	_field.player.shake(6.0)
	for i: int in 3:
		_field.marks.spread(boss.position, 70.0 + 35.0 * i, PokeType.COLORS[boss.species.types[0]], 0.45 + 0.15 * i, 7.0)


## Nobody else has to be beaten.
func is_decided_by(fallen: Boss) -> bool:
	return fallen == _field.swarm.boss if _field.stage.is_finale else _field.swarm.bosses().is_empty()


## Everybody that the boss of a finale calls comes at once.
func _call_helpers() -> void:
	has_called = true
	var caller: Boss = _field.swarm.boss
	var order: WaveDirector.Order = WaveDirector.Order.new()
	_field.measure_out(order)
	var names: PackedStringArray = []
	for number: int in _field.round_data.finale_helpers:
		var kind: SpeciesData = SpeciesData.boss(number)
		order.strength = float(caller.max_hp) * _field.round_data.finale_helper_health / kind.max_hp
		_listen_to(_field.swarm.spawn_called(kind, order, _field.player, _field.view()))
		names.append(kind.title)
	_field.say(Say.text("%s ruft %s!") % [caller.species.title, Say.text(" und ").join(names)])
	_field.marks.spread(caller.position, 90.0, PokeType.COLORS[caller.species.types[0]], 0.6, 8.0)
	helpers_came.emit()


func to_list() -> Array:
	return _field.swarm.called.filter(func(one: Boss) -> bool: return one.alive).map(func(one: Boss) -> Dictionary: return to_table(one).merged({ "number": one.species.number }))


func _wants_to_awaken(boss: Boss) -> bool:
	if _field.stage.is_finale:
		return boss == _field.swarm.boss and float(boss.hp) / boss.max_hp <= _field.round_data.finale_mega
	return boss.is_half_beaten() or float(boss.hp) / boss.max_hp < _field.round_data.primal_below


func step(delta: float) -> void:
	var boss: Boss = _field.swarm.boss
	if not boss.is_met and _is_in_sight(boss):
		_meet(boss)
	clock += delta
	for one: Boss in _field.swarm.bosses():
		if one.is_met and one.species.form == null and _wants_to_awaken(one):
			_awaken(one)
	if _field.stage.is_finale and not has_called and float(boss.hp) / boss.max_hp <= _field.round_data.finale_call:
		_call_helpers()
	_field.hud.show_boss(boss.species.record(), _field.stage.boss_is_legend, health(), _field.swarm.partner.species.record() if _field.swarm.partner else null)
	var points: int = boss.hp + (_field.swarm.partner.hp if _field.swarm.partner else 0)
	if points != _known_hp:
		_known_hp = points
		health_changed.emit(health())
	for one: Boss in _field.swarm.bosses():
		if one.is_busy():
			_field.player.drift += one.move.pull(_field.player.position)
		if one.hits(_field.player.position) and not _field.player.is_safe():
			_field.player.shake(5.0)
			_field.hurt_player(_field.hit_by(one, one.touch * _field.boss_power * one.move.power))
		if _field.egg and one.hits(_field.egg.position):
			_field.egg.hurt(one.touch * _field.boss_power * one.move.power * _field.round_data.egg_blow)
	if boss.has_enough():
		_field.say(Say.text("%s flieht!") % boss.species.title)
		_field.finish_stage(false)


## Not only its feet: a bird is far above them.
func _is_in_sight(somebody: Walker) -> bool:
	var inner: Rect2 = _field.view().grow(-_IN_SIGHT)
	return inner.has_point(somebody.position) and inner.has_point(somebody.middle())


## Everybody holds their breath when a legend comes into sight.
func _meet(legend: Boss) -> void:
	legend.is_met = true
	_field.pause = _field.round_data.legend_pause
	_legend = legend
	_field.spotlight.shine_on(legend)
	_field.say(Say.text("Legendär: %s!") % legend.species.title)
	var color: Color = PokeType.COLORS[legend.species.types[0]]
	_field.marks.spread(legend.position, 70.0, color, _field.pause * 0.6, 6.0)
	_field.marks.spread(legend.position, 130.0, color, _field.pause, 8.0)
	_field.effects.sparkle(legend.middle(), 12, 34.0, 6.0)


## The camera glides to the legend and back again.
func look_at_legend() -> void:
	if _legend == null:
		return
	var share: float = smoothstep(0.0, _GLIDE, _field.round_data.legend_pause - _field.pause) * smoothstep(0.0, _GLIDE, _field.pause)
	_field.player.glance = ((_legend.middle() - _field.player.position) * share).round()
	_field.world.keep_around(_field.view())
	if _field.pause <= 0.0:
		_field.player.glance = Vector2.ZERO
		_legend = null
		_field.spotlight.fade()


## Groudon and Kyogre take their primal form when it gets serious, and in later stages everybody a mega form who has one.
func _awaken(boss: Boss) -> void:
	var form: SpeciesForm = _form_for(boss)
	if form == null:
		return
	boss.show_species(SpeciesData.boss_as(form))
	_field.player.shake(5.0)
	_field.hud.flash()
	for i: int in 2:
		_field.marks.spread(boss.position, 70.0 + 40.0 * i, PokeType.COLORS[boss.species.types[i % boss.species.types.size()]], 0.6 + 0.2 * i, 8.0)
	_field.effects.sparkle(boss.middle(), 12, 30.0)
	_field.say("%s!" % form.title)


## Null if it stays as it is. World and stage decide between X and Y.
func _form_for(boss: Boss) -> SpeciesForm:
	var is_late: bool = _field.stage.is_finale or _field.waves.stage + 1 >= RoundMode.MEGA_FROM and boss.is_half_beaten()
	var found: Array[SpeciesForm] = SpeciesForm.with_stone(boss.species.number).filter(func(form: SpeciesForm) -> bool: return is_late or form.key.ends_with("_primal"))
	return found[Luck.in_stage(_field.setup.world_seed, _field.waves.stage, "mega").randi() % found.size()] if not found.is_empty() else null


## Share of its full health that the boss has lost here.
func lost_share() -> float:
	return _field.stage.boss_health - float(_field.swarm.boss.hp) / _field.swarm.boss.max_hp


## Of two bosses one is left, or somebody that was called is gone.
func lose(fallen: Boss) -> void:
	if fallen in _field.swarm.called:
		_field.swarm.lose(fallen)
		return
	fallen_hp = fallen.max_hp
	_field.swarm.lose(fallen)
	_field.stage.boss = _field.swarm.boss.species.number
	_field.stage.partner = 0
