class_name FusionMotion
extends AttackMotion
## Base of the shows: what a fused attack does if it is like no other one. Some pairs of types have
## a class of their own, others share one and give it their pictures and values.


const _MOST_HITS: int = 40 # that are shown at the same time
## How much there is to see of a net: it is only the ground for everything else.
const _FAINT: float = 0.5


static func make(show: FusionShow, field: Attacks) -> FusionMotion:
	EffectBook.prepare_fusion(show.pair)
	match show.motion.get("kind", ""):
		"outbreak": return OutbreakMotion.new(field, show)
		"rain": return RainMotion.new(field, show)
		"rays": return RaysMotion.new(field, show)
		"seekers": return SeekersMotion.new(field, show)
		"swing": return SwingMotion.new(field, show)
		"volley": return VolleyMotion.new(field, show)
	match show.pair:
		"BUG+BUG": return HiveFuryMotion.new(field, show.form)
		"DRAGON+DRAGON": return DragonEmperorMotion.new(field, show.form)
		"DRAGON+WATER": return SeaSerpentMotion.new(field, show.form)
		"ELECTRIC+ICE": return NorthernLightsMotion.new(field, show.form)
		"ELECTRIC+STEEL": return RailgunMotion.new(field, show.form)
		"FIRE+FIRE": return SupernovaMotion.new(field, show.form)
		"FIRE+FLYING": return PhoenixMotion.new(field, show.form)
		"FIRE+ROCK": return VolcanoMotion.new(field, show.form)
		"FLYING+ROCK": return MeteoriteMotion.new(field, show.form)
		"FLYING+FLYING": return CycloneMotion.new(field, show.form)
		"GHOST+GHOST": return DanseMacabreMotion.new(field, show.form)
		"GHOST+WATER": return GhostShipMotion.new(field, show.form)
		"GRASS+GROUND": return WorldTreeMotion.new(field, show.form)
		"NORMAL+NORMAL": return RawPowerMotion.new(field, show.form)
		"STEEL+STEEL": return ThousandBladesMotion.new(field, show.form)
		"WATER+WATER": return TsunamiMotion.new(field, show.form)
	push_error("no motion for " + show.pair)
	return null


## Values out of fusion_shows.json for a motion that several shows share: "every" goes into `_every`.
func _read(values: Dictionary) -> void:
	for key: String in values:
		if key != "kind":
			assert(("_" + key) in self, "no value called " + key)
			set("_" + key, values[key])


## Hits everybody of these, but nobody again before `again` seconds are over. Below zero: only once.
func _hit_all(body: Body, enemies: Array[Enemy], from: Vector2, again: float = -1.0, way: Vector2 = Vector2.ZERO) -> void:
	for enemy: Enemy in enemies:
		if body.hit.has(enemy.number) and (again < 0.0 or body.time - body.hit[enemy.number] < again):
			continue
		body.hit[enemy.number] = body.time
		_field.strike(enemy, body.slot, way if way != Vector2.ZERO else (enemy.middle() - from).normalized())


## Remembers a hit for _paint_hits. Going through all enemies for that would take too long.
func _show_hit(body: Body, at: Vector2) -> void:
	while not body.places.is_empty() and (body.places.size() >= _MOST_HITS or body.time - body.places[0].z > 0.5):
		body.places.remove_at(0)
	body.places.append(Vector3(at.x, at.y, body.time))


## `picture` has one direction, or several: then each hit gets another one.
func _paint_hits(canvas: CanvasItem, body: Body, picture: EffectPicture) -> void:
	for i: int in body.places.size():
		var age: float = body.time - body.places[i].z
		if age >= 0.0 and age < picture.duration():
			var at: Vector2 = Vector2(body.places[i].x, body.places[i].y)
			picture.paint(canvas, at, picture.frame_at(age, Vector2.from_angle(at.x * 1.7 + at.y)), Color.WHITE, picture.directions == 1 and roundi(at.x) % 2 == 0)


## Plays a picture once: nothing before it begins and after it is over.
static func _play(canvas: CanvasItem, picture: EffectPicture, at: Vector2, age: float, tint: Color = Color.WHITE, mirrored: bool = false, large: float = 1.0) -> void:
	if age >= 0.0 and age < picture.duration():
		picture.paint(canvas, at, picture.frame_at(age), tint, mirrored, false, large)


## A net that lies on the ground: it grows with the first `grows` pictures, the next `beats` pulse until `ends`, the rest fade it out. Large figures play
## in the same way. They are only there to be seen, so no item makes them larger.
static func _net(canvas: CanvasItem, picture: String, at: Vector2, age: float, ends: float, grows: int, beats: int, large: float = 1.0, shown: float = _FAINT) -> void:
	var net: EffectPicture = EffectBook.fusion(picture)
	if age < 0.0:
		return
	var frame: int = floori(age * net.speed)
	if age >= ends:
		frame = grows + beats + floori((age - ends) * net.speed * 0.6)
	elif frame >= grows:
		frame = grows + (frame - grows) % beats
	if frame < net.frames:
		net.paint(canvas, at, frame, _clear(shown), false, false, large)


## A small flame that burns on the ground for `lasts` seconds. `number` keeps neighbours from moving alike.
static func _burn(canvas: CanvasItem, at: Vector2, age: float, lasts: float, number: int) -> void:
	if age < 0.0 or age >= lasts:
		return
	var flame: EffectPicture = EffectBook.fusion("flame")
	flame.stand(canvas, at, flame.frame_at(age + 0.13 * number), _clear(minf(age * 12.0, (lasts - age) * 5.0)), number % 2 == 0)


static func _clear(alpha: float) -> Color:
	return Color(1.0, 1.0, 1.0, clampf(alpha, 0.0, 1.0))
