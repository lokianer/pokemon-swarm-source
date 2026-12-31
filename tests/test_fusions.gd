extends TestCase
## Fused attacks with a show of their own.

const _APART: int = 40 # ticks from one use to the next
const _WHOLE: int = 420


## With the right items an attack is ready again before it is over. Then the first use must not lose what it was about to hit.
func test_a_second_use_takes_nothing_from_the_first() -> void:
	for pair: String in ["FAIRY+FIRE", "DARK+GHOST", "DRAGON+WATER", "DRAGON+STEEL", "BUG+FIGHTING", "GRASS+GRASS", "BUG+DARK", "FIGHTING+FIRE", "FIRE+PSYCHIC", "BUG+BUG", "STEEL+STEEL"]:
		var once: int = _hits(pair, 1)
		var twice: int = _hits(pair, 2)
		check(once > 0, "%s hits" % pair)
		near(float(twice) / maxi(1, once), 2.0, "%s, two uses one shortly after the other: %d hits after %d" % [pair, twice, once], 0.25)


## Nobody moves and nobody falls, so each use hits the same.
func _hits(pair: String, uses: int) -> int:
	var field: AttackField = AttackField.new(tree)
	field.add(40, 100000.0)
	field.gather(200)
	field.attacks.learn(FormBench.fused(pair))
	var slot: AttackSlot = field.attacks.slots[0]
	for i: int in _WHOLE:
		slot.wait = 0.0 if i % _APART == 0 and i < uses * _APART else 99.0
		field.attacks.step(AttackField.TICK, field.field.sheet)
	field.close()
	return field.hits
