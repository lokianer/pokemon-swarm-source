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
		# 1.56 to 1.97 in eight worlds: somebody pushed away by the first use can be out of reach
		var share: float = float(twice) / maxi(1, once)
		check(share > 1.5 and share < 2.25, "%s, two uses one shortly after the other: %d hits after %d" % [pair, twice, once])


## Where its things stand around the middle, as seen from above.
func _places(pair: String) -> PackedVector2Array:
	var field: AttackField = AttackField.new(tree)
	field.add(40, 100000.0)
	field.gather(200)
	field.attacks.learn(FormBench.fused(pair))
	field.attacks.slots[0].wait = 0.0
	field.attacks.step(AttackField.TICK, field.field.sheet)
	var body: AttackMotion.Body = field.attacks._motion_of(field.attacks.slots[0]).bodies[0]
	var found: PackedVector2Array = []
	for place: Vector2 in body.points:
		found.append((place - body.at) / Vector2(1.0, OutbreakMotion.FLAT))
	field.close()
	return found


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


## Four bent arms look like a swastika. So nothing may stand in the same places again after a quarter turn.
func test_no_spiral_has_four_arms() -> void:
	for pair: String in FusionShow.all():
		if FusionShow.all()[pair].motion.get("layout", "") != "spiral":
			continue
		var places: PackedVector2Array = _places(pair)
		var again: int = 0
		for place: Vector2 in places:
			for other: Vector2 in places:
				if place.rotated(TAU / 4).distance_to(other) < 6.0:
					again += 1
					break
		check(places.size() > 0 and again < places.size() * 0.5, "%s: %d of %d stand there again after a quarter turn" % [pair, again, places.size()])
