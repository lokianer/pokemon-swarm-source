class_name TestCase
extends RefCounted
## Base of all tests. Methods that start with "test_" are run, each on a fresh instance.

var failures: Array[String] = []
var checks: int = 0
var tree: SceneTree


func check(condition: bool, what: String) -> void:
	checks += 1
	if not condition:
		failures.append(what)


func equal(actual: Variant, expected: Variant, what: String) -> void:
	check(actual == expected, "%s: expected %s, got %s" % [what, expected, actual])


func near(actual: float, expected: float, what: String, tolerance: float = 0.001) -> void:
	check(absf(actual - expected) <= tolerance, "%s: expected %s, got %s" % [what, expected, actual])


func frames(count: int) -> void:
	for i: int in count:
		await tree.physics_frame
