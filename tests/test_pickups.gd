extends TestCase
## Experience on the ground: small, and bundles instead of a carpet.

const _FAR: Rect2 = Rect2(-500, -500, 1000, 1000)


func _pickups() -> Pickups:
	var pickups: Pickups = Pickups.new()
	tree.root.add_child(pickups)
	return pickups


func test_neighbours_become_one_bundle() -> void:
	var pickups: Pickups = _pickups()
	pickups.leave(Vector2(100, 100), Pickups.Kind.EXPERIENCE, 1)
	pickups.leave(Vector2(104, 98), Pickups.Kind.EXPERIENCE, 2)
	equal(pickups.drops.size(), 1, "two next to each other are one")
	equal(pickups.drops[0].value, 3, "nothing gets lost")
	pickups.leave(Vector2(160, 100), Pickups.Kind.EXPERIENCE, 1)
	equal(pickups.drops.size(), 2, "far away stays apart")
	pickups.queue_free()


func test_a_bundle_grows_with_its_value() -> void:
	var pickups: Pickups = _pickups()
	pickups.leave(Vector2.ZERO, Pickups.Kind.EXPERIENCE, 1)
	var small: Vector2 = pickups.drops[0].picture.get_size()
	for i: int in 100:
		pickups.leave(Vector2.ZERO, Pickups.Kind.EXPERIENCE, 1)
	var large: Vector2 = pickups.drops[0].picture.get_size()
	check(large.x > small.x, "a bundle of 101 looks larger than a single point")
	check(small.x <= 7.0 and large.x <= 12.0, "both are small next to a Pokémon, they are %s and %s" % [small, large])
	pickups.queue_free()


func test_a_berry_stays_a_berry() -> void:
	var pickups: Pickups = _pickups()
	pickups.leave(Vector2.ZERO, Pickups.Kind.EXPERIENCE, 1)
	pickups.leave(Vector2.ZERO, Pickups.Kind.BERRY, 0)
	pickups.leave(Vector2.ZERO, Pickups.Kind.EXPERIENCE, 1)
	equal(pickups.drops.size(), 2, "one berry and one bundle")
	for drop: Pickups.Drop in pickups.drops:
		var size: Vector2 = drop.picture.get_size()
		check(maxf(size.x, size.y) <= 11.0, "nothing on the ground is larger than 11 pixels, this is %s" % size)
	pickups.queue_free()


func test_the_charm_brings_all_experience() -> void:
	var pickups: Pickups = _pickups()
	for i: int in 12:
		pickups.leave(Vector2(200 + i * 60, 0), Pickups.Kind.EXPERIENCE, 2)
	pickups.leave(Vector2(0, 300), Pickups.Kind.BERRY, 0)
	pickups.leave(Vector2(5, 0), Pickups.Kind.CHARM, 0)
	var points: Array[int] = [0]
	pickups.collected.connect(func(kind: Pickups.Kind, value: int) -> void:
		if kind == Pickups.Kind.CHARM:
			pickups.pull_experience()
		elif kind == Pickups.Kind.EXPERIENCE:
			points[0] += value)
	for i: int in 60 * 3:
		pickups.step(1.0 / 60.0, Vector2.ZERO, 30.0, _FAR)
	equal(points[0], 24, "from far away too")
	equal(pickups.drops.map(func(drop: Pickups.Drop) -> Pickups.Kind: return drop.kind), [Pickups.Kind.BERRY], "only the berry is left")
	pickups.queue_free()


func test_a_flying_bundle_takes_nothing_along() -> void:
	var pickups: Pickups = _pickups()
	pickups.leave(Vector2(20, 0), Pickups.Kind.EXPERIENCE, 1)
	pickups.step(0.01, Vector2.ZERO, 30.0, _FAR)
	check(pickups.drops[0].speed > 0.0, "it is on its way")
	pickups.leave(Vector2(20, 0), Pickups.Kind.EXPERIENCE, 1)
	equal(pickups.drops.size(), 2, "the new one lies on the ground")
	pickups.queue_free()


func test_a_thousand_defeated_enemies_keep_the_field_clear() -> void:
	var pickups: Pickups = _pickups()
	var luck: RandomNumberGenerator = RandomNumberGenerator.new()
	luck.seed = 7
	for i: int in 1000:
		pickups.leave(Vector2(luck.randf_range(-240, 240), luck.randf_range(-135, 135)), Pickups.Kind.EXPERIENCE, 1)
	var sum: int = 0
	for drop: Pickups.Drop in pickups.drops:
		sum += drop.value
	check(pickups.drops.size() <= 90, "at most 90 bundles on one screen, there are %d" % pickups.drops.size())
	equal(sum, 1000, "every point is still there")
	pickups.queue_free()
