class_name Flies
extends MultiMeshInstance2D
## A swarm of fireflies. The graphics chip moves them, so hundreds cost next to nothing.

const _SHADER: Shader = preload("res://src/menu/camp/shaders/flies.gdshader")

var _paint: ShaderMaterial = ShaderMaterial.new()


## One firefly for every spot. A spot is where it flies to when the swarm gathers.
func fill(spots: PackedVector2Array, salt: int) -> void:
	var luck: RandomNumberGenerator = RandomNumberGenerator.new()
	luck.seed = salt
	var many: MultiMesh = MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_2D
	many.use_custom_data = true
	many.mesh = _square()
	many.custom_aabb = AABB(Vector3.ZERO, Vector3(1200, 1200, 1))
	many.instance_count = spots.size()
	for i: int in spots.size():
		many.set_instance_transform_2d(i, Transform2D.IDENTITY)
		many.set_instance_custom_data(i, Color(spots[i].x, spots[i].y, luck.randf(), luck.randf()))
	multimesh = many
	_paint.shader = _SHADER
	material = _paint


## So many that just wander about.
func wander(count: int, salt: int) -> void:
	var spots: PackedVector2Array = []
	spots.resize(count)
	fill(spots, salt)


func tell(what: StringName, value: Variant) -> void:
	_paint.set_shader_parameter(what, value)


## One by one around the middle. QuadMesh would be the same, but the slim engine (tools/engine) has nothing of the third dimension.
static func _square() -> ArrayMesh:
	var parts: Array = []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = PackedVector2Array([Vector2(-0.5, -0.5), Vector2(-0.5, 0.5), Vector2(0.5, 0.5), Vector2(0.5, -0.5)])
	parts[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)])
	parts[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var square: ArrayMesh = ArrayMesh.new()
	square.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	return square
