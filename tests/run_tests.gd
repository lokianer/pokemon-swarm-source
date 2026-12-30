extends SceneTree
## Runs all tests:  godot --headless --path . --fixed-fps 60 --script res://tests/run_tests.gd
## One file or one test only:   ... -- rules swarm.test_name
## All of them in a third of the time, several at once:  python tools/test.py [rules swarm ...]
## Ends with 1 if a test fails or the engine reports an error or a warning.

const _NOW: float = 1781000000.0 # in June 2026: the tasks and the menu depend on the day, the result of a test does not


func _initialize() -> void:
	Profile.usual_clock = func() -> float: return _NOW
	_run.call_deferred()


func _run() -> void:
	var errors: ErrorLog = ErrorLog.new()
	OS.add_logger(errors)
	var wanted: PackedStringArray = OS.get_cmdline_user_args()
	var failed: int = 0
	var passed: int = 0
	var checks: int = 0
	var started: int = Time.get_ticks_msec()
	for file: String in DirAccess.get_files_at("res://tests"):
		if not (file.begins_with("test_") and file.ends_with(".gd")) or file == "test_case.gd":
			continue
		var part: String = file.trim_prefix("test_").trim_suffix(".gd")
		var is_whole: bool = wanted.is_empty() or part in wanted
		if not is_whole and not Array(wanted).any(func(one: String) -> bool: return one.begins_with(part + ".")):
			continue
		var script: GDScript = load("res://tests/" + file)
		if script == null or not script.can_instantiate(): # does not even compile: that must not look like a success
			failed += 1
			print("FAILED  %s cannot be loaded" % file)
			continue
		for method: Dictionary in script.get_script_method_list():
			var title: String = method["name"]
			if not title.begins_with("test_") or not (is_whole or part + "." + title in wanted):
				continue
			var test_started: int = Time.get_ticks_msec()
			var test: TestCase = script.new()
			test.tree = self
			var before: int = errors.found.size()
			await test.call(title)
			for i: int in range(before, errors.found.size()):
				test.failures.append("engine: " + errors.found[i])
			if test.checks == 0:
				test.failures.append("nothing was checked")
			checks += test.checks
			if "--times" in wanted:
				print("time %s.%s %d" % [part, title, Time.get_ticks_msec() - test_started])
			if test.failures.is_empty():
				passed += 1
			else:
				failed += 1
				print("FAILED  %s.%s" % [file.trim_suffix(".gd"), title])
				for failure: String in test.failures.slice(0, 6):
					print("        ", failure)
	print("%d tests passed, %d failed, %d checks, %.1f s" % [passed, failed, checks, (Time.get_ticks_msec() - started) / 1000.0])
	quit(1 if failed > 0 or passed == 0 else 0)
