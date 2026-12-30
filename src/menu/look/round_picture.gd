class_name RoundPicture
extends Control
## A finished round in one picture, to keep or to send to somebody: the leader with its level, its attacks, items and helpers, and the
## bosses it has beaten. take() paints it off the screen. Trainer, title and trainer ID are all it says about who has played.

const SIZE: Vector2i = Vector2i(640, 360)
const _TIMES: int = 3 # the file is so many times as large, pixel by pixel
const _LEFT: float = 292.0 # where the lists begin on the plane
const _TINT: Shader = preload("res://src/menu/look/tint.gdshader")
const _MOST_BOSSES: int = 10

var result: RoundResult
var trainer: String
## The trainer of the player and the title, null and "" for none.
var figure: HeroPicture
var trainer_title: String
var _ramp: PackedColorArray


func _init(of: RoundResult, trainer_id: String = "", new_figure: HeroPicture = null, new_title: String = "") -> void:
	result = of
	figure = new_figure
	trainer_title = new_title
	trainer = trainer_id
	size = SIZE
	_ramp = Ramp.of(result.species.types[0])
	var tint: ShaderMaterial = ShaderMaterial.new()
	tint.shader = _TINT
	material = tint
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


## Whether enough is known about this round.
static func is_possible(of: RoundResult) -> bool:
	return of != null and of.species != null and not of.attacks.is_empty()


## Takes a few frames. Null where nothing is really painted, as without a screen.
static func take(of: RoundResult, trainer_id: String = "", new_figure: HeroPicture = null, new_title: String = "") -> Image:
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	if DisplayServer.get_name() == "headless":
		return null
	var stage: SubViewport = SubViewport.new()
	stage.size = SIZE
	stage.disable_3d = true
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	stage.add_child(RoundPicture.new(of, trainer_id, new_figure, new_title))
	tree.root.add_child(stage)
	for i: int in 2:
		await RenderingServer.frame_post_draw
	var image: Image = stage.get_texture().get_image()
	stage.queue_free()
	if image == null or image.is_empty():
		return null
	image.convert(Image.FORMAT_RGB8)
	return image


## As a file, large enough for any screen. The path may also be one of those that Android gives for a chosen file.
static func write_file(path: String, image: Image) -> Error:
	var large: Image = image.duplicate()
	large.resize(SIZE.x * _TIMES, SIZE.y * _TIMES, Image.INTERPOLATE_NEAREST)
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_buffer(large.save_png_to_buffer())
	return file.get_error()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), _ramp[Ramp.MID])
	Slant.fill(self, Rect2(96.0, -40.0, 150.0, 500.0), _ramp[Ramp.LIGHT].lerp(_ramp[Ramp.MID], 0.55))
	Slant.fill(self, Rect2(252.0, -40.0, 6.0, 500.0), _ramp[Ramp.LIGHT].lerp(_ramp[Ramp.MID], 0.55))
	_draw_leader()
	Slant.fill(self, Rect2(_LEFT - 14.0, -40.0, 700.0, 500.0), _ramp[Ramp.INK])
	Slant.fill(self, Rect2(_LEFT - 20.0, -40.0, 3.0, 500.0), _ramp[Ramp.INK])
	_draw_head()
	var down: float = 72.0
	for slot: AttackSlot in result.attacks:
		_draw_attack(slot, down)
		down += 40.0
	var words: float = 8.0
	if figure:
		words = 72.0
		Slant.picture(self, figure, Rect2(0, 0, 64, 64), Vector2(36.0, 353.0) - Vector2(figure.body.get_center().x, figure.body.end.y) * 2.0, [Vector2.ZERO, Vector2(size.x, 0.0), size, Vector2(0.0, size.y)], Color(0, 0, 0, 0), 2.0)
	if trainer_title:
		Lettering.write(self, Lettering.TEXT, Vector2(words, size.y - 20.0), trainer_title, _ramp[Ramp.GLOW], _ramp[Ramp.INK])
	if trainer:
		Lettering.write(self, Lettering.FINE, Vector2(words, size.y - 7.0), Say.text("ID %s") % trainer if figure else Say.text("Trainer-ID %s") % trainer, _ramp[Ramp.GLOW], _ramp[Ramp.INK])
	_draw_items(238.0)
	_draw_helpers(278.0)
	_draw_bosses(330.0)
	Lettering.write_right(self, Lettering.FINE, Vector2(size.x - 8.0, size.y - 7.0), "Pokémon Swarm " + str(ProjectSettings.get_setting("application/config/version")), _ramp[Ramp.LIGHT])


func _draw_leader() -> void:
	var picture: HeroPicture = HeroBook.picture(result.species.hero, result.species.shiny)
	var body: Rect2 = picture.body
	var feet: Vector2 = Vector2(118.0, 318.0)
	var whole: PackedVector2Array = [Vector2.ZERO, Vector2(size.x, 0.0), size, Vector2(0.0, size.y)]
	var source: Rect2 = Rect2(0.0, 0.0, 64.0, 64.0)
	Slant.picture(self, picture, source, feet + Vector2(-6.0, 6.0) - Vector2(body.get_center().x, body.end.y) * 4.0, whole, _ramp[Ramp.DEEP], 4.0)
	Slant.picture(self, picture, source, feet - Vector2(body.get_center().x, body.end.y) * 4.0, whole, Color(0, 0, 0, 0), 4.0)
	var title: String = result.species.title.to_upper()
	var font: FontFile = Lettering.LARGE if Lettering.width(Lettering.LARGE, title) < 236.0 else Lettering.MEDIUM
	Slant.fill(self, Rect2(-20.0, 12.0, 34.0 + maxf(Lettering.width(font, title), 110.0) + 20.0, 66.0), _ramp[Ramp.INK])
	Lettering.write(self, font, Vector2(12.0, 43.0), title, _ramp[Ramp.GLOW], _ramp[Ramp.MID], 2)
	Lettering.write(self, Lettering.MEDIUM, Vector2(12.0, 68.0), Say.text("LEVEL %d") % result.level, _ramp[Ramp.LIGHT])


## What sort of round it was and how it went.
func _draw_head() -> void:
	var what: String = Say.text(RoundMode.TITLES[result.mode])
	if result.grade > 0:
		what += "  " + Say.text(RoundMode.GRADES[result.grade])
	Lettering.write(self, Lettering.SMALL, _at(_LEFT, 46.0), what, _ramp[Ramp.LIGHT])
	var facts: Array[String] = [RoundResult.time_text(result.seconds), Say.text("%s besiegt") % LocalText.count(result.defeated)]
	var arena: ArenaData = ArenaBook.find(result.arenas[-1]) if not result.arenas.is_empty() else null
	if arena:
		facts.append(arena.title)
	Lettering.write(self, Lettering.TEXT, _at(_LEFT, 64.0), ", ".join(facts), _ramp[Ramp.GLOW])


func _draw_attack(slot: AttackSlot, down: float) -> void:
	var light: PackedColorArray = Ramp.of(slot.attack.type)
	Slant.fill(self, Rect2(_LEFT, down, 500.0, 37.0), light[Ramp.SHADE])
	Slant.fill(self, Rect2(_LEFT, down, 46.0, 37.0), light[Ramp.MID])
	_draw_icon(slot.attack.icon, Rect2(_LEFT, down, 46.0, 37.0), 1.0)
	var end: float = Lettering.write(self, Lettering.MEDIUM, _at(_LEFT + 56.0, down + 20.0), slot.attack.title.to_upper(), light[Ramp.GLOW])
	_draw_ticks(slot, _LEFT + 56.0, down + 26.0, light)
	var share: float = _share_of(slot.attack)
	if share >= 0.005 and end < size.x - 60.0:
		Lettering.write_right(self, Lettering.SMALL, Vector2(size.x - 10.0, _at(0.0, down + 21.0).y - (size.x - 10.0) * Slant.RISE), LocalText.percent(share), light[Ramp.LIGHT])


## Part of all damage of the round.
func _share_of(attack: AttackData) -> float:
	var sum: float = 0.0
	for amount: float in result.damage_by_move.values():
		sum += amount
	return result.damage_of(attack) / sum if sum > 0.0 else 0.0


func _draw_ticks(slot: AttackSlot, u: float, v: float, light: PackedColorArray) -> void:
	for i: int in slot.attack.levels.size():
		Slant.fill(self, Rect2(u + i * 11.0, v, 9.0, 4.0), light[Ramp.LIGHT] if i < slot.level else light[Ramp.DEEP])


func _draw_items(down: float) -> void:
	var u: float = _LEFT
	for item: StatUpgrade in result.items:
		Slant.fill(self, Rect2(u, down, 48.0, 34.0), _ramp[Ramp.SHADE])
		_draw_icon(item.icon, Rect2(u, down, 34.0, 34.0), 1.0)
		if item.most_levels != 1:
			Lettering.write(self, Lettering.SMALL, _at(u + 36.0, down + 28.0), str(result.items[item]), _ramp[Ramp.GLOW])
		u += 52.0


func _draw_helpers(down: float) -> void:
	var u: float = _LEFT
	for slot: AttackSlot in result.helpers:
		var light: PackedColorArray = Ramp.of(slot.helper.types[0])
		var area: Rect2 = Rect2(u, down, 170.0, 40.0)
		Slant.fill(self, area, light[Ramp.SHADE])
		Slant.fill(self, Rect2(u, down, 40.0, 40.0), light[Ramp.MID])
		_draw_icon(slot.helper.portrait(), Rect2(u, down, 40.0, 40.0), 1.0)
		Lettering.write(self, Lettering.SMALL, _at(u + 48.0, down + 15.0), slot.helper.title, light[Ramp.GLOW])
		Lettering.write(self, Lettering.FINE, _at(u + 48.0, down + 26.0), slot.attack.title, light[Ramp.LIGHT])
		_draw_ticks(slot, u + 48.0, down + 31.0, light)
		u += 176.0


func _draw_bosses(down: float) -> void:
	if result.bosses.is_empty():
		return
	var words: String = Say.text("Besiegt:")
	Lettering.write(self, Lettering.FINE, _at(_LEFT, down + 22.0), words, _ramp[Ramp.LIGHT])
	var u: float = _LEFT + Lettering.width(Lettering.FINE, words) + 20.0
	for number: int in result.bosses.slice(-_MOST_BOSSES):
		Herd.paint(self, number, 0, false, _at(u, down + 27.0))
		u += 30.0


func _draw_icon(icon: Texture2D, area: Rect2, times: float) -> void:
	var middle: Vector2 = Slant.to_screen(area.get_center().x, area.get_center().y)
	var side: Vector2 = icon.get_size() * times
	draw_texture_rect(icon, Rect2((middle - side * 0.5).floor(), side), false, Color(0, 0, 0, 0))


func _at(u: float, v: float) -> Vector2:
	return Slant.to_screen(u, v).floor()
