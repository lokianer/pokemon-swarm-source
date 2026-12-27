class_name CampWarmUp
extends Node
## Draws everything of the camp and of the hatching once where nobody sees it. A shader costs a moment when it is drawn for
## the first time, and that moment must not come while an egg hatches. Add it while the game starts, it frees itself.

const _FRAMES: int = 3
const _ABOVE: Vector2i = Vector2i(480, 270)
const _BELOW: Vector2i = Vector2i(310, 270)


func _ready() -> void:
	var nobody: Profile = Profile.new()
	var nest: Camp = _shown(Camp.make(), _ABOVE) as Camp
	nest.stay_at_the_nest([1] as Array[int], nobody, Vector2(340, 226))
	nest.show_egg(1, 0.5, true)
	var rest: Camp = _shown(Camp.make(), _ABOVE) as Camp
	rest.gather([1, 4] as Array[int], nobody, Vector2(240, 226))
	var visit: NestVisit = NestVisit.new(nobody)
	visit.result = NestResult.new()
	visit.result.number = 1
	visit.part = NestVisit.Part.CRACK_3
	var water: EggWater = _shown(EggWater.new(visit, nest), _BELOW) as EggWater
	water.hold()
	water.spray()
	for i: int in _FRAMES:
		await get_tree().process_frame
	queue_free()


func _shown(what: Control, area: Vector2i) -> Control:
	var screen: SubViewport = SubViewport.new()
	screen.size = area
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(what)
	what.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return what
