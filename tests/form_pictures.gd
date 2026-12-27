extends SceneTree
## Shows the attacks against a real crowd in the real world and saves the pictures as one sheet. Needs real rendering, so not
## with --headless but unseen:
##   python tools/hidden.py 55 godot --path . --fixed-fps 60 --disable-vsync --script res://tests/form_pictures.gd -- --to=FILE.png --form=beam --type=all --level=3 --at=0.16
## --form, --type and --level take one value, several with commas between them, or all. The same goes for --at, the seconds after
## the use; without it every form is shown at its best moment. Every combination gets a cell of its own. Further options: --columns=6 --cell=230x170 --scale=2 --crowd=90 --world=101 --place=8,60
## --gather=190 (ticks the crowd walks up before) --plain takes the names away.

const _GAP: int = 4
## Seconds after the use at which there is most to see of a form.
const _BEST: Dictionary[AttackData.Form, float] = {
	AttackData.Form.QUAKE: 0.4, AttackData.Form.CHAIN: 0.1, AttackData.Form.POOL: 0.9, AttackData.Form.ORBIT: 0.8, AttackData.Form.RUSH: 0.2,
	AttackData.Form.SLASH: 0.12, AttackData.Form.FAN: 0.2, AttackData.Form.IMPACT: 0.56, AttackData.Form.BEAM: 0.2, AttackData.Form.SHOT: 0.2,
}

var _bench: FormBench
var _plain: bool = false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	physics_interpolation = false
	_plain = "--plain" in OS.get_cmdline_user_args()
	var forms: PackedInt32Array = _numbers("--form", "beam", AttackData.Form.keys())
	var types: PackedInt32Array = _numbers("--type", "all", PokeType.Kind.keys())
	var levels: PackedStringArray = _option("--level", "3").split(",")
	var moments: PackedStringArray = _option("--at", "best").split(",")
	var scale: int = int(_option("--scale", "2"))
	var cell: Vector2i = _pair("--cell", "230x170", "x")
	var place: Vector2i = _pair("--place", "8,60", ",")
	var count: int = forms.size() * types.size() * levels.size() * moments.size()
	var columns: int = mini(count, int(_option("--columns", "6")))
	var sheet: Image = Image.create_empty((cell.x * scale + _GAP) * columns, (cell.y * scale + _GAP) * ceili(count / float(columns)), false, Image.FORMAT_RGB8)
	sheet.fill(Color("141a28"))
	var i: int = 0
	for form: int in forms:
		for type: int in types:
			for level: String in levels:
				_bench = FormBench.new(root, FormBench.LEADERS[type as PokeType.Kind], int(_option("--crowd", "90")), scale, int(_option("--world", "101")), place)
				_bench.gather(int(_option("--gather", "190")))
				var attack: AttackData = FormBench.attack(form as AttackData.Form, type as PokeType.Kind)
				_bench.learn(attack, int(level))
				var after: float = 0.0
				for moment: String in moments:
					var until: float = _BEST[form as AttackData.Form] if moment == "best" else float(moment)
					while after < until - 0.001:
						_bench.step()
						_bench.field.numbers._process(FormBench.TICK)
						after += FormBench.TICK
					var picture: Image = await _picture(cell, scale, "%s %s: %s" % [PokeType.title(type as PokeType.Kind), level, attack.title])
					sheet.blit_rect(picture, Rect2i(Vector2i.ZERO, picture.get_size()), Vector2i(i % columns, floori(i / float(columns))) * (cell * scale + Vector2i.ONE * _GAP))
					i += 1
				_bench.free_all()
	sheet.save_png(_option("--to", "user://attacks.png"))
	for line: String in errors.found:
		print("ENGINE: ", line)
	print("done, %d errors" % errors.found.size())
	quit(0 if errors.found.is_empty() else 1)


## The part of the field around the leader.
func _picture(cell: Vector2i, scale: int, title: String) -> Image:
	var name_tag: Label = Label.new()
	if not _plain:
		name_tag.text = title
		name_tag.add_theme_font_override("font", load("res://assets/fonts/small.fnt") as Font)
		name_tag.add_theme_font_size_override("font_size", 16)
		name_tag.add_theme_constant_override("outline_size", 0)
		name_tag.add_theme_color_override("font_shadow_color", Color("141a28"))
		name_tag.position = _bench.field.player.position - cell * 0.5 + Vector2(4, 0)
		name_tag.z_index = 100
	_bench.field.add_child(name_tag)
	await process_frame
	await RenderingServer.frame_post_draw
	var all: Image = _bench.screen.get_texture().get_image()
	all.convert(Image.FORMAT_RGB8)
	name_tag.free()
	return all.get_region(Rect2i(Vector2i(Vector2(all.get_size() - cell * scale) * 0.5), cell * scale))


## Positions of the wanted names in the list of an enum.
func _numbers(title: String, usual: String, names: Array) -> PackedInt32Array:
	var wanted: String = _option(title, usual).to_upper()
	var found: PackedInt32Array = []
	for i: int in names.size():
		if wanted == "ALL" or (names[i] as String) in wanted.split(","):
			found.append(i)
	return found


func _pair(title: String, usual: String, between: String) -> Vector2i:
	var parts: PackedStringArray = _option(title, usual).split(between)
	return Vector2i(int(parts[0]), int(parts[1]))


func _option(title: String, usual: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(title + "="):
			return argument.get_slice("=", 1)
	return usual
