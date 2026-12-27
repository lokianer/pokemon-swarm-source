extends TestCase
## Every form hits a crowd, can be taken away at once and does the same in every run.

const _MOVES: Dictionary[AttackData.Form, String] = {
	AttackData.Form.QUAKE: "earthquake", AttackData.Form.CHAIN: "thunder_shock", AttackData.Form.POOL: "sludge_bomb", AttackData.Form.ORBIT: "rollout", AttackData.Form.RUSH: "take_down",
	AttackData.Form.SLASH: "slash", AttackData.Form.FAN: "razor_leaf", AttackData.Form.IMPACT: "stone_edge", AttackData.Form.BEAM: "ice_beam", AttackData.Form.SHOT: "ember",
}

var _field: AttackField


func test_every_form_hits_and_can_be_cleared() -> void:
	for form: AttackData.Form in _MOVES:
		var what: String = AttackData.Form.keys()[form]
		for level: int in [1, 5]:
			_begin(form, level)
			var seen: int = 0
			for i: int in 360:
				_field.step()
				seen = maxi(seen, _field.attacks.on_the_way())
			check(_field.hits > 0, "%s hits at level %d" % [what, level])
			check(seen > 0, "%s can be seen at level %d" % [what, level])
			_field.attacks.clear()
			equal(_field.attacks.on_the_way(), 0, what + " is gone after clear()")
			_field.close()


## A card that makes an attack stronger must never be for nothing. Here nobody ever falls, so that it does not matter who is hit.
## In a real crowd the last level does five times as much: tests/attack_yardstick.gd measures that.
func test_the_last_level_does_much_more() -> void:
	for form: AttackData.Form in _MOVES:
		var before: float = 0.0
		for level: int in [1, 5]:
			_field = AttackField.new(tree)
			_field.learn(_MOVES[form], level)
			_field.run_like_a_player(120, 40, 1000.0)
			_field.reset()
			_field.run_like_a_player(540, 40, 1000.0)
			check(_field.damage > before * 1.8, "%s, level %d: %d after %d" % [AttackData.Form.keys()[form], level, _field.damage, before])
			before = _field.damage
			_field.close()


## A second chain has to find enemies of its own.
func test_more_chains_hit_more_enemies_at_once() -> void:
	var before: int = 0
	for level: int in [2, 3, 5]:
		_begin(AttackData.Form.CHAIN, level)
		_field.step()
		check(_field.hits > before, "chains of level %d hit %d enemies at once, before it were %d" % [level, _field.hits, before])
		before = _field.hits
		_field.close()


func test_the_same_round_twice() -> void:
	for form: AttackData.Form in _MOVES:
		var runs: Array[int] = []
		for run: int in 2:
			_begin(form, 3)
			_field.run(300)
			var sum: int = _field.hits * 100000
			for enemy: Enemy in _field.swarm.enemies:
				sum += enemy.hp
			runs.append(sum)
			_field.close()
		equal(runs[0], runs[1], "%s does the same again" % AttackData.Form.keys()[form])


func _begin(form: AttackData.Form, level: int) -> void:
	_field = AttackField.new(tree)
	_field.learn(_MOVES[form], level)
	_field.add(40)
	_field.gather()
